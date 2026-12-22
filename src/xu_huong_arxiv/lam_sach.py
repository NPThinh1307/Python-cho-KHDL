"""Lop lam sach du lieu arXiv va hai ham cong khai lam_sach, thong_ke_lam_sach."""

import json
import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BoNapDuLieu,
    LoiDinhDangDuLieuError,
    LoiDuLieuRongError,
    ThieuCotError,
)
from .nap import BoNapDanhMuc

logger = logging.getLogger(__name__)


class BoLamSachArxiv:
    """Thuc hien quy trinh lam sach du lieu arXiv khong lam bien doi bang goc.

    Tham so:
        cau_hinh: doi tuong CauHinh chua luoc do, nguong va quy tac chuan hoa.
        bang_danh_muc: bang anh xa ma_danh_muc -> (ten_linh_vuc, nhom_linh_vuc).

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le khi khoi tao.
    """

    def __init__(
        self,
        cau_hinh: CauHinh | None = None,
        bang_danh_muc: pd.DataFrame | None = None,
    ) -> None:
        """Khoi tao bo lam sach voi cau hinh va bang tra cuu danh muc (neu co).

        Tham so:
            cau_hinh: doi tuong CauHinh; mac dinh doc tu cau_hinh.yaml.
            bang_danh_muc: bang tra cuu danh muc tuy chon; tu dong nap neu co tep ngoai.

        Tra ve:
            None.

        Ngoai le:
            Khong phat sinh ngoai le khi khoi tao.
        """
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        self._ban_do_danh_muc: dict[str, tuple[str, str]] = {}
        self._nap_ban_do_danh_muc(bang_danh_muc)

    @property
    def cau_hinh(self) -> CauHinh:
        """Tra ve doi tuong cau hinh dang duoc bo lam sach su dung.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Doi tuong CauHinh.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._cau_hinh

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong BoLamSachArxiv.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Chuoi mo ta so danh muc da anh xa va tien to id chuan.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return (
            f"BoLamSachArxiv(so_danh_muc={len(self._ban_do_danh_muc)}, "
            f"tien_to_id={self._cau_hinh.tien_to_id!r})"
        )

    def _nap_ban_do_danh_muc(self, bang_danh_muc: pd.DataFrame | None) -> None:
        """Xay dung tu dien anh xa danh muc tu bang truyen vao hoac tep ngoai.

        Tham so:
            bang_danh_muc: DataFrame danh muc tuy chon.

        Tra ve:
            None.

        Ngoai le:
            Khong phat sinh ngoai le neu tep ngoai khong ton tai (dung quy tac du phong).
        """
        df_dm = bang_danh_muc
        if df_dm is None:
            duong_dan_dm: Path = self._cau_hinh.duong_dan["danh_muc_ngoai"]
            if duong_dan_dm.exists() and duong_dan_dm.is_file():
                bo_nap = BoNapDanhMuc(
                    duong_dan_dm, self._cau_hinh.luoc_do["cot_bat_buoc_danh_muc"]
                )
                df_dm = bo_nap.nap()

        if df_dm is not None and not df_dm.empty:
            for ma, ten, nhom in zip(
                df_dm["ma_danh_muc"].astype(str).str.strip(),
                df_dm["ten_linh_vuc"].astype(str).str.strip(),
                df_dm["nhom_linh_vuc"].astype(str).str.strip(),
                strict=False,
            ):
                self._ban_do_danh_muc[ma] = (ten, nhom)

    def _kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra bang dau vao khong rong, du cot bat buoc va khong toan gia tri thieu.

        Tham so:
            df: bang DataFrame dau vao can lam sach.

        Tra ve:
            None.

        Ngoai le:
            LoiDuLieuRongError: khi bang rong.
            ThieuCotError: khi thieu mot trong cac cot bat buoc.
            LoiDinhDangDuLieuError: khi mot cot bat buoc toan gia tri thieu/rong.
        """
        if df.empty:
            raise LoiDuLieuRongError("Bang du lieu dau vao rong, khong the lam sach.")

        cot_bat_buoc = list(self._cau_hinh.luoc_do["cot_bat_buoc_hop_nhat"])
        thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
        if thieu:
            raise ThieuCotError(
                f"Bang dau vao thieu cot bat buoc de lam sach: {', '.join(thieu)}"
            )

        for cot in cot_bat_buoc:
            la_thieu = df[cot].isna() | df[cot].astype(str).str.strip().eq("")
            if bool(la_thieu.all()):
                raise LoiDinhDangDuLieuError(
                    f"Cot bat buoc '{cot}' chua toan gia tri thieu hoac rong."
                )

    @staticmethod
    def trich_xuat_thong_tin_versions(
        cot_versions: pd.Series,
    ) -> tuple[pd.Series, pd.Series, int]:
        """Trich xuat ngay cong bo v1 va so luong phien ban tu cot JSON versions.

        Tham so:
            cot_versions: Series chua chuoi JSON hoac danh sach dict cac phien ban.

        Tra ve:
            Bo ba (ngay_v1_str Series, so_phien_ban Series, so_dong_loi int).

        Ngoai le:
            Khong phat sinh ngoai le; dong loi duoc tra ve NaN va dem vao so_dong_loi.
        """
        la_na = cot_versions.isna()
        chuoi = cot_versions.where(~la_na, None).astype("string").str.strip()
        la_hop_le_nhanh = (
            (~la_na)
            & chuoi.str.startswith("[")
            & chuoi.str.endswith("]")
        )

        ngay_series = pd.Series(None, index=cot_versions.index, dtype="object")
        so_pb_series = pd.Series(np.nan, index=cot_versions.index, dtype="float64")

        if bool(la_hop_le_nhanh.any()):
            chuoi_nhanh = chuoi.loc[la_hop_le_nhanh]
            ngay_trich = chuoi_nhanh.str.extract(
                r'"version"\s*:\s*"v1"\s*,\s*"created"\s*:\s*"([^"]+)"',
                expand=False,
            )
            dem_pb = chuoi_nhanh.str.count(r'"version"\s*:').astype("float64")
            dat_nhanh = ngay_trich.notna() & (dem_pb > 0)
            idx_dat = ngay_trich.index[dat_nhanh]
            ngay_series.loc[idx_dat] = ngay_trich.loc[idx_dat].astype("object")
            so_pb_series.loc[idx_dat] = dem_pb.loc[idx_dat]

        # Chi xu ly du phong bang json.loads cho cac dong ngoai le hoac loi cu phap
        can_du_phong = (~la_na) & ngay_series.isna()
        so_loi = 0
        if bool(can_du_phong.any()):
            for idx, gia_tri in cot_versions.loc[can_du_phong].items():
                if isinstance(gia_tri, list):
                    ds = gia_tri
                else:
                    chuoi_gt = str(gia_tri).strip()
                    if not chuoi_gt:
                        continue
                    try:
                        ds = json.loads(chuoi_gt)
                    except (ValueError, TypeError):
                        so_loi += 1
                        continue
                if isinstance(ds, list) and len(ds) > 0:
                    ngay_v1 = None
                    for muc in ds:
                        if isinstance(muc, dict) and muc.get("version") == "v1":
                            ngay_v1 = muc.get("created")
                            break
                    if ngay_v1 is None and isinstance(ds[0], dict):
                        ngay_v1 = ds[0].get("created")
                    if ngay_v1 is not None:
                        ngay_series.at[idx] = ngay_v1
                        so_pb_series.at[idx] = float(len(ds))
                        continue
                so_loi += 1

        return ngay_series, so_pb_series, so_loi

    @staticmethod
    def dem_so_tac_gia(cot_authors_parsed: pd.Series) -> tuple[pd.Series, int]:
        """Dem so tac gia cua moi bai bao tu cot JSON authors_parsed.

        Tham so:
            cot_authors_parsed: Series chua chuoi JSON hoac danh sach tac gia da tach.

        Tra ve:
            Bo hai (so_tac_gia Series, so_dong_loi int).

        Ngoai le:
            Khong phat sinh ngoai le; dong sai cu phap duoc gan NaN va dem vao so_dong_loi.
        """
        la_na = cot_authors_parsed.isna()
        chuoi = cot_authors_parsed.where(~la_na, None).astype("string").str.strip()
        la_nhanh = (~la_na) & chuoi.str.startswith("[[") & chuoi.str.endswith("]]")

        so_tg_series = pd.Series(np.nan, index=cot_authors_parsed.index, dtype="float64")
        if bool(la_nhanh.any()):
            dem_ngan = chuoi.loc[la_nhanh].str.count(r"\],\s*\[")
            so_tg_series.loc[la_nhanh] = (dem_ngan + 1).astype("float64")

        can_du_phong = (~la_na) & so_tg_series.isna()
        so_loi = 0
        if bool(can_du_phong.any()):
            for idx, gia_tri in cot_authors_parsed.loc[can_du_phong].items():
                if isinstance(gia_tri, list):
                    if len(gia_tri) > 0:
                        so_tg_series.at[idx] = float(len(gia_tri))
                    else:
                        so_loi += 1
                    continue
                chuoi_gt = str(gia_tri).strip()
                if not chuoi_gt:
                    continue
                try:
                    ds = json.loads(chuoi_gt)
                    if isinstance(ds, list) and len(ds) > 0:
                        so_tg_series.at[idx] = float(len(ds))
                        continue
                except (ValueError, TypeError):
                    pass
                so_loi += 1

        return so_tg_series, so_loi

    @classmethod
    def chuan_hoa_cot_danh_muc(cls, cot_categories: pd.Series) -> pd.Series:
        """Chuan hoa ca cot categories bang cach chi xu ly tren cac gia tri duy nhat.

        Tham so:
            cot_categories: Series chuoi categories tho.

        Tra ve:
            Series chuoi categories da loai khoang trang thua va ma trung lap.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        duy_nhat = cot_categories.dropna().unique()
        ban_do = {gt: cls.chuan_hoa_chuoi_danh_muc(gt) for gt in duy_nhat}
        return cot_categories.map(ban_do)

    @staticmethod
    def chuan_hoa_chuoi_danh_muc(gia_tri: Any) -> str | None:
        """Chuan hoa chuoi categories thanh cac ma duy nhat phan tach bang mot dau cach.

        Tham so:
            gia_tri: gia tri chuoi categories cua mot bai bao.

        Tra ve:
            Chuoi cac ma danh muc da loai khoang trang thua va trung lap, hoac None.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        if pd.isna(gia_tri):
            return None
        cac_ma = str(gia_tri).strip().split()
        if not cac_ma:
            return None
        duy_nhat = list(dict.fromkeys(cac_ma))
        return " ".join(duy_nhat)

    def anh_xa_danh_muc(self, ma_danh_muc: str) -> tuple[str, str]:
        """Anh xa ma danh muc arXiv sang (ten_linh_vuc, nhom_linh_vuc).

        Tham so:
            ma_danh_muc: ma danh muc don le, vi du 'cs.LG' hoac 'quant-ph'.

        Tra ve:
            Bo hai chuoi (ten_linh_vuc, nhom_linh_vuc).

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        ma = str(ma_danh_muc).strip()
        if ma in self._ban_do_danh_muc:
            return self._ban_do_danh_muc[ma]

        quy_tac = self._cau_hinh.chuan_hoa_danh_muc.get("quy_tac_nhom_du_phong", {})
        mac_dinh = str(self._cau_hinh.chuan_hoa_danh_muc.get("nhom_mac_dinh", "Khac"))
        if ma in quy_tac:
            return (ma, str(quy_tac[ma]))

        tien_to = ma.split(".", 1)[0]
        if tien_to in quy_tac:
            return (ma, str(quy_tac[tien_to]))
        return (ma, mac_dinh)

    def _gan_giai_doan(self, nam_series: pd.Series) -> pd.Series:
        """Gan nhan giai doan thoi gian theo cac moc trong cau_hinh.yaml.

        Tham so:
            nam_series: Series so nguyen nam cong bo bai bao.

        Tra ve:
            Series chuoi nhan giai doan tuong ung voi moi bai bao.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        moc_list = self._cau_hinh.cac_moc_giai_doan
        dieu_kien = [
            (nam_series >= int(moc["tu_nam"])) & (nam_series <= int(moc["den_nam"]))
            for moc in moc_list
        ]
        lua_chon = [str(moc["ten"]) for moc in moc_list]
        nhan = np.select(dieu_kien, lua_chon, default="Khac")
        return pd.Series(nhan, index=nam_series.index, dtype="object")

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang du lieu hop nhat arXiv ma khong sua bang goc truyen vao.

        Tham so:
            df: bang DataFrame hop nhat giua day.csv va category.json.

        Tra ve:
            Bang DataFrame sach gom cac cot chuan hoa phuc vu khau phan tich.

        Ngoai le:
            LoiDuLieuRongError: khi bang dau vao rong hoac khong con dong hop le.
            ThieuCotError: khi thieu cot bat buoc.
            LoiDinhDangDuLieuError: khi cot bat buoc toan gia tri thieu.
        """
        self._kiem_tra_dau_vao(df)
        so_dong_vao = len(df)
        ket_qua = df.copy(deep=True)

        # 1. Chuan hoa id ve dang https://arxiv.org/abs/<ma> truoc khi doi chieu trung
        tien_to = self._cau_hinh.tien_to_id
        ket_qua["id"] = BoNapDuLieu.chuan_hoa_cot_id(ket_qua["id"], tien_to)
        truoc_loai_id = len(ket_qua)
        ket_qua = ket_qua.dropna(subset=["id"])
        loai_thieu_id = truoc_loai_id - len(ket_qua)

        # 2. Loai ban ghi trung id mot cach xac dinh (chi sap xep phan bi trung de toi uu)
        truoc_loai_trung = len(ket_qua)
        la_trung_id = ket_qua["id"].duplicated(keep=False)
        if bool(la_trung_id.any()):
            phan_khong_trung = ket_qua.loc[~la_trung_id]
            phan_trung = ket_qua.loc[la_trung_id]
            if "update_date" in phan_trung.columns:
                phan_trung = phan_trung.sort_values(
                    by=["id", "update_date"],
                    ascending=[True, True],
                    na_position="first",
                    kind="mergesort",
                )
            else:
                phan_trung = phan_trung.sort_values(by=["id"], kind="mergesort")
            phan_trung = phan_trung.drop_duplicates(subset=["id"], keep="last")
            ket_qua = pd.concat([phan_khong_trung, phan_trung], ignore_index=False)
            ket_qua = ket_qua.sort_index()
        loai_trung = truoc_loai_trung - len(ket_qua)

        # 3. Trich xuat ngay v1 va so phien ban tu cot versions
        ngay_str, so_pb, loi_versions = self.trich_xuat_thong_tin_versions(
            ket_qua["versions"]
        )
        ngay_v1 = pd.to_datetime(
            ngay_str,
            format="%a, %d %b %Y %H:%M:%S %Z",
            utc=True,
            errors="coerce",
        )
        can_doc_lai = ngay_str.notna() & ngay_v1.isna()
        if bool(can_doc_lai.any()):
            ngay_v1.loc[can_doc_lai] = pd.to_datetime(
                ngay_str.loc[can_doc_lai], utc=True, errors="coerce"
            )
        ket_qua["ngay_v1"] = ngay_v1.dt.strftime("%Y-%m-%d")
        ket_qua["nam_cong_bo"] = ngay_v1.dt.year
        ket_qua["thang_cong_bo"] = ngay_v1.dt.month
        ket_qua["so_phien_ban"] = so_pb

        # 4. Trich xuat so tac gia tu cot authors_parsed
        so_tg, loi_tac_gia = self.dem_so_tac_gia(ket_qua["authors_parsed"])
        ket_qua["so_tac_gia"] = so_tg

        # 5. Chuan hoa categories, tinh so danh muc va gan nhan lien nganh
        ket_qua["categories_chuan"] = self.chuan_hoa_cot_danh_muc(ket_qua["categories"])
        ket_qua["title"] = ket_qua["title"].astype("object")
        la_title_hop_le = (
            ket_qua["title"].notna() & ket_qua["title"].astype(str).str.strip().ne("")
        )

        # 6. Loai dong thieu/sai truong cot loi sau khi trich xuat
        nam_min = int(self._cau_hinh.phan_tich.get("nam_min_hop_le", 1990))
        nam_max = int(self._cau_hinh.phan_tich.get("nam_max_hop_le", 2030))
        hop_le = (
            la_title_hop_le
            & ket_qua["nam_cong_bo"].notna()
            & (ket_qua["nam_cong_bo"] >= nam_min)
            & (ket_qua["nam_cong_bo"] <= nam_max)
            & ket_qua["so_phien_ban"].notna()
            & (ket_qua["so_phien_ban"] >= 1)
            & ket_qua["so_tac_gia"].notna()
            & (ket_qua["so_tac_gia"] >= 1)
            & ket_qua["categories_chuan"].notna()
        )
        so_loai_khong_hop_le = int((~hop_le).sum())
        ket_qua = ket_qua.loc[hop_le].copy()

        if ket_qua.empty:
            raise LoiDuLieuRongError(
                "Khong con ban ghi hop le nao sau khi loai cac dong thieu/sai dinh dang."
            )

        ket_qua["nam_cong_bo"] = ket_qua["nam_cong_bo"].astype(int)
        ket_qua["thang_cong_bo"] = ket_qua["thang_cong_bo"].astype(int)
        ket_qua["so_phien_ban"] = ket_qua["so_phien_ban"].astype(int)
        ket_qua["so_tac_gia"] = ket_qua["so_tac_gia"].astype(int)
        ket_qua["giai_doan"] = self._gan_giai_doan(ket_qua["nam_cong_bo"])

        # 7. Tach danh muc chinh, tinh so danh muc va anh xa linh vuc
        tach_cat = ket_qua["categories_chuan"].str.split()
        ket_qua["danh_muc_chinh"] = tach_cat.str[0]
        ket_qua["so_danh_muc"] = tach_cat.str.len().astype(int)
        nguong_ln = int(
            self._cau_hinh.phan_tich.get("nguong_lien_nganh_so_danh_muc", 2)
        )
        ket_qua["la_lien_nganh"] = ket_qua["so_danh_muc"] >= nguong_ln

        danh_muc_duy_nhat = ket_qua["danh_muc_chinh"].unique()
        anh_xa_ten = {
            ma: self.anh_xa_danh_muc(ma)[0] for ma in danh_muc_duy_nhat
        }
        anh_xa_nhom = {
            ma: self.anh_xa_danh_muc(ma)[1] for ma in danh_muc_duy_nhat
        }
        ket_qua["ten_linh_vuc_chinh"] = ket_qua["danh_muc_chinh"].map(anh_xa_ten)
        ket_qua["nhom_linh_vuc_chinh"] = ket_qua["danh_muc_chinh"].map(anh_xa_nhom)

        # 8. Chuan hoa co xuat ban chinh thuc (doi va journal-ref)
        if "doi" in ket_qua.columns:
            ket_qua["co_doi"] = (
                ket_qua["doi"].notna() & ket_qua["doi"].astype(str).str.strip().ne("")
            )
        else:
            ket_qua["co_doi"] = False

        cot_jref = (
            "journal-ref"
            if "journal-ref" in ket_qua.columns
            else ("journal_ref" if "journal_ref" in ket_qua.columns else None)
        )
        if cot_jref is not None:
            ket_qua["co_journal_ref"] = (
                ket_qua[cot_jref].notna()
                & ket_qua[cot_jref].astype(str).str.strip().ne("")
            )
        else:
            ket_qua["co_journal_ref"] = False

        ket_qua["co_xuat_ban_chinh_thuc"] = (
            ket_qua["co_doi"] | ket_qua["co_journal_ref"]
        )

        # 9. Chuan hoa tieu de va chon thu tu cot gon gang, xac dinh
        ket_qua["title"] = (
            ket_qua["title"].astype(str).str.replace(r"\s+", " ", regex=True).str.strip()
        )
        cac_cot_ra = [
            "id",
            "title",
            "ngay_v1",
            "nam_cong_bo",
            "thang_cong_bo",
            "giai_doan",
            "categories_chuan",
            "danh_muc_chinh",
            "ten_linh_vuc_chinh",
            "nhom_linh_vuc_chinh",
            "so_danh_muc",
            "la_lien_nganh",
            "so_tac_gia",
            "so_phien_ban",
            "co_doi",
            "co_journal_ref",
            "co_xuat_ban_chinh_thuc",
        ]
        ket_qua = ket_qua[cac_cot_ra].reset_index(drop=True)

        logger.info(
            "Hoan tat lam sach: vao=%d, ra=%d, loai_thieu_id=%d, "
            "loai_trung=%d, loai_khong_hop_le=%d (loi_versions=%d, loi_tac_gia=%d).",
            so_dong_vao,
            len(ket_qua),
            loai_thieu_id,
            loai_trung,
            so_loai_khong_hop_le,
            loi_versions,
            loi_tac_gia,
        )
        return ket_qua

    def thong_ke_lam_sach(
        self, truoc: pd.DataFrame, sau: pd.DataFrame
    ) -> dict[str, int]:
        """Tinh so lieu bon nhom khuyet tat da xu ly giua bang truoc va sau lam sach.

        Tham so:
            truoc: bang DataFrame truoc khi lam sach.
            sau: bang DataFrame sau khi lam sach.

        Tra ve:
            Tu dien dung 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai,
            danh_muc_chuan_hoa.

        Ngoai le:
            LoiDuLieuRongError: khi bang truoc rong.
            ThieuCotError: khi bang truoc thieu cot id hoac categories.
        """
        if truoc.empty:
            raise LoiDuLieuRongError("Bang truoc lam sach rong, khong the thong ke.")
        for cot_can in ("id", "categories"):
            if cot_can not in truoc.columns:
                raise ThieuCotError(
                    f"Bang truoc lam sach thieu cot bat buoc de thong ke: {cot_can}"
                )

        # 1. gia_tri_thieu: tong so o NaN/chuoi rong trong cac cot kiem tra thieu cua bang truoc
        cot_kiem_tra = [
            cot
            for cot in self._cau_hinh.luoc_do.get("cot_kiem_tra_thieu", [])
            if cot in truoc.columns
        ]
        gia_tri_thieu = 0
        for cot in cot_kiem_tra:
            la_na = truoc[cot].isna()
            la_rong = (~la_na) & truoc[cot].astype(str).str.strip().eq("")
            gia_tri_thieu += int((la_na | la_rong).sum())

        # 2. ban_ghi_trung: so ban ghi trung ma id sau khi chuan hoa tien to URL
        tien_to = self._cau_hinh.tien_to_id
        id_chuan = BoNapDuLieu.chuan_hoa_cot_id(truoc["id"], tien_to)
        ban_ghi_trung = int(id_chuan.dropna().duplicated().sum())

        # 3. kieu_sai: so id thieu tien to URL + so o versions/authors_parsed sai cu phap
        id_hop_le = truoc["id"].dropna().astype(str).str.strip()
        id_hop_le = id_hop_le[id_hop_le.ne("")]
        so_id_thieu_tien_to = int((~id_hop_le.str.startswith(tien_to)).sum())

        loi_versions = 0
        if "versions" in truoc.columns:
            _, _, loi_versions = self.trich_xuat_thong_tin_versions(truoc["versions"])
        loi_tac_gia = 0
        if "authors_parsed" in truoc.columns:
            _, loi_tac_gia = self.dem_so_tac_gia(truoc["authors_parsed"])
        kieu_sai = so_id_thieu_tien_to + loi_versions + loi_tac_gia

        # 4. danh_muc_chuan_hoa: so dong co categories thay doi khoang trang/trung ma
        #    hoac chua ma danh muc cu can anh xa ve nhom chuan
        danh_muc_cu = set(
            self._cau_hinh.chuan_hoa_danh_muc.get("danh_muc_cu_can_anh_xa", [])
        )
        cat_goc = truoc["categories"].dropna().astype(str)
        duy_nhat_cat = cat_goc.unique()
        ban_do_bi_sua: dict[str, bool] = {}
        for gt in duy_nhat_cat:
            chuan = self.chuan_hoa_chuoi_danh_muc(gt)
            doi_chuoi = gt != chuan
            co_ma_cu = bool(
                chuan is not None and any(ma in danh_muc_cu for ma in chuan.split())
            )
            ban_do_bi_sua[gt] = doi_chuoi or co_ma_cu
        danh_muc_chuan_hoa = int(cat_goc.map(ban_do_bi_sua).sum())

        logger.info(
            "Thong ke lam sach (truoc=%d -> sau=%d): gia_tri_thieu=%d, "
            "ban_ghi_trung=%d, kieu_sai=%d, danh_muc_chuan_hoa=%d.",
            len(truoc),
            len(sau),
            gia_tri_thieu,
            ban_ghi_trung,
            kieu_sai,
            danh_muc_chuan_hoa,
        )
        return {
            "gia_tri_thieu": int(gia_tri_thieu),
            "ban_ghi_trung": int(ban_ghi_trung),
            "kieu_sai": int(kieu_sai),
            "danh_muc_chuan_hoa": int(danh_muc_chuan_hoa),
        }


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang du lieu arXiv ma khong lam thay doi DataFrame truyen vao.

    Tham so:
        df: bang du lieu tho sau khi hop nhat day.csv va category.json.

    Tra ve:
        Bang DataFrame da duoc lam sach, chuan hoa id, thoi gian va danh muc.

    Ngoai le:
        LoiDuLieuRongError: khi bang dau vao rong hoac khong con dong hop le.
        ThieuCotError: khi bang dau vao thieu cot bat buoc.
        LoiDinhDangDuLieuError: khi mot cot bat buoc toan gia tri thieu.
    """
    return BoLamSachArxiv(CauHinh.mac_dinh()).lam_sach(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke so luong bon nhom khuyet tat da xu ly giua bang truoc va sau.

    Tham so:
        truoc: bang du lieu truoc khi lam sach.
        sau: bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien co dung 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai,
        danh_muc_chuan_hoa.

    Ngoai le:
        LoiDuLieuRongError: khi bang truoc rong.
        ThieuCotError: khi bang truoc thieu cot bat buoc de thong ke.
    """
    return BoLamSachArxiv(CauHinh.mac_dinh()).thong_ke_lam_sach(truoc, sau)
