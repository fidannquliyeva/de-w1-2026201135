## DuckDB DESCRIBE (avtomatik təxmin)

- id: BIGINT
- category: VARCHAR
- store: VARCHAR
- amount: VARCHAR
- sold_at: DATE

## pandas dtypes (avtomatik təxmin)

- id: int64
- category: str
- store: str
- amount: str
- sold_at: str

pandas-da vergüllü amount dəyəri: 3,494, nümunə: ['18,86', '11,36', '48,09']

## sales_2026201135.snappy.parquet

- sətir: 1,188,065, row group: 2, sütun: 5
- id: SNAPPY, 4368 KB sıxılmış / 8462 KB sıxılmamış (row group 0), min=1, max=1048576
- category: SNAPPY, 389 KB sıxılmış / 389 KB sıxılmamış (row group 0), min=aptek, max=oyuncaq
- store: SNAPPY, 262 KB sıxılmış / 261 KB sıxılmamış (row group 0), min=Bakı, Nərimanov, max=Şəki
- amount: SNAPPY, 2033 KB sıxılmış / 2123 KB sıxılmamış (row group 0), min=0.13, max=3333.98
- sold_at: SNAPPY, 1159 KB sıxılmış / 1158 KB sıxılmamış (row group 0), min=2026-01-01, max=2026-11-28

## sales_2026201135.zstd.parquet

- sətir: 1,188,065, row group: 2, sütun: 5
- id: ZSTD, 1300 KB sıxılmış / 8462 KB sıxılmamış (row group 0), min=1, max=1048576
- category: ZSTD, 369 KB sıxılmış / 389 KB sıxılmamış (row group 0), min=aptek, max=oyuncaq
- store: ZSTD, 262 KB sıxılmış / 261 KB sıxılmamış (row group 0), min=Bakı, Nərimanov, max=Şəki
- amount: ZSTD, 1963 KB sıxılmış / 2123 KB sıxılmamış (row group 0), min=0.13, max=3333.98
- sold_at: ZSTD, 1158 KB sıxılmış / 1158 KB sıxılmamış (row group 0), min=2026-01-01, max=2026-11-28
