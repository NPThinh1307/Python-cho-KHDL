"""Lop phan tich xu huong arXiv va hai ham cong khai tong_hop, tra_loi_cau_hoi."""

import logging
from collections import Counter
from itertools import combinations

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    LoiCauHinhError,
    LoiDinhDangDuLieuError,
    LoiDuLieuRongError,
    ThieuCotError,
)
from .nap import BoNapDanhMuc

logger = logging.getLogger(__name__)


class BoPhanTichXuHuong:
    """Tong hop so lieu va tra loi nam cau hoi phan tich xu huong nghien cuu arXiv.

    Tham so:
        df: bang DataFrame da duoc lam sach.
        cau_hinh: doi tuong CauHinh chua nguong va moc giai doan.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        LoiDuLieuRongError: khi bang du lieu rong.
        ThieuCotError: khi bang thieu cot bat buoc sau lam sach.
        LoiDinhDangDuLieuError: khi cot bat buoc toan gia tri thieu.
    """

    def __init__(
        self,
        df: pd.DataFrame,
        cau_hinh: CauHinh | None = None,
    ) -> None:
        """Khoi tao bo phan tich va kiem tra tinh hop le cua bang sach.

        Tham so:
            df: bang du lieu sach dau vao.
            cau_hinh: doi tuong CauHinh tuy chon; mac dinh doc cau_hinh.yaml.

        Tra ve:
            None.

        Ngoai le:
            LoiDuLieuRongError: khi bang du lieu rong.
            ThieuCotError: khi bang thieu cot bat buoc.
            LoiDinhDangDuLieuError: khi cot cot loi toan gia tri thieu.
        """
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        self._kiem_tra_bang_sach(df)
        self._df = df
        self._thu_tu_giai_doan = [
            str(moc["ten"]) for moc in self._cau_hinh.cac_moc_giai_doan
        ]
        self._ban_do_ten_nhom: dict[str, tuple[str, str]] = self._xay_ban_do_danh_muc()

    def _kiem_tra_bang_sach(self, df: pd.DataFrame) -> None:
        """Kiem tra bang dau vao co day du cot sach va khong rong.

        Tham so:
            df: bang DataFrame can kiem tra.

        Tra ve:
            None.

        Ngoai le:
            LoiDuLieuRongError: khi bang rong.
            ThieuCotError: khi thieu cot bat buoc.
            LoiDinhDangDuLieuError: khi cot so/danh muc bat buoc toan NaN.
        """
        if df.empty:
            raise LoiDuLieuRongError("Bang du lieu sach rong, khong the phan tich.")
        cot_bat_buoc = list(self._cau_hinh.luoc_do["cot_bat_buoc_sach"])
        thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
        if thieu:
            raise ThieuCotError(
                f"Bang du lieu phan tich thieu cot bat buoc: {', '.join(thieu)}"
            )
        for cot in ("id", "nam_cong_bo", "categories_chuan", "nhom_linh_vuc_chinh"):
            if bool(df[cot].isna().all()):
                raise LoiDinhDangDuLieuError(
                    f"Cot bat buoc '{cot}' trong bang phan tich chua toan gia tri thieu."
                )

    def _xay_ban_do_danh_muc(self) -> dict[str, tuple[str, str]]:
        """Xay dung tu dien anh xa ma_danh_muc -> (ten_linh_vuc, nhom_linh_vuc).

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Tu dien anh xa ma danh muc sang ten va nhom linh vuc.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        ban_do: dict[str, tuple[str, str]] = {}
        duong_dan_dm = self._cau_hinh.duong_dan["danh_muc_ngoai"]
        if duong_dan_dm.exists() and duong_dan_dm.is_file():
            bo_nap = BoNapDanhMuc(
                duong_dan_dm, self._cau_hinh.luoc_do["cot_bat_buoc_danh_muc"]
            )
            df_dm = bo_nap.nap()
            for ma, ten, nhom in zip(
                df_dm["ma_danh_muc"],
                df_dm["ten_linh_vuc"],
                df_dm["nhom_linh_vuc"],
                strict=False,
            ):
                ban_do[str(ma)] = (str(ten), str(nhom))

        if not ban_do:
            cap_duy_nhat = self._df[
                ["danh_muc_chinh", "ten_linh_vuc_chinh", "nhom_linh_vuc_chinh"]
            ].drop_duplicates(subset=["danh_muc_chinh"])
            for ma, ten, nhom in zip(
                cap_duy_nhat["danh_muc_chinh"],
                cap_duy_nhat["ten_linh_vuc_chinh"],
                cap_duy_nhat["nhom_linh_vuc_chinh"],
                strict=False,
            ):
                ban_do[str(ma)] = (str(ten), str(nhom))
        return ban_do

    @property
    def nam_min(self) -> int:
        """Tra ve nam cong bo nho nhat co trong tap du lieu.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            So nguyen la nam nho nhat.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return int(self._df["nam_cong_bo"].min())

    @property
    def nam_max(self) -> int:
        """Tra ve nam cong bo lon nhat co trong tap du lieu.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            So nguyen la nam lon nhat.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return int(self._df["nam_cong_bo"].max())

    @property
    def khung_gan_day(self) -> tuple[int, int]:
        """Tra ve khoang nam (nam_dau, nam_cuoi) cua giai doan gan day.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bo hai so nguyen (nam_dau_gan_day, nam_cuoi_gan_day).

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        so_nam = int(self._cau_hinh.phan_tich.get("giai_doan_gan_day_so_nam", 5))
        nam_cuoi = self.nam_max
        nam_dau = max(self.nam_min, nam_cuoi - so_nam + 1)
        return (nam_dau, nam_cuoi)

    def __len__(self) -> int:
        """Tra ve so luong bai bao sach dang duoc phan tich.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            So dong cua bang du lieu sach.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return len(self._df)

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong BoPhanTichXuHuong.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Chuoi mo ta so bai bao va khoang nam phan tich.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return (
            f"BoPhanTichXuHuong(so_bai={len(self)}, "
            f"mien_nam={self.nam_min}-{self.nam_max})"
        )

    def _tra_ten_nhom(self, ma_danh_muc: str) -> tuple[str, str]:
        """Tra cuu (ten_linh_vuc, nhom_linh_vuc) cho mot ma danh muc bat ky.

        Tham so:
            ma_danh_muc: ma danh muc arXiv.

        Tra ve:
            Bo hai chuoi (ten_linh_vuc, nhom_linh_vuc).

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        if ma_danh_muc in self._ban_do_ten_nhom:
            return self._ban_do_ten_nhom[ma_danh_muc]
        quy_tac = self._cau_hinh.chuan_hoa_danh_muc.get("quy_tac_nhom_du_phong", {})
        mac_dinh = str(self._cau_hinh.chuan_hoa_danh_muc.get("nhom_mac_dinh", "Khac"))
        tien_to = ma_danh_muc.split(".", 1)[0]
        return (ma_danh_muc, str(quy_tac.get(ma_danh_muc, quy_tac.get(tien_to, mac_dinh))))

    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        """Tong hop cac chi so thong ke mo ta theo danh sach cot chi dinh.

        Tham so:
            theo: danh sach ten cot dung de nhom du lieu.

        Tra ve:
            Bang DataFrame tong hop gom quy mo, ty trong, lien nganh, tac gia,
            phien ban va ty le xuat ban chinh thuc.

        Ngoai le:
            LoiCauHinhError: khi danh sach `theo` rong.
            ThieuCotError: khi mot cot trong `theo` khong co trong df.
        """
        if not theo:
            raise LoiCauHinhError("Danh sach cot nhom `theo` khong duoc rong.")
        thieu = [cot for cot in theo if cot not in self._df.columns]
        if thieu:
            raise ThieuCotError(
                f"Khong the tong hop vi thieu cot trong df: {', '.join(thieu)}"
            )

        tong_bai = float(len(self._df))
        bang = (
            self._df.groupby(theo, dropna=False, observed=False)
            .agg(
                so_bai_bao=("id", "count"),
                ty_le_lien_nganh_pct=("la_lien_nganh", lambda s: float(s.mean() * 100.0)),
                trung_vi_so_tac_gia=("so_tac_gia", "median"),
                trung_binh_so_tac_gia=("so_tac_gia", "mean"),
                trung_binh_so_phien_ban=("so_phien_ban", "mean"),
                ty_le_co_doi_pct=("co_doi", lambda s: float(s.mean() * 100.0)),
                ty_le_co_journal_ref_pct=(
                    "co_journal_ref",
                    lambda s: float(s.mean() * 100.0),
                ),
                ty_le_xuat_ban_chinh_thuc_pct=(
                    "co_xuat_ban_chinh_thuc",
                    lambda s: float(s.mean() * 100.0),
                ),
            )
            .reset_index()
        )
        bang["ty_trong_phan_tram"] = np.round(
            bang["so_bai_bao"].to_numpy(dtype=float) / tong_bai * 100.0, 2
        )
        for cot_lam_tron in (
            "ty_le_lien_nganh_pct",
            "trung_vi_so_tac_gia",
            "trung_binh_so_tac_gia",
            "trung_binh_so_phien_ban",
            "ty_le_co_doi_pct",
            "ty_le_co_journal_ref_pct",
            "ty_le_xuat_ban_chinh_thuc_pct",
        ):
            bang[cot_lam_tron] = bang[cot_lam_tron].round(2)

        cot_dau = list(theo) + [
            "so_bai_bao",
            "ty_trong_phan_tram",
            "ty_le_lien_nganh_pct",
            "trung_vi_so_tac_gia",
            "trung_binh_so_tac_gia",
            "trung_binh_so_phien_ban",
            "ty_le_co_doi_pct",
            "ty_le_co_journal_ref_pct",
            "ty_le_xuat_ban_chinh_thuc_pct",
        ]
        return bang[cot_dau].sort_values(
            by=["so_bai_bao"] + list(theo),
            ascending=[False] + [True] * len(theo),
        ).reset_index(drop=True)

    def bang_tang_truong_gan_day(self) -> pd.DataFrame:
        """Cau hoi 1: Tinh quy mo bai bao, YoY (%) va CAGR (%) giai doan gan day theo danh muc.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame gom tung ma danh muc kem so bai gan day, YoY va CAGR.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        nam_dau, nam_cuoi = self.khung_gan_day
        nam_truoc = nam_cuoi - 1
        so_khoang_nam = max(nam_cuoi - nam_dau, 1)

        df_gan_day = self._df.loc[
            (self._df["nam_cong_bo"] >= nam_dau)
            & (self._df["nam_cong_bo"] <= nam_cuoi),
            ["nam_cong_bo", "categories_chuan"],
        ]

        # Tach cac ma danh muc cua tung bai bao de phan anh day du muc do phat trien
        tach = (
            df_gan_day.assign(ma_danh_muc=df_gan_day["categories_chuan"].str.split())
            .explode("ma_danh_muc")
            .dropna(subset=["ma_danh_muc"])
        )
        bang_nam = (
            tach.groupby(["ma_danh_muc", "nam_cong_bo"])
            .size()
            .unstack(fill_value=0)
        )

        tong_gan_day = bang_nam.sum(axis=1)
        bai_nam_dau = (
            bang_nam[nam_dau]
            if nam_dau in bang_nam.columns
            else pd.Series(0, index=bang_nam.index)
        )
        bai_nam_truoc = (
            bang_nam[nam_truoc]
            if nam_truoc in bang_nam.columns
            else pd.Series(0, index=bang_nam.index)
        )
        bai_nam_cuoi = (
            bang_nam[nam_cuoi]
            if nam_cuoi in bang_nam.columns
            else pd.Series(0, index=bang_nam.index)
        )

        arr_dau = bai_nam_dau.to_numpy(dtype=float)
        arr_truoc = bai_nam_truoc.to_numpy(dtype=float)
        arr_cuoi = bai_nam_cuoi.to_numpy(dtype=float)

        with np.errstate(divide="ignore", invalid="ignore"):
            yoy = np.where(
                arr_truoc > 0, (arr_cuoi - arr_truoc) / arr_truoc * 100.0, np.nan
            )
            cagr = np.where(
                (arr_dau > 0) & (arr_cuoi > 0) & (nam_cuoi > nam_dau),
                (np.power(arr_cuoi / arr_dau, 1.0 / so_khoang_nam) - 1.0) * 100.0,
                np.nan,
            )

        ket_qua = pd.DataFrame(
            {
                "ma_danh_muc": bang_nam.index.astype(str),
                "so_bai_gan_day": tong_gan_day.to_numpy(dtype=int),
                "so_bai_nam_dau": arr_dau.astype(int),
                "so_bai_nam_truoc": arr_truoc.astype(int),
                "so_bai_nam_cuoi": arr_cuoi.astype(int),
                "yoy_gan_nhat_pct": np.round(yoy, 2),
                "cagr_gan_day_pct": np.round(cagr, 2),
            }
        )
        anh_xa = ket_qua["ma_danh_muc"].map(self._tra_ten_nhom)
        ket_qua["ten_linh_vuc"] = anh_xa.str[0]
        ket_qua["nhom_linh_vuc"] = anh_xa.str[1]
        ket_qua["nam_dau_gan_day"] = nam_dau
        ket_qua["nam_cuoi_gan_day"] = nam_cuoi

        nguong_tong = int(self._cau_hinh.phan_tich.get("nguong_bai_toi_thieu_cagr", 500))
        nguong_dau = int(
            self._cau_hinh.phan_tich.get("nguong_bai_toi_thieu_nam_dau_cagr", 50)
        )
        ket_qua["dat_nguong_xep_hang_cagr"] = (
            (ket_qua["so_bai_gan_day"] >= nguong_tong)
            & (ket_qua["so_bai_nam_dau"] >= nguong_dau)
            & ket_qua["cagr_gan_day_pct"].notna()
        )
        if not bool(ket_qua["dat_nguong_xep_hang_cagr"].any()):
            ket_qua["dat_nguong_xep_hang_cagr"] = ket_qua["cagr_gan_day_pct"].notna()

        cot_thu_tu = [
            "ma_danh_muc",
            "ten_linh_vuc",
            "nhom_linh_vuc",
            "nam_dau_gan_day",
            "nam_cuoi_gan_day",
            "so_bai_gan_day",
            "so_bai_nam_dau",
            "so_bai_nam_truoc",
            "so_bai_nam_cuoi",
            "yoy_gan_nhat_pct",
            "cagr_gan_day_pct",
            "dat_nguong_xep_hang_cagr",
        ]
        return (
            ket_qua[cot_thu_tu]
            .sort_values(by=["so_bai_gan_day", "ma_danh_muc"], ascending=[False, True])
            .reset_index(drop=True)
        )

    def bang_chuoi_thoi_gian_truot(self) -> pd.DataFrame:
        """Cau hoi 2 (phan chuoi thoi gian): Tinh so bai, ty trong va trung binh truot 3 nam.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame theo (nam_cong_bo, nhom_linh_vuc_chinh) kem trung binh truot.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        cua_so = int(self._cau_hinh.phan_tich.get("cua_so_trung_binh_truot", 3))
        bang = (
            self._df.groupby(["nam_cong_bo", "nhom_linh_vuc_chinh"])
            .size()
            .reset_index(name="so_bai_bao")
        )
        tong_nam = bang.groupby("nam_cong_bo")["so_bai_bao"].transform("sum")
        bang["ty_trong_nam_pct"] = np.round(
            bang["so_bai_bao"].to_numpy(dtype=float)
            / tong_nam.to_numpy(dtype=float)
            * 100.0,
            2,
        )
        bang = bang.sort_values(["nhom_linh_vuc_chinh", "nam_cong_bo"]).reset_index(
            drop=True
        )
        bang["trung_binh_truot_3_nam"] = (
            bang.groupby("nhom_linh_vuc_chinh")["so_bai_bao"]
            .transform(lambda s: s.rolling(window=cua_so, min_periods=1).mean())
            .round(2)
        )
        return bang

    def bang_phat_trien_theo_giai_doan(self) -> pd.DataFrame:
        """Cau hoi 2: Tong hop quy mo bai bao, ty trong % va trung binh truot 3 nam theo giai doan.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame theo (giai_doan, nhom_linh_vuc_chinh) sap theo thu tu giai doan.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        bang_gd = (
            self._df.groupby(["giai_doan", "nhom_linh_vuc_chinh"])
            .size()
            .reset_index(name="so_bai_bao")
        )
        tong_gd = bang_gd.groupby("giai_doan")["so_bai_bao"].transform("sum")
        bang_gd["ty_trong_phan_tram"] = np.round(
            bang_gd["so_bai_bao"].to_numpy(dtype=float)
            / tong_gd.to_numpy(dtype=float)
            * 100.0,
            2,
        )

        # Gan them gia tri trung binh truot 3 nam binh quan trong tung giai doan
        bang_nam = self.bang_chuoi_thoi_gian_truot()
        anh_xa_gd = self._df[["nam_cong_bo", "giai_doan"]].drop_duplicates(
            subset=["nam_cong_bo"]
        )
        bang_nam = bang_nam.merge(anh_xa_gd, on="nam_cong_bo", how="left")
        tb_truot_gd = (
            bang_nam.groupby(["giai_doan", "nhom_linh_vuc_chinh"])[
                "trung_binh_truot_3_nam"
            ]
            .mean()
            .round(2)
            .reset_index(name="trung_binh_truot_3_nam")
        )

        bang_gd = bang_gd.merge(
            tb_truot_gd, on=["giai_doan", "nhom_linh_vuc_chinh"], how="left"
        )
        thu_tu_map = {ten: idx for idx, ten in enumerate(self._thu_tu_giai_doan)}
        bang_gd["_thu_tu"] = bang_gd["giai_doan"].map(thu_tu_map).fillna(999)
        bang_gd = (
            bang_gd.sort_values(
                by=["_thu_tu", "so_bai_bao", "nhom_linh_vuc_chinh"],
                ascending=[True, False, True],
            )
            .drop(columns=["_thu_tu"])
            .reset_index(drop=True)
        )
        return bang_gd

    def bang_lien_nganh_theo_giai_doan(self) -> pd.DataFrame:
        """Cau hoi 3 (phan 1): Tinh ty le % bai bao lien nganh (>= 2 danh muc) theo giai doan.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame thong ke tong bai, so bai lien nganh va ty le % theo giai doan.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        bang = (
            self._df.groupby("giai_doan")
            .agg(
                tong_so_bai=("id", "count"),
                so_bai_lien_nganh=("la_lien_nganh", "sum"),
                trung_binh_so_danh_muc=("so_danh_muc", "mean"),
            )
            .reset_index()
        )
        bang["so_bai_lien_nganh"] = bang["so_bai_lien_nganh"].astype(int)
        bang["ty_le_lien_nganh_pct"] = np.round(
            bang["so_bai_lien_nganh"].to_numpy(dtype=float)
            / bang["tong_so_bai"].to_numpy(dtype=float)
            * 100.0,
            2,
        )
        bang["trung_binh_so_danh_muc"] = bang["trung_binh_so_danh_muc"].round(2)

        thu_tu_map = {ten: idx for idx, ten in enumerate(self._thu_tu_giai_doan)}
        bang["_thu_tu"] = bang["giai_doan"].map(thu_tu_map).fillna(999)
        return (
            bang.sort_values("_thu_tu")
            .drop(columns=["_thu_tu"])
            .reset_index(drop=True)
        )

    def bang_top_cap_dong_xuat_hien(self) -> pd.DataFrame:
        """Cau hoi 3 (phan 2): Tim top cac cap danh muc dong xuat hien nhieu nhat.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame liet ke top cap danh muc va so lan dong xuat hien.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        df_ln = self._df.loc[self._df["la_lien_nganh"], "categories_chuan"]
        tong_lien_nganh = int(len(df_ln))
        if tong_lien_nganh == 0:
            return pd.DataFrame(
                columns=[
                    "cap_danh_muc",
                    "danh_muc_1",
                    "danh_muc_2",
                    "so_bai_dong_xuat_hien",
                    "ty_le_trong_lien_nganh_pct",
                ]
            )

        # Gom nhom chuoi categories trung nhau truoc khi sinh to hop de toi uu toc do
        tan_suat_chuoi = df_ln.value_counts()
        dem_cap: Counter[tuple[str, str]] = Counter()
        for chuoi_cat, so_luong in tan_suat_chuoi.items():
            cac_ma = sorted(set(str(chuoi_cat).split()))
            if len(cac_ma) >= 2:
                sl = int(so_luong)
                for cap in combinations(cac_ma, 2):
                    dem_cap[cap] += sl

        top_n = self._cau_hinh.top_cap_lien_nganh
        dong_ket_qua = []
        for (ma1, ma2), so_lan in sorted(
            dem_cap.items(), key=lambda x: (-x[1], x[0][0], x[0][1])
        )[:top_n]:
            dong_ket_qua.append(
                {
                    "cap_danh_muc": f"{ma1} + {ma2}",
                    "danh_muc_1": ma1,
                    "danh_muc_2": ma2,
                    "so_bai_dong_xuat_hien": int(so_lan),
                    "ty_le_trong_lien_nganh_pct": round(
                        so_lan / tong_lien_nganh * 100.0, 2
                    ),
                }
            )
        return pd.DataFrame(dong_ket_qua)

    def bang_tac_gia_va_phien_ban(self) -> pd.DataFrame:
        """Cau hoi 4: So sanh quy mo tac gia trung vi va so phien ban trung binh theo linh vuc.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame thong ke tac gia va phien ban theo nhom_linh_vuc_chinh.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        bang = (
            self._df.groupby("nhom_linh_vuc_chinh")
            .agg(
                so_bai_bao=("id", "count"),
                trung_vi_so_tac_gia=("so_tac_gia", "median"),
                trung_binh_so_tac_gia=("so_tac_gia", "mean"),
                p75_so_tac_gia=("so_tac_gia", lambda s: float(np.percentile(s, 75))),
                trung_binh_so_phien_ban=("so_phien_ban", "mean"),
                trung_vi_so_phien_ban=("so_phien_ban", "median"),
                do_lech_chuan_so_phien_ban=("so_phien_ban", "std"),
            )
            .reset_index()
        )
        for cot in (
            "trung_vi_so_tac_gia",
            "trung_binh_so_tac_gia",
            "p75_so_tac_gia",
            "trung_binh_so_phien_ban",
            "trung_vi_so_phien_ban",
            "do_lech_chuan_so_phien_ban",
        ):
            bang[cot] = bang[cot].fillna(0.0).round(2)

        return bang.sort_values(
            by=["trung_vi_so_tac_gia", "trung_binh_so_phien_ban", "nhom_linh_vuc_chinh"],
            ascending=[False, False, True],
        ).reset_index(drop=True)

    def bang_xuat_ban_chinh_thuc(self) -> pd.DataFrame:
        """Cau hoi 5: So sanh ty le % co DOI va co journal-ref giua cac nhom linh vuc.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame thong ke so luong va ty le % xuat ban chinh thuc theo nhom linh vuc.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        bang = (
            self._df.groupby("nhom_linh_vuc_chinh")
            .agg(
                so_bai_bao=("id", "count"),
                so_bai_co_doi=("co_doi", "sum"),
                so_bai_co_journal_ref=("co_journal_ref", "sum"),
                so_bai_co_xuat_ban_chinh_thuc=("co_xuat_ban_chinh_thuc", "sum"),
            )
            .reset_index()
        )
        for cot in ("so_bai_co_doi", "so_bai_co_journal_ref", "so_bai_co_xuat_ban_chinh_thuc"):
            bang[cot] = bang[cot].astype(int)

        tong = bang["so_bai_bao"].to_numpy(dtype=float)
        bang["ty_le_co_doi_pct"] = np.round(
            bang["so_bai_co_doi"].to_numpy(dtype=float) / tong * 100.0, 2
        )
        bang["ty_le_co_journal_ref_pct"] = np.round(
            bang["so_bai_co_journal_ref"].to_numpy(dtype=float) / tong * 100.0, 2
        )
        bang["ty_le_xuat_ban_chinh_thuc_pct"] = np.round(
            bang["so_bai_co_xuat_ban_chinh_thuc"].to_numpy(dtype=float) / tong * 100.0,
            2,
        )
        return bang.sort_values(
            by=["ty_le_xuat_ban_chinh_thuc_pct", "ty_le_co_doi_pct", "nhom_linh_vuc_chinh"],
            ascending=[False, False, True],
        ).reset_index(drop=True)

    def tra_loi_cau_hoi(self) -> dict[str, object]:
        """Tra ve tu dien phang chua cac so lieu chinh tra loi ca 5 cau hoi cua do an.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Tu dien ma moi khoa la mot con so hoac chuoi phuc vu tom_tat.json va bao cao.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        b_tang_truong = self.bang_tang_truong_gan_day()
        b_giai_doan = self.bang_phat_trien_theo_giai_doan()
        b_lien_nganh = self.bang_lien_nganh_theo_giai_doan()
        b_cap = self.bang_top_cap_dong_xuat_hien()
        b_tg_pb = self.bang_tac_gia_va_phien_ban()
        b_xb = self.bang_xuat_ban_chinh_thuc()

        nam_dau, nam_cuoi = self.khung_gan_day
        top_quy_mo = b_tang_truong.iloc[0]

        b_cagr = b_tang_truong.loc[b_tang_truong["dat_nguong_xep_hang_cagr"]].sort_values(
            by=["cagr_gan_day_pct", "so_bai_gan_day", "ma_danh_muc"],
            ascending=[False, False, True],
        )
        if not b_cagr.empty:
            top_cagr = b_cagr.iloc[0]
            dm_cagr_cao_nhat = str(top_cagr["ma_danh_muc"])
            cagr_cao_nhat = float(top_cagr["cagr_gan_day_pct"])
            yoy_dm_cagr_cao_nhat = (
                float(top_cagr["yoy_gan_nhat_pct"])
                if pd.notna(top_cagr["yoy_gan_nhat_pct"])
                else 0.0
            )
        else:
            dm_cagr_cao_nhat = str(top_quy_mo["ma_danh_muc"])
            cagr_cao_nhat = 0.0
            yoy_dm_cagr_cao_nhat = 0.0

        # Cau hoi 2: nhom dan dau giai doan dau va giai doan cuoi
        gd_dau = str(b_giai_doan["giai_doan"].iloc[0])
        gd_cuoi = str(b_giai_doan["giai_doan"].iloc[-1])
        top_gd_dau = b_giai_doan.loc[b_giai_doan["giai_doan"] == gd_dau].iloc[0]
        top_gd_cuoi = b_giai_doan.loc[b_giai_doan["giai_doan"] == gd_cuoi].iloc[0]

        # Cau hoi 3: lien nganh va cap dong xuat hien nhieu nhat
        ln_dau = b_lien_nganh.iloc[0]
        ln_cuoi = b_lien_nganh.iloc[-1]
        if not b_cap.empty:
            top_cap_str = str(b_cap.iloc[0]["cap_danh_muc"])
            top_cap_so_bai = int(b_cap.iloc[0]["so_bai_dong_xuat_hien"])
        else:
            top_cap_str = "Khong co"
            top_cap_so_bai = 0

        # Cau hoi 4: tac gia trung vi va phien ban trung binh
        top_tg = b_tg_pb.sort_values(
            by=["trung_vi_so_tac_gia", "trung_binh_so_tac_gia", "nhom_linh_vuc_chinh"],
            ascending=[False, False, True],
        ).iloc[0]
        min_tg = b_tg_pb.sort_values(
            by=["trung_vi_so_tac_gia", "trung_binh_so_tac_gia", "nhom_linh_vuc_chinh"],
            ascending=[True, True, True],
        ).iloc[0]
        top_pb = b_tg_pb.sort_values(
            by=["trung_binh_so_phien_ban", "nhom_linh_vuc_chinh"],
            ascending=[False, True],
        ).iloc[0]

        # Cau hoi 5: ty le xuat ban chinh thuc (DOI / journal-ref)
        top_doi = b_xb.sort_values(
            by=["ty_le_co_doi_pct", "nhom_linh_vuc_chinh"], ascending=[False, True]
        ).iloc[0]
        min_doi = b_xb.sort_values(
            by=["ty_le_co_doi_pct", "nhom_linh_vuc_chinh"], ascending=[True, True]
        ).iloc[0]
        top_jref = b_xb.sort_values(
            by=["ty_le_co_journal_ref_pct", "nhom_linh_vuc_chinh"],
            ascending=[False, True],
        ).iloc[0]

        ket_qua: dict[str, object] = {
            "giai_doan_gan_day": f"{nam_dau}-{nam_cuoi}",
            "danh_muc_quy_mo_lon_nhat_gan_day": str(top_quy_mo["ma_danh_muc"]),
            "so_bai_danh_muc_lon_nhat_gan_day": int(top_quy_mo["so_bai_gan_day"]),
            "yoy_danh_muc_lon_nhat_pct": (
                float(top_quy_mo["yoy_gan_nhat_pct"])
                if pd.notna(top_quy_mo["yoy_gan_nhat_pct"])
                else 0.0
            ),
            "danh_muc_cagr_cao_nhat_gan_day": dm_cagr_cao_nhat,
            "cagr_cao_nhat_gan_day_pct": round(cagr_cao_nhat, 2),
            "yoy_danh_muc_cagr_cao_nhat_pct": round(yoy_dm_cagr_cao_nhat, 2),
            "linh_vuc_dan_dau_giai_doan_dau": str(top_gd_dau["nhom_linh_vuc_chinh"]),
            "ty_trong_dan_dau_giai_doan_dau_pct": float(top_gd_dau["ty_trong_phan_tram"]),
            "linh_vuc_dan_dau_giai_doan_cuoi": str(top_gd_cuoi["nhom_linh_vuc_chinh"]),
            "ty_trong_dan_dau_giai_doan_cuoi_pct": float(
                top_gd_cuoi["ty_trong_phan_tram"]
            ),
            "ty_le_lien_nganh_toan_tap_pct": round(
                float(self._df["la_lien_nganh"].mean() * 100.0), 2
            ),
            "ty_le_lien_nganh_giai_doan_dau_pct": float(ln_dau["ty_le_lien_nganh_pct"]),
            "ty_le_lien_nganh_giai_doan_cuoi_pct": float(ln_cuoi["ty_le_lien_nganh_pct"]),
            "cap_danh_muc_dong_xuat_hien_nhieu_nhat": top_cap_str,
            "so_bai_cap_dong_xuat_hien_nhieu_nhat": top_cap_so_bai,
            "linh_vuc_tac_gia_trung_vi_cao_nhat": str(top_tg["nhom_linh_vuc_chinh"]),
            "tac_gia_trung_vi_cao_nhat": float(top_tg["trung_vi_so_tac_gia"]),
            "linh_vuc_tac_gia_trung_vi_thap_nhat": str(min_tg["nhom_linh_vuc_chinh"]),
            "tac_gia_trung_vi_thap_nhat": float(min_tg["trung_vi_so_tac_gia"]),
            "linh_vuc_phien_ban_trung_binh_cao_nhat": str(top_pb["nhom_linh_vuc_chinh"]),
            "phien_ban_trung_binh_cao_nhat": float(top_pb["trung_binh_so_phien_ban"]),
            "linh_vuc_co_doi_cao_nhat": str(top_doi["nhom_linh_vuc_chinh"]),
            "ty_le_co_doi_cao_nhat_pct": float(top_doi["ty_le_co_doi_pct"]),
            "linh_vuc_co_doi_thap_nhat": str(min_doi["nhom_linh_vuc_chinh"]),
            "ty_le_co_doi_thap_nhat_pct": float(min_doi["ty_le_co_doi_pct"]),
            "linh_vuc_co_journal_ref_cao_nhat": str(top_jref["nhom_linh_vuc_chinh"]),
            "ty_le_co_journal_ref_cao_nhat_pct": float(
                top_jref["ty_le_co_journal_ref_pct"]
            ),
        }
        logger.info("Da tong hop %d chi so tra loi 5 cau hoi cho %s.", len(ket_qua), repr(self))
        return ket_qua


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        LoiDuLieuRongError: khi df rong.
        LoiCauHinhError: khi `theo` rong.
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
    """
    return BoPhanTichXuHuong(df, CauHinh.mac_dinh()).tong_hop(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi nam cau hoi phan tich xu huong arXiv bang cac con so cu the.

    Tham so:
        df: bang du lieu da lam sach.

    Tra ve:
        Tu dien chua cac so lieu va nhan tra loi tung phan cau hoi phan tich.

    Ngoai le:
        LoiDuLieuRongError: khi df rong.
        ThieuCotError: khi df thieu cot bat buoc sau lam sach.
        LoiDinhDangDuLieuError: khi cot cot loi toan gia tri thieu.
    """
    return BoPhanTichXuHuong(df, CauHinh.mac_dinh()).tra_loi_cau_hoi()
