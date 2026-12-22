"""Diem vao duy nhat cua chuong trinh phan tich xu huong arXiv."""

import argparse
import json
import logging
from pathlib import Path
import platform
import random
import sys
import time
from typing import Any

import numpy as np
import pandas as pd

CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")

def _chuan_bi_duong_dan_goi() -> None:
    """Bo sung thu muc src vao sys.path de nhap goi xu_huong_arxiv.

    Tham so:
        Khong nhan tham so.

    Tra ve:
        None.

    Ngoai le:
        Khong phat sinh ngoai le.
    """
    thu_muc_src = str(Path(__file__).resolve().parent / "src")
    if thu_muc_src not in sys.path:
        sys.path.insert(0, thu_muc_src)


def _chuan_duong_dan_tuong_doi(duong_dan: Path) -> str:
    """Chuyen doi doi tuong Path sang chuoi duong dan tuong doi dung dau gach cheo.

    Tham so:
        duong_dan: duong dan can dinh dang.

    Tra ve:
        Chuoi duong dan tuong doi theo chuan POSIX.

    Ngoai le:
        Khong phat sinh ngoai le.
    """
    return duong_dan.as_posix()



