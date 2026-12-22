"""Kiem thu khau lam sach du lieu, tinh bat bien va cac ca bien."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from xu_huong_arxiv import lam_sach, thong_ke_lam_sach
from xu_huong_arxiv.cau_hinh import CauHinh
from xu_huong_arxiv.lop_co_so import (
    LoiDinhDangDuLieuError,
    LoiDuLieuRongError,
    ThieuCotError,
)
from xu_huong_arxiv.nap import BoHopNhatNguon, BoNapCsv, BoNapJson

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _tao_bang_hop_nhat_mau() -> pd.DataFrame:
    """Hop nhat day_mau.csv va category_mau.json de phuc vu kiem thu lam sach."""
    cau_hinh = CauHinh.mac_dinh()
    bo_day = BoNapCsv(THU_MUC_MAU / "day_mau.csv", cau_hinh.luoc_do["cot_bat_buoc_day"])
    bo_cat = BoNapJson(
        THU_MUC_MAU / "category_mau.json", cau_hinh.luoc_do["cot_bat_buoc_cat"]
    )
    return BoHopNhatNguon(bo_day, bo_cat, cau_hinh).hop_nhat()


def test_lam_sach_truong_hop_thuong_va_khong_sua_bang_goc() -> None:
    """Kiem thu lam_sach chuan hoa id, loai trung, khong sua df goc va cho ket qua on dinh."""
    df_truoc = _tao_bang_hop_nhat_mau()
    ban_sao_goc = df_truoc.copy(deep=True)

    df_sau_1 = lam_sach(df_truoc)
    df_sau_2 = lam_sach(df_truoc)

    # Khong lam thay doi DataFrame truyen vao
    pd.testing.assert_frame_equal(df_truoc, ban_sao_goc)
    # Goi 2 lan tren cung df phai cho ket qua bang nhau
    pd.testing.assert_frame_equal(df_sau_1, df_sau_2)

    assert len(df_sau_1) == 9
    assert df_sau_1["id"].str.startswith("https://arxiv.org/abs/").all()
    assert df_sau_1["id"].is_unique
    assert (df_sau_1["so_tac_gia"] >= 1).all()
    assert (df_sau_1["so_phien_ban"] >= 1).all()


def test_lam_sach_bang_rong() -> None:
    """Ca bien 1: bang rong truyen vao lam_sach phai phat ra LoiDuLieuRongError."""
    df_rong = pd.DataFrame(columns=["id", "title", "versions", "authors_parsed", "categories"])
    with pytest.raises(LoiDuLieuRongError):
        lam_sach(df_rong)


def test_lam_sach_thieu_cot() -> None:
    """Ca bien 2: bang thieu cot bat buoc phai phat ra ThieuCotError."""
    df_thieu = pd.DataFrame({"id": ["0704.0001"], "title": ["Bai bao"]})
    with pytest.raises(ThieuCotError):
        lam_sach(df_thieu)


def test_lam_sach_cot_toan_thieu() -> None:
    """Ca bien 3: cot bat buoc toan gia tri thieu phai phat ra LoiDinhDangDuLieuError."""
    df_mau = _tao_bang_hop_nhat_mau()
    df_mau["versions"] = np.nan
    with pytest.raises(LoiDinhDangDuLieuError):
        lam_sach(df_mau)


def test_thong_ke_lam_sach_bat_bien_tinh_tay() -> None:
    """Kiem thu bat bien: doi chieu thong_ke_lam_sach voi dap so tinh tay tren tep mau."""
    df_truoc = pd.read_csv(
        THU_MUC_MAU / "du_lieu_bat_bien.csv", dtype={"id": str}, encoding="utf-8"
    )
    df_sau = lam_sach(df_truoc)
    thong_ke = thong_ke_lam_sach(df_truoc, df_sau)

    assert set(thong_ke.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert all(isinstance(v, int) for v in thong_ke.values())
    # Dap so tinh tay tren du_lieu_bat_bien.csv (5 dong vao -> 3 dong sach):
    # - gia_tri_thieu = 4 (doi & journal-ref trong dong 3 va dong 5)
    # - ban_ghi_trung = 1 (dong 2 trung dong 1 sau chuan hoa id)
    # - kieu_sai = 4 (3 id thieu tien to URL + 1 JSON versions loi o dong 5)
    # - danh_muc_chuan_hoa = 2 (dong 3 thua dau cach + dong 4 chua ma cu alg-geom)
    assert len(df_sau) == 3
    assert thong_ke == {
        "gia_tri_thieu": 4,
        "ban_ghi_trung": 1,
        "kieu_sai": 4,
        "danh_muc_chuan_hoa": 2,
    }


def test_thong_ke_lam_sach_bang_rong() -> None:
    """Ca bien: thong_ke_lam_sach voi bang truoc rong phat ra LoiDuLieuRongError."""
    df_rong = pd.DataFrame(columns=["id", "categories"])
    with pytest.raises(LoiDuLieuRongError):
        thong_ke_lam_sach(df_rong, df_rong)
