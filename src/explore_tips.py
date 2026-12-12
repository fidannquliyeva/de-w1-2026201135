"""“Maraqlı məsləhətlər” bölməsi üçün: DuckDB və pandas tip təxmini, Parquet metadata.

Addım 4-dən sonra işə salın (Parquet faylları lazımdır).
"""
import duckdb
import pandas as pd
import pyarrow.parquet as pq

from common import CSV_PATH, banner, require_csv, save_text
from step4_formats import SNAPPY_PATH, ZSTD_PATH

banner("Məsləhətlər — tip təxmini və Parquet metadata")
require_csv()
out = []

# 1) DuckDB tipləri necə təxmin edir?
desc = duckdb.sql(f"DESCRIBE SELECT * FROM '{CSV_PATH.as_posix()}'").fetchall()
out.append("## DuckDB DESCRIBE (avtomatik təxmin)\n")
out += [f"- {name}: {typ}" for name, typ, *_ in desc]

# 2) pandas-ın təxmini (tam fayl, heç bir dtype vermədən)
df = pd.read_csv(CSV_PATH)
out.append("\n## pandas dtypes (avtomatik təxmin)\n")
out += [f"- {col}: {dt}" for col, dt in df.dtypes.items()]
bad = df.loc[df["amount"].astype(str).str.contains(",", regex=False), "amount"]
out.append(f"\npandas-da vergüllü amount dəyəri: {len(bad):,}, nümunə: {bad.head(3).tolist()}")

# 3) Parquet-in içinə baxmaq
for path in (SNAPPY_PATH, ZSTD_PATH):
    if not path.exists():
        continue
    md = pq.ParquetFile(path).metadata
    out.append(f"\n## {path.name}\n")
    out.append(f"- sətir: {md.num_rows:,}, row group: {md.num_row_groups}, sütun: {md.num_columns}")
    rg = md.row_group(0)
    for i in range(rg.num_columns):
        col = rg.column(i)
        st = col.statistics
        rng = f"min={st.min}, max={st.max}" if st is not None and st.has_min_max else "—"
        out.append(f"- {col.path_in_schema}: {col.compression}, "
                   f"{col.total_compressed_size / 1024:.0f} KB sıxılmış / "
                   f"{col.total_uncompressed_size / 1024:.0f} KB sıxılmamış (row group 0), {rng}")

text = "\n".join(out) + "\n"
print(text)
save_text("tips.md", text)
