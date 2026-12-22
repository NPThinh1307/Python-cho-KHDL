"""Kiem thu khau nap va hop nhat du lieu nguon."""

from pathlib import Path

import pytest

from xu_huong_arxiv import nap_du_lieu
from xu_huong_arxiv.cau_hinh import CauHinh
from xu_huong_arxiv.lop_co_so import (
    LoiDinhDangDuLieuError,
    LoiDuLieuRongError,
    ThieuCotError,
)
from xu_huong_arxiv.nap import BoHopNhatNguon, BoNapCsv, BoNapDanhMuc, BoNapJson

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def test_nap_du_lieu_csv_hop_le() -> None:
    """Kiem thu nap tep day_mau.csv giu dung kieu chuoi cho cot id."""
    df = nap_du_lieu(THU_MUC_MAU / "day_mau.csv")
    assert len(df) == 11
    assert "0704.0001" in df["id"].values
    assert "https://arxiv.org/abs/0704.0001" in df["id"].values


def test_nap_du_lieu_json_hop_le() -> None:
    """Kiem thu nap tep category_mau.json dang JSON Lines."""
    df = nap_du_lieu(THU_MUC_MAU / "category_mau.json")
    assert len(df) == 10
    assert "categories" in df.columns


def test_nap_du_lieu_bang_rong(tmp_path: Path) -> None:
    """Ca bien 1: nap tep CSV rong phai phat ra LoiDuLieuRongError."""
    tep_rong = tmp_path / "rong.csv"
    tep_rong.write_text("id,title,versions,authors_parsed\n", encoding="utf-8")
    with pytest.raises(LoiDuLieuRongError):
        nap_du_lieu(tep_rong)


def test_nap_du_lieu_thieu_cot(tmp_path: Path) -> None:
    """Ca bien 2: nap tep CSV thieu cot bat buoc phai phat ra ThieuCotError."""
    tep_thieu = tmp_path / "thieu_cot.csv"
    tep_thieu.write_text("id,title\n0704.0001,Bai bao mau\n", encoding="utf-8")
    with pytest.raises(ThieuCotError):
        nap_du_lieu(tep_thieu)


def test_nap_du_lieu_sai_dinh_dang(tmp_path: Path) -> None:
    """Kiem thu nap tep khong ho tro dinh dang phat ra LoiDinhDangDuLieuError."""
    tep_la = tmp_path / "du_lieu.txt"
    tep_la.write_text("noi dung bat ky", encoding="utf-8")
    with pytest.raises(LoiDinhDangDuLieuError):
        nap_du_lieu(tep_la)


def test_bo_nap_danh_muc_len_va_getitem() -> None:
    """Kiem thu cac phuong thuc dac biet __len__ va __getitem__ cua BoNapDanhMuc."""
    bo_dm = BoNapDanhMuc(THU_MUC_MAU / "danh_muc_mau.csv")
    df_dm = bo_dm.nap()
    assert len(bo_dm) == len(df_dm) == 10
    assert bo_dm["cs.LG"] == ("Machine Learning", "Khoa hoc May tinh")
    with pytest.raises(LoiDinhDangDuLieuError):
        _ = bo_dm["ma.khong.ton.tai"]


def test_bo_hop_nhat_nguon_doi_chieu_khoa_mo_coi() -> None:
    """Kiem thu hop nhat hai nguon dem chinh xac khoa khop va khoa mo coi."""
    cau_hinh = CauHinh.mac_dinh()
    bo_day = BoNapCsv(THU_MUC_MAU / "day_mau.csv", cau_hinh.luoc_do["cot_bat_buoc_day"])
    bo_cat = BoNapJson(
        THU_MUC_MAU / "category_mau.json", cau_hinh.luoc_do["cot_bat_buoc_cat"]
    )
    bo_hop = BoHopNhatNguon(bo_day, bo_cat, cau_hinh)
    df_hop = bo_hop.hop_nhat()

    # 11 dong day_mau (1 trung, 1 mo coi 9999.00001) -> 10 dong khop (van giu 1 dong trung tho)
    assert len(df_hop) == 10
    assert bo_hop.thong_ke_doi_chieu["so_id_khop"] == 9
    assert bo_hop.thong_ke_doi_chieu["so_id_mo_coi_day"] == 1
    assert bo_hop.thong_ke_doi_chieu["so_id_mo_coi_cat"] == 1
