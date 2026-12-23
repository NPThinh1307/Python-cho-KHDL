"""Lop truc quan hoa bieu do PNG va ham cong khai ve_bieu_do."""

import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .phan_tich import BoPhanTichXuHuong

logger = logging.getLogger(__name__)

_BANG_MAU = [
    "#1f4e79",
    "#d95f02",
    "#1b9e77",
    "#7570b3",
    "#e7298a",
    "#66a61e",
    "#e6ab02",
    "#666666",
]


class BoVeBieuDo:
    """Ve va xuat he thong 5 bieu do PNG do phan giai cao phuc vu 5 cau hoi phan tich.

    Tham so:
        bo_phan_tich: doi tuong BoPhanTichXuHuong cung cap bang so lieu tong hop.
        cau_hinh: doi tuong CauHinh chua tham so DPI va so luong top hien thi.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le khi khoi tao.
    """

    def __init__(
        self,
        bo_phan_tich: BoPhanTichXuHuong,
        cau_hinh: CauHinh | None = None,
    ) -> None:
        """Khoi tao bo ve bieu do voi quan he chua doi tuong BoPhanTichXuHuong.

        Tham so:
            bo_phan_tich: bo phan tich xu huong cung cap du lieu cho cac bieu do.
            cau_hinh: cau hinh du an tuy chon; mac dinh doc tu cau_hinh.yaml.

        Tra ve:
            None.

        Ngoai le:
            Khong phat sinh ngoai le khi khoi tao.
        """
        self._bo_phan_tich = bo_phan_tich
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()

    @property
    def dpi(self) -> int:
        """Tra ve do phan giai DPI dung khi xuat tep PNG.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            So nguyen DPI (>= 150).

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._cau_hinh.dpi_bieu_do

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong BoVeBieuDo.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Chuoi mo ta bo phan tich gan kem va do phan giai DPI.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return f"BoVeBieuDo(bo_phan_tich={self._bo_phan_tich!r}, dpi={self.dpi})"

    def _luu_hinh(self, fig: plt.Figure, duong_dan: Path) -> Path:
        """Luu doi tuong Figure ra tep PNG voi DPI cau hinh va dong bo nho do hoa.

        Tham so:
            fig: doi tuong matplotlib Figure da hoan thien.
            duong_dan: duong dan tep PNG dau ra.

        Tra ve:
            Doi tuong Path cua tep PNG da luu.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        fig.tight_layout()
        fig.savefig(duong_dan, dpi=self.dpi, bbox_inches="tight")
        plt.close(fig)
        logger.info("Da xuat bieu do: %s (dpi=%d).", duong_dan, self.dpi)
        return duong_dan

    def ve_h1_tang_truong_gan_day(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do H1 (Cau hoi 1): Top danh muc theo quy mo bai bao va CAGR gan day.

        Tham so:
            thu_muc_ra: thu muc dich chua tep PNG.

        Tra ve:
            Duong dan tep PNG h1_tang_truong_danh_muc_gan_day.png.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        df_tt = self._bo_phan_tich.bang_tang_truong_gan_day()
        top_n = self._cau_hinh.top_linh_vuc
        nam_dau, nam_cuoi = self._bo_phan_tich.khung_gan_day

        top_vol = df_tt.head(top_n).iloc[::-1]
        df_cagr = df_tt.loc[df_tt["dat_nguong_xep_hang_cagr"]].sort_values(
            by=["cagr_gan_day_pct", "so_bai_gan_day"], ascending=[False, False]
        )
        if df_cagr.empty:
            df_cagr = df_tt.head(top_n)
        top_cagr = df_cagr.head(top_n).iloc[::-1]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

        bars1 = ax1.barh(
            top_vol["ma_danh_muc"],
            top_vol["so_bai_gan_day"],
            color="#1f4e79",
            label="So bai bao giai doan gan day",
        )
        ax1.set_xlim(0, max(float(top_vol["so_bai_gan_day"].max()) * 1.42, 1.0))
        ax1.set_xlabel("So luong bai bao (bai)")
        ax1.set_ylabel("Ma danh muc arXiv")
        ax1.set_title(f"Top {len(top_vol)} danh muc quy mo lon nhat ({nam_dau}-{nam_cuoi})")
        ax1.grid(axis="x", linestyle="--", alpha=0.4)
        ax1.legend(loc="lower right", fontsize=8)
        for thanh, (_, dong) in zip(bars1, top_vol.iterrows(), strict=False):
            yoy_txt = (
                f" (YoY {dong['yoy_gan_nhat_pct']:+.1f}%)"
                if pd.notna(dong["yoy_gan_nhat_pct"])
                else ""
            )
            ax1.text(
                thanh.get_width() + ax1.get_xlim()[1] * 0.01,
                thanh.get_y() + thanh.get_height() / 2.0,
                f"{int(dong['so_bai_gan_day']):,}{yoy_txt}",
                va="center",
                fontsize=8,
            )

        gia_tri_cagr = top_cagr["cagr_gan_day_pct"].fillna(0.0)
        mau_cagr = ["#1b9e77" if v >= 0 else "#d95f02" for v in gia_tri_cagr]
        bars2 = ax2.barh(
            top_cagr["ma_danh_muc"],
            gia_tri_cagr,
            color=mau_cagr,
            label="CAGR giai doan gan day (%/nam)",
        )
        min_c = min(0.0, float(gia_tri_cagr.min()) * 1.2)
        max_c = max(float(gia_tri_cagr.max()) * 1.25, 1.0)
        ax2.set_xlim(min_c, max_c)
        ax2.axvline(0, color="#333333", linewidth=0.8)
        ax2.set_xlabel("Toc do tang truong kep hang nam CAGR (%/nam)")
        ax2.set_ylabel("Ma danh muc arXiv")
        ax2.set_title(
            f"Top {len(top_cagr)} danh muc tang truong nhanh nhat ({nam_dau}-{nam_cuoi})"
        )
        ax2.grid(axis="x", linestyle="--", alpha=0.4)
        ax2.legend(loc="lower right", fontsize=8)
        for thanh, gia_tri in zip(bars2, gia_tri_cagr, strict=False):
            offset = (max_c - min_c) * 0.015
            vi_tri = gia_tri + offset if gia_tri >= 0 else gia_tri - offset
            can_le = "left" if gia_tri >= 0 else "right"
            ax2.text(
                vi_tri,
                thanh.get_y() + thanh.get_height() / 2.0,
                f"{gia_tri:+.1f}%",
                va="center",
                ha=can_le,
                fontsize=8,
            )

        fig.suptitle(
            f"Xu huong tang truong cac danh muc khoa hoc tren arXiv ({nam_dau}-{nam_cuoi})",
            fontsize=12,
            fontweight="bold",
        )
        return self._luu_hinh(fig, thu_muc_ra / "h1_tang_truong_danh_muc_gan_day.png")

    def ve_h2_phat_trien_theo_giai_doan(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do H2 (Cau hoi 2): Trung binh truot 3 nam va ty trong % theo giai doan.

        Tham so:
            thu_muc_ra: thu muc dich chua tep PNG.

        Tra ve:
            Duong dan tep PNG h2_phat_trien_linh_vuc_theo_giai_doan.png.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        df_nam = self._bo_phan_tich.bang_chuoi_thoi_gian_truot()
        df_gd = self._bo_phan_tich.bang_phat_trien_theo_giai_doan()

        nhom_thu_tu = (
            df_gd.groupby("nhom_linh_vuc_chinh")["so_bai_bao"]
            .sum()
            .sort_values(ascending=False)
            .index.tolist()
        )
        ban_do_mau = {
            nhom: _BANG_MAU[idx % len(_BANG_MAU)]
            for idx, nhom in enumerate(nhom_thu_tu)
        }

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

        for nhom in nhom_thu_tu:
            con = df_nam.loc[df_nam["nhom_linh_vuc_chinh"] == nhom]
            ax1.plot(
                con["nam_cong_bo"],
                con["trung_binh_truot_3_nam"],
                marker="o",
                markersize=3,
                linewidth=2.0,
                color=ban_do_mau[nhom],
                label=nhom,
            )
        ax1.set_ylim(bottom=0)
        ax1.set_xlabel("Nam cong bo (nam)")
        ax1.set_ylabel("Trung binh truot 3 nam (bai/nam)")
        ax1.set_title("Quy mo cong bo theo thoi gian (trung binh truot 3 nam)")
        ax1.grid(True, linestyle="--", alpha=0.4)
        ax1.legend(loc="upper left", fontsize=8, frameon=True)

        bang_ty_trong = (
            df_gd.pivot(
                index="giai_doan",
                columns="nhom_linh_vuc_chinh",
                values="ty_trong_phan_tram",
            )
            .fillna(0.0)
        )
        thu_tu_gd = [
            str(moc["ten"])
            for moc in self._cau_hinh.cac_moc_giai_doan
            if str(moc["ten"]) in bang_ty_trong.index
        ]
        if thu_tu_gd:
            bang_ty_trong = bang_ty_trong.reindex(thu_tu_gd)

        x_pos = np.arange(len(bang_ty_trong.index))
        day = np.zeros(len(bang_ty_trong.index), dtype=float)
        for nhom in nhom_thu_tu:
            if nhom not in bang_ty_trong.columns:
                continue
            gia_tri = bang_ty_trong[nhom].to_numpy(dtype=float)
            ax2.bar(
                x_pos,
                gia_tri,
                bottom=day,
                color=ban_do_mau[nhom],
                label=nhom,
                width=0.6,
            )
            for idx_x, val in enumerate(gia_tri):
                if val >= 7.0:
                    ax2.text(
                        x_pos[idx_x],
                        day[idx_x] + val / 2.0,
                        f"{val:.1f}%",
                        ha="center",
                        va="center",
                        color="white",
                        fontsize=8,
                        fontweight="bold",
                    )
            day = day + gia_tri

        ax2.set_xticks(x_pos)
        ax2.set_xticklabels(bang_ty_trong.index.tolist())
        ax2.set_ylim(0, 100)
        ax2.set_xlabel("Giai doan thoi gian")
        ax2.set_ylabel("Ty trong bai bao (%)")
        ax2.set_title("Dich chuyen ty trong cac nhom linh vuc qua cac giai doan")
        ax2.grid(axis="y", linestyle="--", alpha=0.4)
        ax2.legend(
            loc="upper center",
            bbox_to_anchor=(0.5, -0.14),
            ncol=3,
            fontsize=8,
            frameon=True,
        )

        fig.suptitle(
            "Su phat trien cua cac nhom linh vuc khoa hoc qua cac giai doan tren arXiv",
            fontsize=12,
            fontweight="bold",
        )
        return self._luu_hinh(fig, thu_muc_ra / "h2_phat_trien_linh_vuc_theo_giai_doan.png")

    def ve_h3_lien_nganh_va_cap_ket_hop(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do H3 (Cau hoi 3): Ty le lien nganh theo giai doan va top cap dong xuat hien.

        Tham so:
            thu_muc_ra: thu muc dich chua tep PNG.

        Tra ve:
            Duong dan tep PNG h3_lien_nganh_va_cap_dong_xuat_hien.png.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        df_ln = self._bo_phan_tich.bang_lien_nganh_theo_giai_doan()
        df_cap = self._bo_phan_tich.bang_top_cap_dong_xuat_hien()

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

        x_pos = np.arange(len(df_ln))
        bars = ax1.bar(
            x_pos,
            df_ln["ty_le_lien_nganh_pct"],
            color="#2b6cb0",
            width=0.55,
            label="Ty le bai bao lien nganh (>= 2 danh muc)",
        )
        ax1.plot(
            x_pos,
            df_ln["ty_le_lien_nganh_pct"],
            color="#d95f02",
            marker="o",
            linewidth=2.0,
            label="Xu huong bien dong",
        )
        ax1.set_xticks(x_pos)
        ax1.set_xticklabels(df_ln["giai_doan"].tolist())
        ax1.set_ylim(0, min(100.0, max(float(df_ln["ty_le_lien_nganh_pct"].max()) * 1.25, 10.0)))
        ax1.set_xlabel("Giai doan thoi gian")
        ax1.set_ylabel("Ty le bai bao lien nganh (%)")
        ax1.set_title("Ty le bai bao mang tinh lien nganh qua cac giai doan")
        ax1.grid(axis="y", linestyle="--", alpha=0.4)
        ax1.legend(loc="upper left", fontsize=8)
        for thanh, val in zip(bars, df_ln["ty_le_lien_nganh_pct"], strict=False):
            ax1.text(
                thanh.get_x() + thanh.get_width() / 2.0,
                val + ax1.get_ylim()[1] * 0.02,
                f"{val:.1f}%",
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
            )

        if not df_cap.empty:
            cap_plot = df_cap.iloc[::-1]
            bars2 = ax2.barh(
                cap_plot["cap_danh_muc"],
                cap_plot["so_bai_dong_xuat_hien"],
                color="#1b9e77",
                label="So bai bao dong xuat hien",
            )
            ax2.set_xlim(
                0, max(float(cap_plot["so_bai_dong_xuat_hien"].max()) * 1.22, 1.0)
            )
            ax2.set_xlabel("So luong bai bao dong xuat hien (bai)")
            ax2.set_ylabel("Cap ma danh muc ket hop")
            ax2.set_title(f"Top {len(cap_plot)} cap danh muc ket hop nhieu nhat")
            ax2.grid(axis="x", linestyle="--", alpha=0.4)
            ax2.legend(loc="lower right", fontsize=8)
            for thanh, val in zip(bars2, cap_plot["so_bai_dong_xuat_hien"], strict=False):
                ax2.text(
                    val + ax2.get_xlim()[1] * 0.01,
                    thanh.get_y() + thanh.get_height() / 2.0,
                    f"{int(val):,}",
                    va="center",
                    fontsize=8,
                )
        else:
            ax2.text(
                0.5,
                0.5,
                "Khong co bai bao lien nganh trong tap du lieu",
                ha="center",
                va="center",
            )
            ax2.set_xlabel("So luong bai bao dong xuat hien (bai)")
            ax2.set_ylabel("Cap ma danh muc ket hop")
            ax2.set_title("Top cap danh muc ket hop nhieu nhat")

        fig.suptitle(
            "Muc do nghien cuu lien nganh va cac cap danh muc dong xuat hien tren arXiv",
            fontsize=12,
            fontweight="bold",
        )
        return self._luu_hinh(fig, thu_muc_ra / "h3_lien_nganh_va_cap_dong_xuat_hien.png")

    def ve_h4_tac_gia_va_phien_ban(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do H4 (Cau hoi 4): Quy mo tac gia trung vi va so phien ban trung binh.

        Tham so:
            thu_muc_ra: thu muc dich chua tep PNG.

        Tra ve:
            Duong dan tep PNG h4_tac_gia_va_phien_ban_theo_linh_vuc.png.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        df_tp = self._bo_phan_tich.bang_tac_gia_va_phien_ban()
        df_tg = df_tp.sort_values(
            by=["trung_vi_so_tac_gia", "trung_binh_so_tac_gia"], ascending=[True, True]
        )
        df_pb = df_tp.sort_values(by=["trung_binh_so_phien_ban"], ascending=[True])

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

        bars1 = ax1.barh(
            df_tg["nhom_linh_vuc_chinh"],
            df_tg["trung_vi_so_tac_gia"],
            color="#7570b3",
            label="Trung vi so tac gia (nguoi/bai)",
        )
        ax1.set_xlim(0, max(float(df_tg["trung_vi_so_tac_gia"].max()) * 1.25, 1.0))
        ax1.set_xlabel("So tac gia trung vi (nguoi/bai)")
        ax1.set_ylabel("Nhom linh vuc")
        ax1.set_title("Quy mo nhom tac gia trung vi theo nhom linh vuc")
        ax1.grid(axis="x", linestyle="--", alpha=0.4)
        ax1.legend(loc="lower right", fontsize=8)
        for thanh, (_, dong) in zip(bars1, df_tg.iterrows(), strict=False):
            ax1.text(
                thanh.get_width() + ax1.get_xlim()[1] * 0.015,
                thanh.get_y() + thanh.get_height() / 2.0,
                f"{dong['trung_vi_so_tac_gia']:.1f} (TB: {dong['trung_binh_so_tac_gia']:.2f})",
                va="center",
                fontsize=8,
            )

        bars2 = ax2.barh(
            df_pb["nhom_linh_vuc_chinh"],
            df_pb["trung_binh_so_phien_ban"],
            color="#e6ab02",
            label="Trung binh so phien ban (phien ban/bai)",
        )
        ax2.set_xlim(0, max(float(df_pb["trung_binh_so_phien_ban"].max()) * 1.25, 1.0))
        ax2.set_xlabel("So phien ban cap nhat trung binh (phien ban/bai)")
        ax2.set_ylabel("Nhom linh vuc")
        ax2.set_title("Tan suat cap nhat phien ban trung binh theo nhom linh vuc")
        ax2.grid(axis="x", linestyle="--", alpha=0.4)
        ax2.legend(loc="lower right", fontsize=8)
        for thanh, val in zip(bars2, df_pb["trung_binh_so_phien_ban"], strict=False):
            ax2.text(
                val + ax2.get_xlim()[1] * 0.015,
                thanh.get_y() + thanh.get_height() / 2.0,
                f"{val:.2f}",
                va="center",
                fontsize=8,
            )

        fig.suptitle(
            "So sanh quy mo tac gia trung vi va so phien ban trung binh giua cac linh vuc",
            fontsize=12,
            fontweight="bold",
        )
        return self._luu_hinh(fig, thu_muc_ra / "h4_tac_gia_va_phien_ban_theo_linh_vuc.png")

    def ve_h5_ty_le_xuat_ban_chinh_thuc(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do H5 (Cau hoi 5): So sanh ty le % co DOI va journal-ref theo nhom linh vuc.

        Tham so:
            thu_muc_ra: thu muc dich chua tep PNG.

        Tra ve:
            Duong dan tep PNG h5_ty_le_xuat_ban_chinh_thuc.png.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        df_xb = self._bo_phan_tich.bang_xuat_ban_chinh_thuc().iloc[::-1]

        fig, ax = plt.subplots(figsize=(11, 6))
        y_pos = np.arange(len(df_xb))
        chieu_cao = 0.36

        bars_doi = ax.barh(
            y_pos + chieu_cao / 2.0,
            df_xb["ty_le_co_doi_pct"],
            height=chieu_cao,
            color="#1f4e79",
            label="Ty le bai co DOI (%)",
        )
        bars_jref = ax.barh(
            y_pos - chieu_cao / 2.0,
            df_xb["ty_le_co_journal_ref_pct"],
            height=chieu_cao,
            color="#d95f02",
            label="Ty le bai co journal-ref (%)",
        )

        ax.set_yticks(y_pos)
        ax.set_yticklabels(df_xb["nhom_linh_vuc_chinh"].tolist())
        ax.set_xlim(0, 100)
        ax.set_xlabel("Ty le bai bao co thong tin xuat ban chinh thuc (%)")
        ax.set_ylabel("Nhom linh vuc")
        ax.set_title(
            "So sanh ty le bai bao co DOI va journal-ref giua cac nhom linh vuc tren arXiv"
        )
        ax.grid(axis="x", linestyle="--", alpha=0.4)
        ax.legend(loc="lower right", fontsize=9)

        for thanh, val in zip(bars_doi, df_xb["ty_le_co_doi_pct"], strict=False):
            ax.text(
                val + 1.0,
                thanh.get_y() + thanh.get_height() / 2.0,
                f"{val:.1f}%",
                va="center",
                fontsize=8,
            )
        for thanh, val in zip(bars_jref, df_xb["ty_le_co_journal_ref_pct"], strict=False):
            ax.text(
                val + 1.0,
                thanh.get_y() + thanh.get_height() / 2.0,
                f"{val:.1f}%",
                va="center",
                fontsize=8,
            )

        return self._luu_hinh(fig, thu_muc_ra / "h5_ty_le_xuat_ban_chinh_thuc.png")

    def ve_tat_ca(self, thu_muc_ra: str | Path) -> list[Path]:
        """Tao thu muc dich va xuat toan bo 5 bieu do phan tich ra tep PNG.

        Tham so:
            thu_muc_ra: duong dan thu muc dich luu cac tep PNG.

        Tra ve:
            Danh sach 5 doi tuong Path toi cac tep hinh da xuat.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        return [
            self.ve_h1_tang_truong_gan_day(thu_muc),
            self.ve_h2_phat_trien_theo_giai_doan(thu_muc),
            self.ve_h3_lien_nganh_va_cap_ket_hop(thu_muc),
            self.ve_h4_tac_gia_va_phien_ban(thu_muc),
            self.ve_h5_ty_le_xuat_ban_chinh_thuc(thu_muc),
        ]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve va luu toan bo bieu do phan tich vao thu muc dau ra.

    Tham so:
        df: bang du lieu da lam sach.
        thu_muc_ra: duong dan thu muc luu cac tep bieu do PNG.

    Tra ve:
        Danh sach duong dan toi cac tep bieu do PNG da duoc tao.

    Ngoai le:
        LoiDuLieuRongError: khi df rong.
        ThieuCotError: khi df thieu cot bat buoc sau lam sach.
        LoiDinhDangDuLieuError: khi cot cot loi toan gia tri thieu.
    """
    cau_hinh = CauHinh.mac_dinh()
    bo_phan_tich = BoPhanTichXuHuong(df, cau_hinh)
    return BoVeBieuDo(bo_phan_tich, cau_hinh).ve_tat_ca(thu_muc_ra)
