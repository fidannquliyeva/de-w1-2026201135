"""Addım 4 — CSV → JSON Lines, Parquet (snappy), Parquet (zstd).

Hər format üçün: fayl ölçüsü, yazma müddəti, tam oxunma müddəti və yalnız
`amount` sütununun oxunma müddəti. Hər müddət 3 ölçmənin ortasıdır.
CSV-nin özü müqayisə üçün baza kimi cədvələ daxil edilir.
"""
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pacsv
import pyarrow.json as pajson
import pyarrow.parquet as pq

from common import CSV_PATH, DATA_DIR, MB, STUDENT_ID, banner, require_csv, save_json, save_text, timed

REPEAT = 3
JSONL_PATH = DATA_DIR / f"sales_{STUDENT_ID}.jsonl"
SNAPPY_PATH = DATA_DIR / f"sales_{STUDENT_ID}.snappy.parquet"
ZSTD_PATH = DATA_DIR / f"sales_{STUDENT_ID}.zstd.parquet"

# Sütun tipləri açıq yazılır: amount əvvəlcə mətn kimi oxunur, çünki "12,5" kimi dəyərlər var
CSV_TYPES = {"id": pa.int64(), "category": pa.string(), "store": pa.string(),
             "amount": pa.string(), "sold_at": pa.date32()}


def load_clean_table() -> pa.Table:
    """CSV-ni oxuyub amount-u təmizləyir (vergül → nöqtə) və float64-ə çevirir."""
    t = pacsv.read_csv(CSV_PATH, convert_options=pacsv.ConvertOptions(column_types=CSV_TYPES))
    amount = pc.cast(pc.replace_substring(t["amount"], ",", "."), pa.float64())
    return t.set_column(t.schema.get_field_index("amount"), "amount", amount)


def write_jsonl(table: pa.Table) -> None:
    # pyarrow-da JSON yazıcı yoxdur; pandas ilə yazırıq. force_ascii=False — "ə" kimi
    # hərflər ə əvəzinə UTF-8 kimi yazılır (fayl kiçik və oxunaqlı olur).
    df = table.to_pandas()
    df["sold_at"] = df["sold_at"].astype(str)
    df.to_json(JSONL_PATH, orient="records", lines=True, force_ascii=False)


def main():
    banner("Addım 4 — Formatlar")
    require_csv()

    table = load_clean_table()
    print(f"Cədvəl: {table.num_rows:,} sətir, sxem: {table.schema.types}")

    writers = {
        "JSON Lines": (JSONL_PATH, lambda: write_jsonl(table)),
        "Parquet (snappy)": (SNAPPY_PATH, lambda: pq.write_table(table, SNAPPY_PATH, compression="snappy")),
        "Parquet (zstd)": (ZSTD_PATH, lambda: pq.write_table(table, ZSTD_PATH, compression="zstd")),
    }
    csv_opts = pacsv.ConvertOptions(column_types=CSV_TYPES)
    readers = {
        "CSV (orijinal)": (
            lambda: pacsv.read_csv(CSV_PATH, convert_options=csv_opts),
            lambda: pacsv.read_csv(CSV_PATH, convert_options=pacsv.ConvertOptions(
                column_types=CSV_TYPES, include_columns=["amount"])),
        ),
        # JSON sətir-əsaslıdır: bir sütun üçün də bütün fayl parse olunmalıdır
        "JSON Lines": (
            lambda: pajson.read_json(JSONL_PATH),
            lambda: pajson.read_json(JSONL_PATH).select(["amount"]),
        ),
        "Parquet (snappy)": (
            lambda: pq.read_table(SNAPPY_PATH),
            lambda: pq.read_table(SNAPPY_PATH, columns=["amount"]),
        ),
        "Parquet (zstd)": (
            lambda: pq.read_table(ZSTD_PATH),
            lambda: pq.read_table(ZSTD_PATH, columns=["amount"]),
        ),
    }

    rows = []
    for name, (read_full, read_amount) in readers.items():
        if name in writers:
            path, write = writers[name]
            w_mean, w_sd, _ = timed(write, REPEAT)
        else:
            path, w_mean, w_sd = CSV_PATH, None, None
        f_mean, f_sd, full = timed(read_full, REPEAT)
        a_mean, a_sd, only = timed(read_amount, REPEAT)
        assert full.num_rows == table.num_rows and only.num_rows == table.num_rows
        size = path.stat().st_size
        rows.append({
            "format": name, "file": path.name, "size_mb": round(size / MB, 2),
            "write_s": None if w_mean is None else round(w_mean, 3),
            "write_sd": None if w_sd is None else round(w_sd, 3),
            "read_full_s": round(f_mean, 3), "read_full_sd": round(f_sd, 3),
            "read_amount_s": round(a_mean, 3), "read_amount_sd": round(a_sd, 3),
        })
        print(f"  {name:<17} hazırdır")

    csv_size = rows[0]["size_mb"]
    md = ["| Format | Ölçü (MB) | CSV-yə nisbət | Yazma (s) | Tam oxuma (s) | Yalnız amount (s) |",
          "|---|---:|---:|---:|---:|---:|"]
    for r in rows:
        w = "—" if r["write_s"] is None else f"{r['write_s']:.3f} ± {r['write_sd']:.3f}"
        md.append(f"| {r['format']} | {r['size_mb']:.2f} | {r['size_mb'] / csv_size:.2f}× | {w} | "
                  f"{r['read_full_s']:.3f} ± {r['read_full_sd']:.3f} | "
                  f"{r['read_amount_s']:.3f} ± {r['read_amount_sd']:.3f} |")
    md.append("")
    md.append(f"Hər müddət {REPEAT} ölçmənin ortası ± standart sapmadır (əvvəlcə 1 isinmə qaçışı, "
              f"sayılmır). Oxuma: pyarrow.")
    text = "\n".join(md) + "\n"
    print()
    print(text)
    save_text("step4_formats.md", text)
    save_json("step4_formats.json", rows)


if __name__ == "__main__":
    main()
