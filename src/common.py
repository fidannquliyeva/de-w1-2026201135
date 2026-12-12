"""Bütün skriptlər üçün ortaq parametrlər və köməkçi funksiyalar."""
import datetime
import getpass
import json
import platform
import statistics
import sys
import time
from pathlib import Path

# Windows terminalında Azərbaycan hərfləri düzgün görünsün
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

STUDENT_ID = 2026201135

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
CSV_PATH = DATA_DIR / f"sales_{STUDENT_ID}.csv"

DATA_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)

MB = 1024 * 1024  # bütün ölçülər MB = 1024² bayt ilə (du -h ilə eyni)


def banner(title: str) -> None:
    """Ekran görüntüsü üçün: ID, istifadəçi (whoami) və tarix (date) hər skriptin başında."""
    print("=" * 64)
    print(f"{title}")
    print(f"Tələbə ID : {STUDENT_ID}")
    print(f"whoami    : {getpass.getuser()}")
    print(f"date      : {datetime.datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"Python    : {platform.python_version()} | {platform.system()} {platform.machine()}")
    print("=" * 64)


def require_csv() -> None:
    if not CSV_PATH.exists():
        sys.exit(f"{CSV_PATH} tapılmadı. Əvvəlcə: python src/step2_data.py")


def parse_amount(raw: str) -> tuple[float, bool]:
    """amount mətnini ədədə çevirir.

    Qaytarır: (dəyər, düzəldildi_mi).
    Generator sətirlərin ~0.3%-ində onluq ayırıcı kimi vergül yazır ("12,5").
    float("12,5") ValueError verir — vergülü nöqtə ilə əvəz edib yenidən çeviririk.
    Başqa səbəbdən çevrilməyən dəyər olarsa, ValueError yuxarı ötürülür.
    """
    try:
        return float(raw), False
    except ValueError:
        return float(raw.replace(",", ".")), True


def timed(fn, repeat: int = 3, warmup: bool = True):
    """fn-i `repeat` dəfə işə salır; (orta saniyə, standart sapma, son nəticə) qaytarır.

    warmup=True: əvvəlcə bir dəfə ölçmədən işə salınır — faylın ƏS keşinə düşməsi
    və kitabxananın ilk yüklənməsi birinci ölçməni süni şəkildə yavaşlatmasın.
    """
    if warmup:
        fn()
    times, result = [], None
    for _ in range(repeat):
        t0 = time.perf_counter()
        result = fn()
        times.append(time.perf_counter() - t0)
    sd = statistics.stdev(times) if len(times) > 1 else 0.0
    return statistics.mean(times), sd, result


def save_json(name: str, obj) -> Path:
    path = RESULTS_DIR / name
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def save_text(name: str, text: str) -> Path:
    path = RESULTS_DIR / name
    path.write_text(text, encoding="utf-8")
    return path
