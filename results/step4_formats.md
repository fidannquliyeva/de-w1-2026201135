| Format | Ölçü (MB) | CSV-yə nisbət | Yazma (s) | Tam oxuma (s) | Yalnız amount (s) |
|---|---:|---:|---:|---:|---:|
| CSV (orijinal) | 49.13 | 1.00× | — | 0.042 ± 0.001 | 0.024 ± 0.000 |
| JSON Lines | 105.21 | 2.14× | 3.694 ± 0.091 | 0.148 ± 0.002 | 0.145 ± 0.003 |
| Parquet (snappy) | 9.35 | 0.19× | 0.373 ± 0.021 | 0.063 ± 0.013 | 0.006 ± 0.000 |
| Parquet (zstd) | 5.83 | 0.12× | 0.414 ± 0.023 | 0.058 ± 0.018 | 0.008 ± 0.000 |

Hər müddət 3 ölçmənin ortası ± standart sapmadır (əvvəlcə 1 isinmə qaçışı, sayılmır). Oxuma: pyarrow.
