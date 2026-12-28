"""Diem vao duy nhat cua chuong trinh phan tich xu huong arXiv."""

import argparse
import json
import logging
import platform
import sys
import time
from pathlib import Path
from typing import Any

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


def _cau_hinh_nhat_ky(tep_nhat_ky: Path, ghi_de: bool) -> logging.Logger:
    """Thiet lap he thong ghi nhat ky logging ra tep ket_qua/nhat_ky.log.

    Tham so:
        tep_nhat_ky: duong dan toi tep nhat ky.
        ghi_de: True neu tao moi tep nhat ky (giai doan tat-ca), False neu ghi noi.

    Tra ve:
        Doi tuong Logger cho chuong trinh chinh.

    Ngoai le:
        Khong phat sinh ngoai le.
    """
    tep_nhat_ky.parent.mkdir(parents=True, exist_ok=True)
    che_do = "w" if ghi_de else "a"

    goc_logger = logging.getLogger()
    goc_logger.setLevel(logging.INFO)
    for handler in list(goc_logger.handlers):
        goc_logger.removeHandler(handler)
        handler.close()

    bo_ghi = logging.FileHandler(tep_nhat_ky, mode=che_do, encoding="utf-8")
    bo_ghi.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    )
    goc_logger.addHandler(bo_ghi)
    return logging.getLogger("xu_huong_arxiv.chay")


