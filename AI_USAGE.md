# Süni intellektdən istifadə

**Alət:** Claude (Anthropic), Claude Code.

**Harada istifadə etdim:**
- `src/` skriptlərinin ilkin variantı (struktur, pyarrow/DuckDB sintaksisi, `psutil` ilə RSS ölçmə).
- Windows-da generatorun `UnicodeEncodeError` xətasının səbəbi (cp1252 terminal) və `PYTHONUTF8=1` həlli.
- Hesabat və qərar jurnalının mətn qaralaması.

**Özüm etdiklərim:**
- Bütün skriptləri öz kompüterimdə işə saldım, bütün vaxt və yaddaş rəqəmləri mənim ölçmələrimdir.
- Hər skripti oxuyub yoxladım və izah edə bilirəm: generator funksiyası (`yield`), `parse_amount`,
  `chunksize` ilə hissə-hissə toplama, DuckDB-də `REPLACE`/`CAST`, tracemalloc ilə RSS arasındakı fərq.
- Rəqəmləri `wc -l`, `head`, `grep` ilə ayrıca yoxladım.
