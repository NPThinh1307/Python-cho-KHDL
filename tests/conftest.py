"""Cau hinh duong dan cho bo kiem thu pytest."""

from pathlib import Path
import sys

THU_MUC_SRC = str(Path(__file__).resolve().parent.parent / "src")
if THU_MUC_SRC not in sys.path:
    sys.path.insert(0, THU_MUC_SRC)