class QuyTrinhPhanTich:
    """Dieu phoi toan bo bon giai doan xu ly du lieu, ghi log va xuat tom_tat.json.

    Tham so:
        cau_hinh: doi tuong CauHinh da duoc nap va kiem tra hop le.
        logger: doi tuong logging.Logger de ghi nhat ky chi tiet.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le khi khoi tao.
    """

    def __init__(self, cau_hinh: Any, logger: logging.Logger) -> None:
        """Khoi tao quy trinh phan tich.

        Tham so:
            cau_hinh: doi tuong CauHinh.
            logger: doi tuong logging.Logger.

        Tra ve:
            None.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        self._cau_hinh = cau_hinh
        self._logger = logger
        self._df_hop_nhat: pd.DataFrame | None = None
        self._df_sach: pd.DataFrame | None = None
        self._thong_ke_sach: dict[str, int] | None = None
        self._so_dong_tho: int | None = None
        self._so_dong_sach: int | None = None
        self._ket_qua_cau_hoi: dict[str, object] | None = None
        self._danh_sach_bang: list[Path] = []
        self._danh_sach_hinh: list[Path] = []

    def _doc_tom_tat_hien_co(self) -> dict[str, Any]:
        """Doc tep tom_tat.json hien co neu chay rieng le tung giai doan.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Tu dien tom tat hien co hoac tu dien rong neu chua ton tai.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        tep = self._cau_hinh.duong_dan["tep_tom_tat"]
        if tep.exists() and tep.is_file():
            try:
                with tep.open("r", encoding="utf-8") as f:
                    du_lieu = json.load(f)
                if isinstance(du_lieu, dict):
                    return du_lieu
            except (OSError, ValueError):
                return {}
        return {}

    def chay_nap(self) -> pd.DataFrame:
        """Thuc thi giai doan nap va hop nhat day.csv voi category.json ra interim.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame hop nhat da duoc luu vao data/interim/.

        Ngoai le:
            LoiDuAnArxiv: khi thieu tep nguon, sai dinh dang hoac thieu cot.
        """
        from xu_huong_arxiv.nap import BoHopNhatNguon, BoNapCsv, BoNapJson

        self._logger.info("=== BAT DAU GIAI DOAN: nap ===")
        duong_dan_cau_hinh = self._cau_hinh.duong_dan
        luoc_do_cau_hinh = self._cau_hinh.luoc_do

        bo_day = BoNapCsv(
            duong_dan_cau_hinh["day_csv"], luoc_do_cau_hinh["cot_bat_buoc_day"]
        )
        bo_cat = BoNapJson(
            duong_dan_cau_hinh["category_json"], luoc_do_cau_hinh["cot_bat_buoc_cat"]
        )
        bo_hop = BoHopNhatNguon(bo_day, bo_cat, self._cau_hinh)

        df_hop = bo_hop.hop_nhat()
        tep_interim = duong_dan_cau_hinh["du_lieu_trung_gian"]
        tep_interim.parent.mkdir(parents=True, exist_ok=True)
        df_hop.to_csv(tep_interim, index=False, encoding="utf-8")

        self._df_hop_nhat = df_hop
        self._so_dong_tho = int(len(df_hop))
        self._logger.info(
            "Da luu du lieu trung gian '%s' (%d dong). Thong ke doi chieu: %s",
            tep_interim,
            len(df_hop),
            bo_hop.thong_ke_doi_chieu,
        )
        print("[xong] nap")
        return df_hop

    def chay_lam_sach(self) -> pd.DataFrame:
        """Thuc thi giai doan lam sach du lieu tu interim va xuat ra processed.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame sach da duoc luu vao data/processed/.

        Ngoai le:
            LoiDuAnArxiv: khi thieu tep interim hoac du lieu khong hop le.
        """
        from xu_huong_arxiv.lam_sach import BoLamSachArxiv
        from xu_huong_arxiv.nap import BoNapCsv

        self._logger.info("=== BAT DAU GIAI DOAN: lam-sach ===")
        duong_dan_cau_hinh = self._cau_hinh.duong_dan
        luoc_do_cau_hinh = self._cau_hinh.luoc_do

        if self._df_hop_nhat is None:
            bo_nap_interim = BoNapCsv(
                duong_dan_cau_hinh["du_lieu_trung_gian"],
                luoc_do_cau_hinh["cot_bat_buoc_hop_nhat"],
            )
            self._df_hop_nhat = bo_nap_interim.nap()

        bo_lam_sach = BoLamSachArxiv(self._cau_hinh)
        self._logger.info("Khoi tao %s", repr(bo_lam_sach))
        df_sach = bo_lam_sach.lam_sach(self._df_hop_nhat)
        thong_ke = bo_lam_sach.thong_ke_lam_sach(self._df_hop_nhat, df_sach)

        tep_sach = duong_dan_cau_hinh["du_lieu_sach"]
        tep_sach.parent.mkdir(parents=True, exist_ok=True)
        df_sach.to_csv(tep_sach, index=False, encoding="utf-8")

        self._df_sach = df_sach
        self._so_dong_tho = int(len(self._df_hop_nhat))
        self._so_dong_sach = int(len(df_sach))
        self._thong_ke_sach = thong_ke

        # Luu tam thong ke lam sach vao interim de cac giai doan sau doc lai khi chay le
        tep_meta = (
            duong_dan_cau_hinh["du_lieu_trung_gian"].parent / "thong_ke_lam_sach.json"
        )
        tep_meta.parent.mkdir(parents=True, exist_ok=True)
        with tep_meta.open("w", encoding="utf-8") as f:
            json.dump(
                {
                    "so_dong_tho": self._so_dong_tho,
                    "so_dong_sach": self._so_dong_sach,
                    "thong_ke_lam_sach": self._thong_ke_sach,
                },
                f,
                ensure_ascii=False,
                indent=2,
            )

        self._logger.info(
            "Da luu du lieu sach '%s': vao=%d, ra=%d, bi_loai=%d.",
            tep_sach,
            self._so_dong_tho,
            self._so_dong_sach,
            self._so_dong_tho - self._so_dong_sach,
        )
        print("[xong] lam-sach")
        return df_sach

    def _tai_du_lieu_sach(self) -> pd.DataFrame:
        """Nap lai du lieu sach tu data/processed/ neu chua co trong bo nho.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame du lieu sach.

        Ngoai le:
            LoiDuAnArxiv: khi tep du lieu sach chua ton tai hoac thieu cot.
        """
        from xu_huong_arxiv.nap import BoNapCsv

        if self._df_sach is not None:
            return self._df_sach

        duong_dan_cau_hinh = self._cau_hinh.duong_dan
        luoc_do_cau_hinh = self._cau_hinh.luoc_do
        bo_nap = BoNapCsv(
            duong_dan_cau_hinh["du_lieu_sach"], luoc_do_cau_hinh["cot_bat_buoc_sach"]
        )
        df_sach = bo_nap.nap()
        for cot_bool in (
            "la_lien_nganh",
            "co_doi",
            "co_journal_ref",
            "co_xuat_ban_chinh_thuc",
        ):
            if cot_bool in df_sach.columns:
                df_sach[cot_bool] = df_sach[cot_bool].astype(bool)
        self._df_sach = df_sach
        self._so_dong_sach = int(len(df_sach))
        return df_sach

    def chay_phan_tich(self) -> dict[str, object]:
        """Thuc thi giai doan phan tich, xuat cac bang CSV vao ket_qua/bang/.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Tu dien ket qua tra loi 5 cau hoi cua do an.

        Ngoai le:
            LoiDuAnArxiv: khi du lieu sach thieu hoac khong hop le.
        """
        from xu_huong_arxiv.phan_tich import BoPhanTichXuHuong

        self._logger.info("=== BAT DAU GIAI DOAN: phan-tich ===")
        df_sach = self._tai_du_lieu_sach()
        bo_pt = BoPhanTichXuHuong(df_sach, self._cau_hinh)
        self._logger.info("Khoi tao %s", repr(bo_pt))

        thu_muc_bang = self._cau_hinh.duong_dan["thu_muc_bang"]
        thu_muc_bang.mkdir(parents=True, exist_ok=True)

        cac_bang: list[tuple[str, pd.DataFrame]] = [
            ("b1_tang_truong_danh_muc_gan_day.csv", bo_pt.bang_tang_truong_gan_day()),
            (
                "b2_phat_trien_theo_giai_doan.csv",
                bo_pt.bang_phat_trien_theo_giai_doan(),
            ),
            ("b3_chuoi_thoi_gian_truot_3_nam.csv", bo_pt.bang_chuoi_thoi_gian_truot()),
            (
                "b4_lien_nganh_theo_giai_doan.csv",
                bo_pt.bang_lien_nganh_theo_giai_doan(),
            ),
            ("b5_top_cap_dong_xuat_hien.csv", bo_pt.bang_top_cap_dong_xuat_hien()),
            ("b6_tac_gia_va_phien_ban.csv", bo_pt.bang_tac_gia_va_phien_ban()),
            ("b7_xuat_ban_chinh_thuc.csv", bo_pt.bang_xuat_ban_chinh_thuc()),
            (
                "b8_tong_hop_theo_nhom_linh_vuc.csv",
                bo_pt.tong_hop(["nhom_linh_vuc_chinh"]),
            ),
        ]

        self._danh_sach_bang = []
        for ten_tep, bang in cac_bang:
            duong_dan_bang = thu_muc_bang / ten_tep
            bang.to_csv(duong_dan_bang, index=False, encoding="utf-8")
            self._danh_sach_bang.append(duong_dan_bang)
            self._logger.info("Da xuat bang '%s' (%d dong).", duong_dan_bang, len(bang))

        self._ket_qua_cau_hoi = bo_pt.tra_loi_cau_hoi()
        print("[xong] phan-tich")
        return self._ket_qua_cau_hoi

    def chay_bieu_do(self) -> list[Path]:
        """Thuc thi giai doan truc quan hoa va luu 5 bieu do PNG vao ket_qua/hinh/.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Danh sach duong dan cac tep hinh PNG da duoc xuat.

        Ngoai le:
            LoiDuAnArxiv: khi du lieu sach thieu hoac khong hop le.
        """
        from xu_huong_arxiv.bieu_do import BoVeBieuDo
        from xu_huong_arxiv.phan_tich import BoPhanTichXuHuong

        self._logger.info("=== BAT DAU GIAI DOAN: bieu-do ===")
        df_sach = self._tai_du_lieu_sach()
        bo_pt = BoPhanTichXuHuong(df_sach, self._cau_hinh)
        bo_ve = BoVeBieuDo(bo_pt, self._cau_hinh)
        self._logger.info("Khoi tao %s", repr(bo_ve))

        thu_muc_hinh = self._cau_hinh.duong_dan["thu_muc_hinh"]
        self._danh_sach_hinh = bo_ve.ve_tat_ca(thu_muc_hinh)
        print("[xong] bieu-do")
        return self._danh_sach_hinh

    def ghi_tom_tat(self, thoi_gian_chay_giay: float) -> Path:
        """Ghi tep ket_qua/tom_tat.json theo dung cau truc bat buoc muc 5.4.

        Tham so:
            thoi_gian_chay_giay: tong thoi gian chay cua phien hien tai (giay).

        Tra ve:
            Duong dan tep ket_qua/tom_tat.json.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        duong_dan_cau_hinh = self._cau_hinh.duong_dan
        cu = self._doc_tom_tat_hien_co()

        tep_meta = (
            duong_dan_cau_hinh["du_lieu_trung_gian"].parent / "thong_ke_lam_sach.json"
        )
        if self._thong_ke_sach is None and tep_meta.exists():
            try:
                with tep_meta.open("r", encoding="utf-8") as f:
                    meta = json.load(f)
                self._so_dong_tho = int(meta.get("so_dong_tho", 0))
                self._so_dong_sach = int(meta.get("so_dong_sach", 0))
                self._thong_ke_sach = dict(meta.get("thong_ke_lam_sach", {}))
            except (OSError, ValueError):
                pass

        thu_muc_hinh = duong_dan_cau_hinh["thu_muc_hinh"]
        thu_muc_bang = duong_dan_cau_hinh["thu_muc_bang"]
        ds_hinh = (
            [_chuan_duong_dan_tuong_doi(p) for p in self._danh_sach_hinh]
            if self._danh_sach_hinh
            else (
                sorted(
                    _chuan_duong_dan_tuong_doi(p) for p in thu_muc_hinh.glob("*.png")
                )
                if thu_muc_hinh.exists()
                else cu.get("hinh", [])
            )
        )
        ds_bang = (
            [_chuan_duong_dan_tuong_doi(p) for p in self._danh_sach_bang]
            if self._danh_sach_bang
            else (
                sorted(
                    _chuan_duong_dan_tuong_doi(p) for p in thu_muc_bang.glob("*.csv")
                )
                if thu_muc_bang.exists()
                else cu.get("bang", [])
            )
        )

        noi_dung = {
            "nhom": self._cau_hinh.nhom,
            "thanh_vien": self._cau_hinh.thanh_vien,
            "cau_hoi": self._cau_hinh.cau_hoi,
            "nguon_du_lieu": [
                {
                    "ten": "sieu du lieu thoi gian va tac gia arXiv",
                    "loai": "csv",
                    "duong_dan": _chuan_duong_dan_tuong_doi(
                        duong_dan_cau_hinh["day_csv"]
                    ),
                },
                {
                    "ten": "danh muc linh vuc arXiv",
                    "loai": "json",
                    "duong_dan": _chuan_duong_dan_tuong_doi(
                        duong_dan_cau_hinh["category_json"]
                    ),
                },
                {
                    "ten": "bang tra cuu danh muc arXiv",
                    "loai": "csv",
                    "duong_dan": _chuan_duong_dan_tuong_doi(
                        duong_dan_cau_hinh["danh_muc_ngoai"]
                    ),
                },
            ],
            "so_dong_tho": (
                self._so_dong_tho
                if self._so_dong_tho is not None
                else int(cu.get("so_dong_tho", 0))
            ),
            "so_dong_sach": (
                self._so_dong_sach
                if self._so_dong_sach is not None
                else int(cu.get("so_dong_sach", 0))
            ),
            "thong_ke_lam_sach": (
                self._thong_ke_sach
                if self._thong_ke_sach is not None
                else cu.get(
                    "thong_ke_lam_sach",
                    {
                        "gia_tri_thieu": 0,
                        "ban_ghi_trung": 0,
                        "kieu_sai": 0,
                        "danh_muc_chuan_hoa": 0,
                    },
                )
            ),
            "ket_qua": (
                self._ket_qua_cau_hoi
                if self._ket_qua_cau_hoi is not None
                else cu.get("ket_qua", {})
            ),
            "hinh": ds_hinh,
            "bang": ds_bang,
            "phien_ban_python": platform.python_version(),
            "thoi_gian_chay_giay": round(thoi_gian_chay_giay, 1),
        }

        tep_tom_tat = duong_dan_cau_hinh["tep_tom_tat"]
        tep_tom_tat.parent.mkdir(parents=True, exist_ok=True)
        with tep_tom_tat.open("w", encoding="utf-8") as f:
            json.dump(noi_dung, f, ensure_ascii=False, indent=2)

        self._logger.info(
            "Da ghi tep tong hop '%s' (tong thoi gian %.1f giay).",
            tep_tom_tat,
            thoi_gian_chay_giay,
        )
        return tep_tom_tat


def tao_bo_phan_tich_tham_so() -> argparse.ArgumentParser:
    """Khoi tao bo phan tich tham so dong lenh argparse theo dung dac ta muc 5.3.

    Tham so:
        Khong nhan tham so.

    Tra ve:
        Doi tuong argparse.ArgumentParser voi hai co --giai-doan va --cau-hinh.

    Ngoai le:
        Khong phat sinh ngoai le.
    """
    parser = argparse.ArgumentParser(
        description="Chuong trinh phan tich xu huong linh vuc khoa hoc tren du lieu arXiv."
    )
    parser.add_argument(
        "--giai-doan",
        required=True,
        choices=CAC_GIAI_DOAN,
        help="Giai doan can chay: nap, lam-sach, phan-tich, bieu-do, hoac tat-ca.",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return parser


def chuan_bi_du_lieu(cau_hinh: Any) -> None:
    import gdown
    from zipfile import ZipFile, is_zipfile

    data = Path("data")
    raw = data / "raw"
    tep_zip = data / "data.zip"

    if raw.is_dir():
        print("[data] Da co raw. Bo qua tai.")
        return

    data.mkdir(parents=True, exist_ok=True)

    if not is_zipfile(tep_zip):
        print("[data] Dang tai ZIP tu Drive...")

        ket_qua = gdown.download(
            url=cau_hinh.duong_dan_drive,
            output=str(tep_zip),
            quiet=False,
        )

        if ket_qua is None or not is_zipfile(tep_zip):
            raise ValueError("Tai ZIP that bai.")

    print("[data] Dang giai nen...")

    with ZipFile(tep_zip, "r") as tep:
        tep.extractall(data)

    tep_zip.unlink()
    print("[data] Giai nen thanh cong.")


def main(argv: list[str] | None = None) -> int:
    """Ham dieu phoi chinh cho diem vao chay.py, bat moi ngoai le sach se.

    Tham so:
        argv: danh sach tham so dong lenh tuy chon (dung cho kiem thu).

    Tra ve:
        Ma thoat chuong trinh: 0 neu thanh cong, khac 0 neu co loi.

    Ngoai le:
        Khong de tran ngoai le ra man hinh.
    """
    _chuan_bi_duong_dan_goi()
    from xu_huong_arxiv.cau_hinh import CauHinh
    from xu_huong_arxiv.lop_co_so import LoiDuAnArxiv

    parser = tao_bo_phan_tich_tham_so()
    try:
        tham_so = parser.parse_args(argv)
    except SystemExit as thoat:
        ma = thoat.code if isinstance(thoat.code, int) else 1
        return ma

    bat_dau = time.perf_counter()
    try:
        cau_hinh = CauHinh.tu_tep(tham_so.cau_hinh)
        if tham_so.giai_doan in ("nap", "tat-ca"):
            chuan_bi_du_lieu(cau_hinh)
        logger = _cau_hinh_nhat_ky(
            cau_hinh.duong_dan["tep_nhat_ky"],
            ghi_de=(tham_so.giai_doan == "tat-ca"),
        )
        logger = _cau_hinh_nhat_ky(
            cau_hinh.duong_dan["tep_nhat_ky"],
            ghi_de=(tham_so.giai_doan == "tat-ca"),
        )
        logger.info(
            "Khoi dong chuong trinh: giai_doan=%s, cau_hinh=%s, %r",
            tham_so.giai_doan,
            tham_so.cau_hinh,
            cau_hinh,
        )

        quy_trinh = QuyTrinhPhanTich(cau_hinh, logger)
        giai_doan = tham_so.giai_doan

        if giai_doan in ("nap", "tat-ca"):
            quy_trinh.chay_nap()
        if giai_doan in ("lam-sach", "tat-ca"):
            quy_trinh.chay_lam_sach()
        if giai_doan in ("phan-tich", "tat-ca"):
            quy_trinh.chay_phan_tich()
        if giai_doan in ("bieu-do", "tat-ca"):
            quy_trinh.chay_bieu_do()

        thoi_gian = time.perf_counter() - bat_dau
        if giai_doan in ("phan-tich", "bieu-do", "tat-ca"):
            quy_trinh.ghi_tom_tat(thoi_gian)
        return 0
    except LoiDuAnArxiv as loi:
        sys.stderr.write(f"[LOI] {loi}\n")
        return 1
    except Exception as loi:
        sys.stderr.write(f"[LOI HE THONG] {type(loi).__name__}: {loi}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
