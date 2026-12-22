"""Kiem thu khau tong hop, phan tich 5 cau hoi va cau hinh."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from xu_huong_arxiv import lam_sach, tong_hop, tra_loi_cau_hoi
from xu_huong_arxiv.cau_hinh import CauHinh
from xu_huong_arxiv.lop_co_so import (
    LoiCauHinhError,
    LoiDinhDangDuLieuError,
    LoiDuLieuRongError,
    ThieuCotError,
)
from xu_huong_arxiv.nap import BoHopNhatNguon, BoNapCsv, BoNapJson
from xu_huong_arxiv.phan_tich import BoPhanTichXuHuong

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _tao_bang_sach_mau() -> pd.DataFrame:
    """Tao bang sach chuan tu du lieu mau de phuc vu kiem thu phan tich."""
    cau_hinh = CauHinh.mac_dinh()
    bo_day = BoNapCsv(THU_MUC_MAU / "day_mau.csv", cau_hinh.luoc_do["cot_bat_buoc_day"])
    bo_cat = BoNapJson(
        THU_MUC_MAU / "category_mau.json", cau_hinh.luoc_do["cot_bat_buoc_cat"]
    )
    df_hop = BoHopNhatNguon(bo_day, bo_cat, cau_hinh).hop_nhat()
    return lam_sach(df_hop)


def test_tong_hop_theo_nhom_linh_vuc() -> None:
    """Kiem thu tong_hop tinh dung tong so bai va ty trong cong lai bang 100%."""
    df_sach = _tao_bang_sach_mau()
    bang = tong_hop(df_sach, ["nhom_linh_vuc_chinh"])

    assert int(bang["so_bai_bao"].sum()) == len(df_sach)
    assert abs(float(bang["ty_trong_phan_tram"].sum()) - 100.0) <= 0.2
    assert "trung_vi_so_tac_gia" in bang.columns
    assert "ty_le_co_doi_pct" in bang.columns


def test_tong_hop_thieu_cot() -> None:
    """Ca bien: tong_hop voi cot khong ton tai phai phat ra ThieuCotError."""
    df_sach = _tao_bang_sach_mau()
    with pytest.raises(ThieuCotError):
        tong_hop(df_sach, ["cot_khong_ton_tai"])


def test_tong_hop_danh_sach_nhom_rong() -> None:
    """Ca bien: tong_hop voi danh sach cot nhom rong phat ra LoiCauHinhError."""
    df_sach = _tao_bang_sach_mau()
    with pytest.raises(LoiCauHinhError):
        tong_hop(df_sach, [])


def test_tra_loi_cau_hoi_du_nam_cau_hoi() -> None:
    """Kiem thu tra_loi_cau_hoi tra ve tu dien gia tri don dap ung du 5 cau hoi."""
    df_sach = _tao_bang_sach_mau()
    ket_qua = tra_loi_cau_hoi(df_sach)

    assert len(ket_qua) >= 15
    assert all(isinstance(v, (int, float, str)) for v in ket_qua.values())
    assert ket_qua["danh_muc_quy_mo_lon_nhat_gan_day"] == "cs.LG"
    assert ket_qua["cap_danh_muc_dong_xuat_hien_nhieu_nhat"] != "Khong co"


def test_tra_loi_cau_hoi_bang_rong() -> None:
    """Ca bien: tra_loi_cau_hoi voi bang rong phai phat ra LoiDuLieuRongError."""
    df_sach = _tao_bang_sach_mau().iloc[0:0]
    with pytest.raises(LoiDuLieuRongError):
        tra_loi_cau_hoi(df_sach)


def test_tra_loi_cau_hoi_cot_toan_thieu() -> None:
    """Ca bien: cot nam_cong_bo toan NaN phai phat ra LoiDinhDangDuLieuError."""
    df_sach = _tao_bang_sach_mau().copy()
    df_sach["nam_cong_bo"] = np.nan
    with pytest.raises(LoiDinhDangDuLieuError):
        tra_loi_cau_hoi(df_sach)


def test_bo_phan_tich_len_va_cau_hinh_eq() -> None:
    """Kiem thu phuong thuc dac biet __len__ cua BoPhanTichXuHuong va __eq__ cua CauHinh."""
    df_sach = _tao_bang_sach_mau()
    ch1 = CauHinh.mac_dinh()
    ch2 = CauHinh.mac_dinh()
    assert ch1 == ch2

    bo_pt = BoPhanTichXuHuong(df_sach, ch1)
    assert len(bo_pt) == 9
    assert bo_pt.nam_min == 2007
    assert bo_pt.nam_max == 2025
