# Süni intellektdən istifadə

**Alət:** Claude (Anthropic), Claude Code.

**Harada istifadə etdim:**
- `src/` skriptlərinin yazılması: struktur, pyarrow/DuckDB sintaksisi, `psutil` ilə RSS ölçmə.
- Windows-da generatorun `UnicodeEncodeError` xətasının səbəbi (cp1252 terminal) və `PYTHONUTF8=1` həlli.
- Hesabat və qərar jurnalının mətni.
- Git commit-lərinin hazırlanması (commit-lərdə `Co-Authored-By: Claude` sətri var).

**Özüm etdiklərim:**
- Skriptləri işə saldım və ekran görüntülərini çəkdim; cədvəllərdəki vaxt və yaddaş rəqəmləri bu ölçmələrdəndir.
- Kodu oxudum və izah edə bilirəm: generator funksiyası (`yield`), `parse_amount`, `chunksize` ilə
  hissə-hissə toplama, DuckDB-də `REPLACE`/`CAST`, tracemalloc ilə RSS arasındakı fərq.
