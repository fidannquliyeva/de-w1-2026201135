# Həftə 1 — Hesabat · ID 2026201135

> `TODO` ilə işarələnən yerlər öz kompüterimdəki ölçmələrlə doldurulur
> (`results/step4_formats.md`, `results/step5_methods.md`). Qalan rəqəmlər datadan asılıdır və dəyişmir.

**Data:** `sales_2026201135.csv`: 1 188 065 data sətri (`wc -l` = 1 188 066), **49.13 MB**,
6 kateqoriya × 4 mağaza = 24 qrup, ümumi cəm **39 356 978.72**.

## (a) Mənim datamda ən səmərəli format

| Format | Ölçü (MB) | CSV-yə nisbət | Yazma (s) | Tam oxuma (s) | Yalnız amount (s) |
|---|---:|---:|---:|---:|---:|
| CSV | 49.13 | 1.00× | — | TODO | TODO |
| JSON Lines | 105.21 | 2.14× | TODO | TODO | TODO |
| Parquet (snappy) | 9.35 | 0.19× | TODO | TODO | TODO |
| Parquet (zstd) | 5.83 | 0.12× | TODO | TODO | TODO |

**Parquet (zstd)** ən səmərəlidir: CSV-dən 8.4 dəfə, snappy-dən 1.6 dəfə kiçikdir, yalnız `amount` sütunu
TODO s-də oxunur. Fərqin çox hissəsi `id` sütunundandır: row group 0-da zstd onu 1 300 KB-a, snappy isə 4 368 KB-a sıxır
(sıxılmamış 8 462 KB). Sütunlu format yalnız lazım olan sütunu oxuyur. JSONL-da isə bir sütun üçün də bütün fayl parse
olunur (TODO s). JSONL CSV-dən böyükdür, çünki hər sətirdə açar adları (`"category":` ...) təkrarlanır.

## (b) `store` sütununda vergül niyə sütunları sürüşdürmədi
`Bakı, Nərimanov` faylda **cüt dırnaq içində** saxlanılıb: `3,idman,"Bakı, Nərimanov",18.07,2026-07-05`
(297 097 sətir). Python `csv.writer` (RFC 4180, `QUOTE_MINIMAL`) ayırıcı simvol olan sahəni avtomatik dırnağa alır.
`csv.reader`, pandas və DuckDB dırnaq içindəki vergülü ayırıcı yox, dəyərin hissəsi kimi oxuyur. Eyni qayda
vergüllü məbləğləri də qoruyub: `706,mebel,Sumqayıt,"18,86",2026-05-10`. Faylı `line.split(",")` ilə oxusaydım,
bu sətirlərdə 6 sütun alınardı.

## (c) Ədədə çevrilməyən sətirlər
`float()` **3 494 sətirdə** (0.294%) xəta verdi. Səbəb onluq ayırıcının vergül olmasıdır (`'18,86'`).
Vergülü nöqtə ilə əvəz edib çevirdim; heç bir sətir atılmadı (atılan: 0). Bu sətirlərin cəmi **117 560.57**, yəni
ümumi cəmin 0.299%-idir. Onları atsaydım, ümumi cəm 39 239 418.15 olardı və 24 qrupun hamısı səhv çıxardı.
Generator, pandas `chunksize` və DuckDB eyni 24 qrupu verdi. Maksimal fərq **2.4e-08**-dir və 2 onluğa
yuvarlaqlaşdıranda yox olur. Bu, float toplama sırasının fərqli olmasından gəlir (DuckDB paralel toplayır),
datanın fərqli olmasından yox.

| Üsul | Müddət (s) | tracemalloc pik (MB) | RSS artımı (MB) |
|---|---:|---:|---:|
| Generator | TODO | TODO | TODO |
| pandas chunksize | TODO | TODO | TODO |
| DuckDB | TODO | TODO | TODO |

## Məsləhətlərdən öyrəndiklərim
- `DESCRIBE` göstərdi ki, DuckDB 3 494 vergüllü dəyər üzündən `amount`-u `VARCHAR` kimi təxmin edir, pandas da
  həmçinin `str` kimi. Tipi açıq yazmasam, cəm hesablana bilməz.
- `ParquetFile(...).metadata`: faylda 2 row group var. `amount` üçün min = 0.13, max = 3333.98 statistikası saxlanılır,
  ona görə filtr sorğuları lazımsız row group-ları ümumiyyətlə oxumaya bilər.
