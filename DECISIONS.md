# Qərar jurnalı — de-w1-2026201135

## Q1. Tələbə ID-si: `M2026201135` əvəzinə `2026201135`
- **Seçim:** generatoru `python gen_w1.py 2026201135` ilə işə saldım.
- **Rədd edilən:** `M2026201135` olduğu kimi, ya da generatoru dəyişmək.
- **Niyə:** generator `int(sys.argv[1])` edir; `M` hərfi ilə `ValueError: invalid literal for int()` verir.
  Generatora toxunmadım, çünki müəllim datanı eyni generatorla yoxlayır. ID-nin rəqəm hissəsi
  1 188 065 sətir verir.

## Q2. Vergüllü `amount` dəyərləri atılmır, düzəldilir (`"18,86"` → `18.86`)
- **Seçim:** `float()` alınmayanda vergülü nöqtə ilə əvəz edib yenidən çevirirəm (`parse_amount`).
- **Rədd edilən:** belə sətirləri atmaq.
- **Niyə:** mənim datamda bu cür 3 494 sətir var (0.294%), cəmi 117 560.57 manat. Atsaydım, ümumi cəm
  39 356 978.72 əvəzinə 39 239 418.15 olardı (−0.299%) və 24 qrupun hamısı səhv çıxardı. Səbəb aydındır:
  generator `random() < 0.003` halında nöqtəni vergüllə əvəz edir, yəni dəyər səhv deyil, yalnız formatı fərqlidir.
  Başqa səbəbdən çevrilməyən dəyər tapılsaydı, sayılıb atılacaqdı (mənim datamda: 0).

## Q3. pandas və DuckDB-də `amount` əvvəlcə mətn (string/VARCHAR) kimi oxunur
- **Seçim:** tipi açıq yazdım: `dtype={"amount": str}`, DuckDB-də `'amount': 'VARCHAR'`, sonra `REPLACE` + `CAST`.
- **Rədd edilən:** avtomatik tip təxmini.
- **Niyə:** `explore_tips.py` göstərdi ki, mənim faylımda həm DuckDB (`DESCRIBE` → `amount: VARCHAR`),
  həm də pandas (`amount: str`) 3 494 vergüllü dəyər üzündən sütunu mətn kimi təxmin edir. Belə sütunda
  `SUM` ya xəta verir, ya da (`errors="coerce"` ilə) səssizcə NaN-a çevirir. Tipi açıq yazanda üç üsulun nəticəsi
  eyni çıxır (maks. fərq 2.4e-08).

## Q4. Ölçmə metodikası: isinmə qaçışı və hər üsul üçün ayrıca proses
- **Seçim:** hər müddət 3 ölçmənin ortasıdır, əvvəlcə 1 isinmə qaçışı edilir (sayılmır). Addım 5-də hər üsul
  ayrıca Python prosesində işləyir, vaxt tracemalloc olmadan, yaddaş isə ayrıca qaçışda ölçülür.
- **Rədd edilən:** isinməsiz ölçmə; hamısını bir prosesdə ölçmək; vaxtı tracemalloc ilə ölçmək.
- **Niyə:** ilk sınaqda Parquet snappy-nin tam oxunması `0.212 ± 0.256 s` çıxdı. Sapma ortadan böyük idi,
  çünki birinci oxuma fayl hələ ƏS keşində olmadığı üçün yavaş getdi. tracemalloc generator üsulunu
  2.32 s-dən 7.12 s-yə qədər yavaşladır, ona görə vaxtı onunla ölçmək səhv olardı.
  tracemalloc DuckDB-nin C++ yaddaşını görmür (5.48 MB göstərir, RSS isə 94.5 MB artır), buna görə RSS-i də ölçürəm.

## Q5. JSON Lines `force_ascii=False` ilə yazılır
- **Seçim:** UTF-8 hərfləri olduğu kimi yazmaq.
- **Rədd edilən:** pandas-ın standart `force_ascii=True` rejimi.
- **Niyə:** `"Bakı, Nərimanov"`, `"Şəki"` kimi dəyərlər `ə` formasında hər sətirdə təkrarlansa, fayl daha da
  böyüyər və oxunmaz olar. JSONL onsuz da CSV-nin 2.14 mislidir (105.21 MB və 49.13 MB).
