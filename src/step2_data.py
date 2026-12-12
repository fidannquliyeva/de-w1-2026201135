"""Addım 2 — datanı yaratmaq, sətir sayı və ölçünü (MB) ölçmək."""
import os
import subprocess
import sys

from common import CSV_PATH, DATA_DIR, MB, ROOT, STUDENT_ID, banner, save_json

banner("Addım 2 — Data")

if not CSV_PATH.exists():
    # Müəllimin generatoru faylı cari qovluğa yazır, ona görə data/ içində işə salırıq.
    # PYTHONUTF8=1: Windows terminalında (cp1252) "ə" hərfi print-də xəta verməsin.
    env = {**os.environ, "PYTHONUTF8": "1"}
    subprocess.run([sys.executable, str(ROOT / "gen_w1.py"), str(STUDENT_ID)],
                   cwd=DATA_DIR, check=True, env=env)

size_bytes = CSV_PATH.stat().st_size

# wc -l analoqu: faylı bayt kimi blok-blok oxuyub \n sayırıq (yaddaşa tam yükləmədən)
lines = 0
with open(CSV_PATH, "rb") as f:
    while block := f.read(1 << 20):
        lines += block.count(b"\n")
data_rows = lines - 1  # başlıq sətri çıxılır

with open(CSV_PATH, encoding="utf-8") as f:
    head = [next(f).rstrip("\n") for _ in range(5)]

print(f"Fayl          : {CSV_PATH.name}")
print(f"Ölçü          : {size_bytes:,} bayt = {size_bytes / MB:.2f} MB")
print(f"Sətir (wc -l) : {lines:,}  (başlıq + {data_rows:,} data sətri)")
print("head -5:")
for line in head:
    print("   ", line)

save_json("step2_data.json", {
    "file": CSV_PATH.name, "size_bytes": size_bytes, "size_mb": round(size_bytes / MB, 2),
    "lines_total": lines, "data_rows": data_rows, "head": head,
})
