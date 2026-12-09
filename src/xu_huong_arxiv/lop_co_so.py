"""Cac lop ngoai le rieng va lop truu tuong dung chung cho goi xu_huong_arxiv."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


# ============================================================================
# PHAN 1: HE THONG 5 LOP NGOAI LE
# ============================================================================

class LoiDuAnArxiv(Exception):
    """Lop ngoai le goc cho toan bo chuong trinh phan tich arXiv."""
    thong_bao_mac_dinh = "Da xay ra loi trong chuong trinh phan tich arXiv"
    def __init__(self, thong_bao: str | None = None) -> None:
        #Neu khong truyen thong bao thi dung thong bao mac dinh cua lop
        if thong_bao is None:
            thong_bao = self.thong_bao_mac_dinh
        super().__init__(thong_bao)

class LoiCauHinhError(LoiDuAnArxiv):
    """Phat ra khi tep cau hinh thieu khoa hoac gia tri khong hop le."""
    thong_bao_mac_dinh = "Tep cau hinh co gia tri khong hop le hoac thieu khoa"

class ThieuCotError(LoiDuAnArxiv):
    """Phat ra khi bang du lieu thieu cot bat buoc."""
    thong_bao_mac_dinh = "Bang du lieu thieu cot bat buoc"

class LoiDinhDangDuLieuError(LoiDuAnArxiv):
    """Phat ra khi tep nguon sai dinh dang hoac khong doc duoc."""
    thong_bao_mac_dinh = "Tep nguon sai dinh dang hoac khong doc duoc"

class LoiDuLieuRongError(LoiDuAnArxiv):
    """Phat ra khi bang du lieu rong khong the xu ly tiep."""
    thong_bao_mac_dinh = "Bang du lieu rong, khong the xu ly tiep"

def lop_truu_tuong():
    pass