| Üsul | Müddət (s, 3 ölçmə) | tracemalloc pik (MB) | RSS pik (MB) | RSS artımı (MB) |
|---|---:|---:|---:|---:|
| generator | 2.32 ± 0.05 | 0.26 | 25.0 | 0.6 |
| pandas | 1.96 ± 0.02 | 52.81 | 175.2 | 150.8 |
| duckdb | 0.42 ± 0.11 | 5.48 | 118.9 | 94.5 |

| Müqayisə | Qruplar eyni? | Maks. mütləq fərq | 2 rəqəmə yuvarlaqlaşdırıldıqda eyni? |
|---|---|---:|---|
| generator vs pandas | True | 2.421e-08 | True |
| generator vs duckdb | True | 2.398e-08 | True |
