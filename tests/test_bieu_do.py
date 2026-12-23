"""Kiem thu khau ve bieu do va giao dien dong lenh chay.py."""

import sys
from pathlib import Path

import pandas as pd
import pytest

from xu_huong_arxiv import lam_sach, ve_bieu_do
from xu_huong_arxiv.cau_hinh import CauHinh
from xu_huong_arxiv.lop_co_so import LoiDuLieuRongError, ThieuCotError
from xu_huong_arxiv.nap import BoHopNhatNguon, BoNapCsv, BoNapJson

THU_MUC_GOC = Path(__file__).resolve().parent.parent
THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _tao_bang_sach_mau() -> pd.DataFrame:
    """Tao bang sach chuan tu du lieu mau de phuc vu kiem thu ve bieu do."""
    cau_hinh = CauHinh.mac_dinh()
    bo_day = BoNapCsv(THU_MUC_MAU / "day_mau.csv", cau_hinh.luoc_do["cot_bat_buoc_day"])
    bo_cat = BoNapJson(
        THU_MUC_MAU / "category_mau.json", cau_hinh.luoc_do["cot_bat_buoc_cat"]
    )
    df_hop = BoHopNhatNguon(bo_day, bo_cat, cau_hinh).hop_nhat()
    return lam_sach(df_hop)


def test_ve_bieu_do_xuat_du_nam_hinh_png(tmp_path: Path) -> None:
    """Kiem thu ve_bieu_do xuat du 5 tep PNG hop le vao thu muc dau ra."""
    df_sach = _tao_bang_sach_mau()
    ds_hinh = ve_bieu_do(df_sach, tmp_path)

    assert len(ds_hinh) == 5
    for tep in ds_hinh:
        assert tep.parent == tmp_path
        assert tep.suffix == ".png"
        assert tep.exists()
        assert tep.stat().st_size > 1000


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Ca bien: ve_bieu_do voi bang rong phai phat ra LoiDuLieuRongError."""
    df_rong = _tao_bang_sach_mau().iloc[0:0]
    with pytest.raises(LoiDuLieuRongError):
        ve_bieu_do(df_rong, tmp_path)


def test_ve_bieu_do_thieu_cot(tmp_path: Path) -> None:
    """Ca bien: ve_bieu_do voi bang thieu cot bat buoc phai phat ra ThieuCotError."""
    df_thieu = pd.DataFrame({"id": ["https://arxiv.org/abs/0704.0001"]})
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu, tmp_path)


def test_chay_cli_giai_doan_khong_hop_le() -> None:
    """Kiem thu diem vao chay.py tra ve ma thoat khac 0 khi --giai-doan sai."""
    if str(THU_MUC_GOC) not in sys.path:
        sys.path.insert(0, str(THU_MUC_GOC))
    import chay

    ma_thoat = chay.main(["--giai-doan", "khong-ton-tai"])
    assert ma_thoat != 0
