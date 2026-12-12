"""Addım 5 — eyni aqreqasiya üç üsulla: generator, pandas chunksize, DuckDB.

Hər üsul ayrıca Python prosesində işə salınır ki, bir üsulun yaddaşı digərinin
ölçməsinə qarışmasın. Müddət 3 ölçmənin ortasıdır (tracemalloc OLMADAN, çünki
tracemalloc Python kodunu xeyli yavaşladır); yaddaş ayrıca bir qaçışda ölçülür.

Yaddaş iki cür ölçülür:
  * tracemalloc pik — yalnız Python/NumPy-ın ayırdığı yaddaşı görür
  * RSS pik (psutil) — prosesin bütöv yaddaşı; DuckDB-nin C++ yaddaşı yalnız burada görünür
"""
import argparse
import json
import subprocess
import sys
import threading
import time
import tracemalloc

import psutil

from common import CSV_PATH, MB, banner, require_csv, save_json, save_text

REPEAT = 3
METHODS = ["generator", "pandas", "duckdb"]
CHUNKSIZE = 200_000


# ---------------------------------------------------------------- üç üsul
def run_generator() -> dict:
    from step3_generator import aggregate_generator
    totals, _stats = aggregate_generator(CSV_PATH)
    return totals


def run_pandas() -> dict:
    import pandas as pd
    total = None
    reader = pd.read_csv(CSV_PATH, chunksize=CHUNKSIZE,
                         usecols=["category", "store", "amount"],
                         dtype={"category": str, "store": str, "amount": str})
    for chunk in reader:
        # amount mətn kimi oxunur, vergül nöqtə ilə əvəz edilir, sonra ədədə çevrilir.
        # errors="raise": çevrilməyən dəyər qalarsa, səssizcə NaN olmasın, xəta versin
        amount = pd.to_numeric(chunk["amount"].str.replace(",", ".", regex=False), errors="raise")
        part = amount.groupby([chunk["category"], chunk["store"]]).sum()
        total = part if total is None else total.add(part, fill_value=0)
    return {key: float(val) for key, val in total.items()}


def run_duckdb() -> dict:
    import duckdb
    path = CSV_PATH.as_posix().replace("'", "''")
    query = f"""
        SELECT category, store,
               SUM(CAST(REPLACE(amount, ',', '.') AS DOUBLE)) AS total
        FROM read_csv('{path}', header = true, columns = {{
            'id': 'BIGINT', 'category': 'VARCHAR', 'store': 'VARCHAR',
            'amount': 'VARCHAR', 'sold_at': 'DATE'}})
        GROUP BY category, store
    """
    con = duckdb.connect()
    rows = con.execute(query).fetchall()
    con.close()
    return {(cat, store): total for cat, store, total in rows}


RUNNERS = {"generator": run_generator, "pandas": run_pandas, "duckdb": run_duckdb}


# ---------------------------------------------------------------- uşaq proses
class PeakRSS:
    """Fon axını ilə prosesin RSS yaddaşını hər 5 ms-dən bir yoxlayıb maksimumu saxlayır."""

    def __init__(self):
        self.proc = psutil.Process()
        self.peak = self.proc.memory_info().rss
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._poll, daemon=True)

    def _poll(self):
        while not self._stop.is_set():
            self.peak = max(self.peak, self.proc.memory_info().rss)
            time.sleep(0.005)

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        self._thread.join()
        self.peak = max(self.peak, self.proc.memory_info().rss)


def child(method: str, mode: str) -> None:
    fn = RUNNERS[method]
    if mode == "time":
        t0 = time.perf_counter()
        totals = fn()
        out = {"seconds": time.perf_counter() - t0}
    else:  # memory
        base_rss = psutil.Process().memory_info().rss
        tracemalloc.start()
        with PeakRSS() as rss:
            totals = fn()
        _cur, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        out = {"tracemalloc_peak_mb": peak / MB,
               "rss_peak_mb": rss.peak / MB,
               "rss_growth_mb": (rss.peak - base_rss) / MB}
    out["totals"] = [[k[0], k[1], v] for k, v in sorted(totals.items())]
    print(json.dumps(out, ensure_ascii=False))


def run_child(method: str, mode: str) -> dict:
    res = subprocess.run([sys.executable, __file__, "--child", method, "--mode", mode],
                         capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(res.stdout.strip().splitlines()[-1])


# ---------------------------------------------------------------- əsas proses
def main():
    banner("Addım 5 — Üç üsul: generator, pandas chunksize, DuckDB")
    require_csv()

    summary, totals_by_method = [], {}
    for m in METHODS:
        times = []
        for i in range(REPEAT):
            r = run_child(m, "time")
            times.append(r["seconds"])
            print(f"  {m:<9} qaçış {i + 1}: {r['seconds']:.2f} s")
        mem = run_child(m, "memory")
        totals_by_method[m] = {(c, s): v for c, s, v in mem["totals"]}
        mean = sum(times) / len(times)
        sd = (sum((t - mean) ** 2 for t in times) / (len(times) - 1)) ** 0.5
        summary.append({"method": m, "seconds_mean": round(mean, 3), "seconds_sd": round(sd, 3),
                        "tracemalloc_peak_mb": round(mem["tracemalloc_peak_mb"], 2),
                        "rss_peak_mb": round(mem["rss_peak_mb"], 1),
                        "rss_growth_mb": round(mem["rss_growth_mb"], 1)})

    # ---- nəticələrin müqayisəsi
    base = totals_by_method["generator"]
    compare = []
    for m in METHODS[1:]:
        other = totals_by_method[m]
        same_keys = set(base) == set(other)
        diffs = [abs(base[k] - other[k]) for k in base if k in other]
        max_diff = max(diffs) if diffs else float("nan")
        rounded_equal = same_keys and all(round(base[k], 2) == round(other[k], 2) for k in base)
        compare.append({"vs": m, "same_groups": same_keys, "max_abs_diff": max_diff,
                        "equal_after_round_2": rounded_equal})

    md = ["| Üsul | Müddət (s, 3 ölçmə) | tracemalloc pik (MB) | RSS pik (MB) | RSS artımı (MB) |",
          "|---|---:|---:|---:|---:|"]
    for s in summary:
        md.append(f"| {s['method']} | {s['seconds_mean']:.2f} ± {s['seconds_sd']:.2f} | "
                  f"{s['tracemalloc_peak_mb']:.2f} | {s['rss_peak_mb']:.1f} | {s['rss_growth_mb']:.1f} |")
    md += ["", "| Müqayisə | Qruplar eyni? | Maks. mütləq fərq | 2 rəqəmə yuvarlaqlaşdırıldıqda eyni? |",
           "|---|---|---:|---|"]
    for c in compare:
        md.append(f"| generator vs {c['vs']} | {c['same_groups']} | {c['max_abs_diff']:.3e} | "
                  f"{c['equal_after_round_2']} |")
    text = "\n".join(md) + "\n"
    print()
    print(text)
    save_text("step5_methods.md", text)
    save_json("step5_methods.json", {"summary": summary, "compare": compare})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--child", choices=METHODS)
    ap.add_argument("--mode", choices=["time", "memory"], default="time")
    args = ap.parse_args()
    if args.child:
        child(args.child, args.mode)
    else:
        main()
