# Həftə 1 — Hesabat · ID 2026201135

> **Qeyd:** öz kompüterim xarab olduğu üçün bütün ölçmələr və ekran görüntüləri rəfiqəmin kompüterində
> (`desktop-jm1eb49\sukrane`, Windows 11, Python 3.14.0) aparılıb, 12.12.2026.

**Data:** `sales_2026201135.csv`: 1 188 065 data sətri (`wc -l` = 1 188 066), **49.13 MB**,
6 kateqoriya × 4 mağaza = 24 qrup, ümumi cəm **39 356 978.72**.

## (a) Mənim datamda ən səmərəli format

| Format | Ölçü (MB) | CSV-yə nisbət | Yazma (s) | Tam oxuma (s) | Yalnız amount (s) |
|---|---:|---:|---:|---:|---:|
| CSV | 49.13 | 1.00× | — | 0.042 ± 0.001 | 0.024 ± 0.000 |
| JSON Lines | 105.21 | 2.14× | 3.694 ± 0.091 | 0.148 ± 0.002 | 0.145 ± 0.003 |
| Parquet (snappy) | 9.35 | 0.19× | 0.373 ± 0.021 | 0.063 ± 0.013 | 0.006 ± 0.000 |
| Parquet (zstd) | 5.83 | 0.12× | 0.414 ± 0.023 | 0.058 ± 0.018 | 0.008 ± 0.000 |

*3 ölçmənin ortası ± standart sapma, əvvəlcə 1 isinmə qaçışı edilib; oxuma pyarrow ilə.*

**Parquet (zstd)** ən səmərəlidir. Ölçüsü CSV-dən 8.4 dəfə, snappy-dən 1.6 dəfə kiçikdir. Yalnız `amount`
0.008 s-də oxunur: bu, CSV-dən 3 dəfə, JSONL-dan 18 dəfə sürətlidir. Snappy bir az tez yazılır (0.373 s, zstd 0.414 s)
və `amount`-u bir az tez oxuyur (0.006 s). Amma bu fərqlər millisaniyələrlə ölçülür, ölçüdəki 3.5 MB fərq isə daimidir.
Ölçü fərqinin çox hissəsi `id` sütunundandır: row group 0-da zstd onu 1 300 KB-a, snappy isə 4 368 KB-a sıxır
(sıxılmamış 8 462 KB). Tam oxumada CSV ən tez çıxdı (0.042 s), çünki pyarrow CSV-ni paralel parse edir. Amma CSV-də
`amount` mətn kimi gəlir və əlavə təmizlənməlidir. JSONL-da isə bir sütun üçün də bütün fayl parse olunur
(0.145 ≈ 0.148 s). JSONL CSV-dən 2.14 dəfə böyükdür, çünki hər sətirdə açar adları (`"category":` ...) təkrarlanır.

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

Üç üsul eyni 24 qrupu verdi. Generator ilə pandas arasında maksimal fərq 2.42e-08, generator ilə DuckDB arasında
2.40e-08-dir; 2 onluğa yuvarlaqlaşdıranda fərq yoxdur. Bu, float toplama sırasının fərqli olmasından gəlir
(pandas hissə-hissə, DuckDB paralel toplayır), datanın fərqli olmasından yox.

| Üsul | Müddət (s) | tracemalloc pik (MB) | RSS artımı (MB) |
|---|---:|---:|---:|
| Generator | 2.32 ± 0.05 | 0.26 | 0.6 |
| pandas chunksize (200 000) | 1.96 ± 0.02 | 52.81 | 150.8 |
| DuckDB | 0.42 ± 0.11 | 5.48 | 94.5 |

- **DuckDB** generatordan 5.5 dəfə sürətlidir.
- **Generator** yaddaşa ən qənaətlidir: bütün fayl üçün cəmi 0.6 MB, çünki eyni anda yalnız bir sətir və 24 cəm saxlayır.
- **pandas** hər 200 000 sətirlik hissəni yaddaşa yüklədiyi üçün ən çox yaddaş istifadə edir.
- **tracemalloc DuckDB-ni düzgün ölçmür:** cəmi 5.48 MB göstərir, halbuki proses 94.5 MB artır, çünki DuckDB-nin C++ yaddaşını görmür.

## Məsləhətlərdən öyrəndiklərim
- `DESCRIBE` göstərdi ki, DuckDB 3 494 vergüllü dəyər üzündən `amount`-u `VARCHAR` kimi təxmin edir, pandas da
  həmçinin `str` kimi. Tipi açıq yazmasam, cəm hesablana bilməz.
- `ParquetFile(...).metadata`: faylda 2 row group var. `amount` üçün min = 0.13, max = 3333.98 statistikası saxlanılır,
  ona görə filtr sorğuları lazımsız row group-ları ümumiyyətlə oxumaya bilər.
