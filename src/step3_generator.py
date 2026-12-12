"""Addım 3 — pandas olmadan, generator funksiyası ilə sətir-sətir emal.

Kateqoriya × mağaza üzrə ümumi məbləğ hesablanır, ədədə birbaşa çevrilməyən
sətirlər sayılır və düzgün emal olunur, tracemalloc ilə pik yaddaş ölçülür.
"""
import csv
import time
import tracemalloc
from collections import defaultdict

from common import CSV_PATH, MB, banner, parse_amount, require_csv, save_json, save_text


def read_rows(path):
    """Generator: faylı bütövlükdə yaddaşa yükləmədən, hər dəfə bir sətir qaytarır.

    csv.reader dırnaq qaydalarını bilir: "Bakı, Nərimanov" bir sütun kimi oxunur.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        next(reader)  # başlıq
        yield from reader


def aggregate_generator(path=CSV_PATH):
    totals = defaultdict(float)
    stats = {"rows": 0, "fixed_comma": 0, "fixed_sum": 0.0, "unparseable": 0, "examples": []}
    for _id, category, store, amount, _sold_at in read_rows(path):
        stats["rows"] += 1
        try:
            value, fixed = parse_amount(amount)
        except ValueError:
            stats["unparseable"] += 1  # bu datada 0 olmalıdır; olarsa atılır
            continue
        if fixed:
            stats["fixed_comma"] += 1
            stats["fixed_sum"] += value
            if len(stats["examples"]) < 5:
                stats["examples"].append(f"id={_id}: '{amount}' -> {value}")
        totals[(category, store)] += value
    return dict(totals), stats


def totals_to_table(totals: dict) -> str:
    lines = ["category,store,total"]
    for (cat, store), val in sorted(totals.items()):
        lines.append(f'{cat},"{store}",{val:.2f}')
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    banner("Addım 3 — Generator ilə emal (pandas olmadan)")
    require_csv()

    tracemalloc.start()
    t0 = time.perf_counter()
    totals, stats = aggregate_generator()
    elapsed = time.perf_counter() - t0
    _current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    grand = sum(totals.values())
    print(f"Emal olunan sətir           : {stats['rows']:,}")
    print(f"float() ilə çevrilməyən     : {stats['fixed_comma']:,} "
          f"({stats['fixed_comma'] / stats['rows']:.3%}) — səbəb: onluq vergül")
    print(f"  nümunələr                 : {stats['examples']}")
    print(f"Heç cür çevrilməyən (atılan): {stats['unparseable']:,}")
    print(f"Düzəldilən sətirlərin cəmi  : {stats['fixed_sum']:,.2f} "
          f"(ümumi cəmin {stats['fixed_sum'] / grand:.3%}-i)")
    print(f"Ümumi cəm                   : {grand:,.2f}")
    print(f"Qrup sayı (kateqoriya×mağaza): {len(totals)}")
    print(f"Müddət (tracemalloc ilə)    : {elapsed:.2f} s")
    print(f"tracemalloc pik yaddaş      : {peak / MB:.3f} MB")
    print()
    print(totals_to_table(totals))

    save_text("step3_totals.csv", totals_to_table(totals))
    save_json("step3_generator.json", {
        "rows": stats["rows"], "fixed_comma": stats["fixed_comma"],
        "fixed_pct": round(stats["fixed_comma"] / stats["rows"] * 100, 4),
        "fixed_sum": round(stats["fixed_sum"], 2),
        "fixed_sum_pct_of_total": round(stats["fixed_sum"] / grand * 100, 4),
        "unparseable": stats["unparseable"], "examples": stats["examples"],
        "grand_total": round(grand, 2), "groups": len(totals),
        "seconds_with_tracemalloc": round(elapsed, 3), "tracemalloc_peak_mb": round(peak / MB, 3),
    })
