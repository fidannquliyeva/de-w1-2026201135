# de-w1-2026201135 — Həftə 1: mühit, formatlar və böyük fayllar

```bash
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

python src/step2_data.py          # data yaradılır (data/), sətir sayı və MB
python src/step3_generator.py     # generator + tracemalloc
python src/step4_formats.py       # JSONL / Parquet snappy / zstd
python src/step5_three_methods.py # generator vs pandas chunksize vs DuckDB
python src/explore_tips.py        # DuckDB DESCRIBE, pandas dtypes, Parquet metadata
```

Nəticələr `results/` qovluğuna yazılır. Data faylları (`data/`) repozitoriyaya yüklənmir.

| Fayl | Məzmun |
|---|---|
| `gen_w1.py` | müəllimin generatoru (dəyişdirilməyib) |
| `src/common.py` | ID, yollar, `parse_amount`, ölçmə köməkçiləri |
| `REPORT.md` | hesabat |
| `DECISIONS.md` | qərar jurnalı |
| `AI_USAGE.md` | süni intellektdən istifadə |
