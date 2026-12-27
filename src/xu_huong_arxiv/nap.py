import json
import logging
from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BoNapDuLieu,
    LoiDinhDangDuLieuError,
    LoiDuLieuRongError,
)

logger = logging.getLogger(__name__)


class BoNapCsv(BoNapDuLieu):
    """Doc tep CSV sieu du lieu bai bao arXiv va kiem tra cac cot bat buoc.

    Tham so:
        duong_dan: duong dan toi tep CSV nguon.
        cot_bat_buoc: danh sach cot phai ton tai trong tep CSV.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le khi khoi tao; kiem tra khi goi nap().
    """

    def nap(self) -> pd.DataFrame:
        """Doc tep CSV voi cot id giu nguyen kieu chuoi va kiem tra luoc do.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame duoc nap tu tep CSV.

        Ngoai le:
            LoiDinhDangDuLieuError: khi tep khong ton tai hoac dinh dang CSV loi.
            LoiDuLieuRongError: khi tep khong co dong du lieu nao.
            ThieuCotError: khi thieu cot bat buoc.
        """
        self.kiem_tra_ton_tai()
        try:
            df = pd.read_csv(
                self._duong_dan,
                dtype={"id": str},
                low_memory=False,
                encoding="utf-8",
            )
        except pd.errors.EmptyDataError as loi:
            raise LoiDuLieuRongError(
                f"Tep CSV rong khong co du lieu: {self._duong_dan}"
            ) from loi
        except (OSError, UnicodeDecodeError, pd.errors.ParserError) as loi:
            raise LoiDinhDangDuLieuError(
                f"Khong doc duoc tep CSV '{self._duong_dan}': {loi}"
            ) from loi

        self.kiem_tra_luoc_do(df)
        logger.info("Da nap %s voi %d dong, %d cot.", repr(self), len(df), df.shape[1])
        return df


class BoNapJson(BoNapDuLieu):
    """Doc tep JSON Lines danh muc bai bao arXiv va kiem tra luoc do.

    Tham so:
        duong_dan: duong dan toi tep JSON Lines nguon.
        cot_bat_buoc: danh sach cot phai ton tai trong tep JSON.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le khi khoi tao; kiem tra khi goi nap().
    """

    def nap(self) -> pd.DataFrame:
        """Doc tep JSON Lines (hoac mang JSON) va kiem tra luoc do cot.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame chua du lieu danh muc bai bao.

        Ngoai le:
            LoiDinhDangDuLieuError: khi tep khong ton tai hoac loi cu phap JSON.
            LoiDuLieuRongError: khi tep JSON rong.
            ThieuCotError: khi thieu cot bat buoc.
        """
        self.kiem_tra_ton_tai()
        kich_thuoc = self._duong_dan.stat().st_size
        if kich_thuoc == 0:
            raise LoiDuLieuRongError(f"Tep JSON rong: {self._duong_dan}")

        try:
            # Toi uu toc do va bo nho cho tep JSON Lines lon bang json.loads theo dong
            if kich_thuoc > 5 * 1024 * 1024:
                df = self._doc_jsonl_toi_uu()
            else:
                df = pd.read_json(
                    self._duong_dan,
                    lines=True,
                    dtype={"id": str},
                    encoding="utf-8",
                )
        except ValueError:
            try:
                with self._duong_dan.open("r", encoding="utf-8") as tep:
                    du_lieu = json.load(tep)
                df = pd.DataFrame(du_lieu)
                if "id" in df.columns:
                    df["id"] = df["id"].astype("object")
            except (OSError, ValueError, TypeError) as loi:
                raise LoiDinhDangDuLieuError(
                    f"Tep JSON '{self._duong_dan}' sai dinh dang: {loi}"
                ) from loi
        except (OSError, UnicodeDecodeError) as loi:
            raise LoiDinhDangDuLieuError(
                f"Khong doc duoc tep JSON '{self._duong_dan}': {loi}"
            ) from loi

        self.kiem_tra_luoc_do(df)
        logger.info("Da nap %s voi %d dong, %d cot.", repr(self), len(df), df.shape[1])
        return df

    def _doc_jsonl_toi_uu(self) -> pd.DataFrame:
        """Doc tep JSON Lines dung luong lon chi giu cac cot can thiet de toi uu RAM.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame chua cac cot id, categories, doi, title (neu co).

        Ngoai le:
            ValueError: khi tep khong phai JSON Lines hop le.
        """
        cot_uu_tien = list(
            dict.fromkeys(
                list(self._cot_bat_buoc) + ["id", "categories", "doi", "title"]
            )
        )
        loads = json.loads
        cot_giu: list[str] = []
        bo_dem: dict[str, list[object]] = {}

        with self._duong_dan.open("r", encoding="utf-8") as tep:
            for dong in tep:
                dong_sach = dong.strip()
                if not dong_sach:
                    continue
                ban_ghi = loads(dong_sach)
                if not isinstance(ban_ghi, dict):
                    raise ValueError("Dong JSON Lines khong phai doi tuong dict.")
                if not cot_giu:
                    cot_giu = [c for c in cot_uu_tien if c in ban_ghi]
                    for c in ban_ghi:
                        if c in self._cot_bat_buoc and c not in cot_giu:
                            cot_giu.append(c)
                    bo_dem = {c: [] for c in cot_giu}
                for c in cot_giu:
                    bo_dem[c].append(ban_ghi.get(c))

        if not bo_dem:
            return pd.DataFrame()
        df = pd.DataFrame(bo_dem)
        if "id" in df.columns:
            df["id"] = df["id"].astype("object")
        return df


class BoNapDanhMuc(BoNapDuLieu):
    """Doc bang tra cuu anh xa ma danh muc arXiv sang ten linh vuc va nhom linh vuc.

    Tham so:
        duong_dan: duong dan toi tep danh_muc_arxiv.csv.
        cot_bat_buoc: danh sach cot bat buoc cua bang danh muc.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le khi khoi tao.
    """

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | None = None,
    ) -> None:
        """Khoi tao bo nap bang danh muc arXiv va bo dem tra cuu noi bo.

        Tham so:
            duong_dan: duong dan toi tep danh_muc_arxiv.csv.
            cot_bat_buoc: danh sach cot bat buoc, mac dinh 3 cot chuan.

        Tra ve:
            None.

        Ngoai le:
            Khong phat sinh ngoai le khi khoi tao.
        """
        cot_mac_dinh = ["ma_danh_muc", "ten_linh_vuc", "nhom_linh_vuc"]
        super().__init__(
            duong_dan=duong_dan,
            cot_bat_buoc=cot_bat_buoc if cot_bat_buoc is not None else cot_mac_dinh,
        )
        self._ban_do: dict[str, tuple[str, str]] = {}

    def nap(self) -> pd.DataFrame:
        """Doc tep bang tra cuu danh muc arXiv va xay dung tu dien tra cuu nhanh.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame chua anh xa ma_danh_muc, ten_linh_vuc, nhom_linh_vuc.

        Ngoai le:
            LoiDinhDangDuLieuError: khi tep khong ton tai hoac doc loi.
            LoiDuLieuRongError: khi bang danh muc rong.
            ThieuCotError: khi thieu cot bat buoc.
        """
        self.kiem_tra_ton_tai()
        try:
            df = pd.read_csv(self._duong_dan, dtype=str, encoding="utf-8")
        except pd.errors.EmptyDataError as loi:
            raise LoiDuLieuRongError(f"Tep danh muc rong: {self._duong_dan}") from loi
        except (OSError, UnicodeDecodeError, pd.errors.ParserError) as loi:
            raise LoiDinhDangDuLieuError(
                f"Khong doc duoc tep danh muc '{self._duong_dan}': {loi}"
            ) from loi

        self.kiem_tra_luoc_do(df)
        df = df.copy()
        for cot in ("ma_danh_muc", "ten_linh_vuc", "nhom_linh_vuc"):
            df[cot] = df[cot].astype(str).str.strip()
        df = df.drop_duplicates(subset=["ma_danh_muc"], keep="last").reset_index(
            drop=True
        )
        self._ban_do = {
            row["ma_danh_muc"]: (row["ten_linh_vuc"], row["nhom_linh_vuc"])
            for _, row in df.iterrows()
        }
        logger.info("Da nap %s voi %d ma danh muc.", repr(self), len(self))
        return df

    def __len__(self) -> int:
        """Tra ve so luong ma danh muc da duoc nap vao bang tra cuu.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            So nguyen la so ma danh muc duy nhat.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return len(self._ban_do)

    def __getitem__(self, ma_danh_muc: str) -> tuple[str, str]:
        """Tra cuu ten linh vuc va nhom linh vuc theo ma danh muc arXiv.

        Tham so:
            ma_danh_muc: ma danh muc arXiv, vi du 'cs.LG'.

        Tra ve:
            Bo hai chuoi (ten_linh_vuc, nhom_linh_vuc).

        Ngoai le:
            LoiDinhDangDuLieuError: khi ma danh muc khong ton tai trong bang tra cuu.
        """
        ma_sach = str(ma_danh_muc).strip()
        if ma_sach not in self._ban_do:
            raise LoiDinhDangDuLieuError(
                f"Ma danh muc '{ma_sach}' khong ton tai trong bang tra cuu."
            )
        return self._ban_do[ma_sach]


class BoHopNhatNguon:
    """Quan ly quan he chua cac bo nap de doi chieu khoa va hop nhat hai nguon arXiv.

    Tham so:
        bo_nap_day: doi tuong BoNapDuLieu doc nguon day.csv.
        bo_nap_cat: doi tuong BoNapDuLieu doc nguon category.json.
        cau_hinh: doi tuong CauHinh cua du an.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le khi khoi tao.
    """

    def __init__(
        self,
        bo_nap_day: BoNapDuLieu,
        bo_nap_cat: BoNapDuLieu,
        cau_hinh: CauHinh,
    ) -> None:
        """Khoi tao bo hop nhat nguon voi cac bo nap thanh phan va cau hinh.

        Tham so:
            bo_nap_day: bo nap doc tep day.csv.
            bo_nap_cat: bo nap doc tep category.json.
            cau_hinh: cau hinh du an chua tien to id chuan.

        Tra ve:
            None.

        Ngoai le:
            Khong phat sinh ngoai le khi khoi tao.
        """
        self._bo_nap_day = bo_nap_day
        self._bo_nap_cat = bo_nap_cat
        self._cau_hinh = cau_hinh
        self._thong_ke_doi_chieu: dict[str, int] = {}

    @property
    def thong_ke_doi_chieu(self) -> dict[str, int]:
        """Tra ve thong ke so khoa khop va khoa mo coi cua lan hop nhat gan nhat.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Tu dien ghi nhan so dong nguon, khoa duy nhat, khoa khop va khoa mo coi.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return dict(self._thong_ke_doi_chieu)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta bo hop nhat va hai bo nap nguon.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Chuoi bieu dien doi tuong BoHopNhatNguon.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return f"BoHopNhatNguon(day={self._bo_nap_day!r}, cat={self._bo_nap_cat!r})"

    def hop_nhat(self) -> pd.DataFrame:
        """Nap hai nguon, doi chieu khoa va ghep bang giu nguyen id tho de khau lam sach xu ly.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame hop nhat giua day.csv va category.json theo khoa id chuan hoa tam.

        Ngoai le:
            LoiDuLieuRongError: khi khong co khoa nao khop giua hai nguon.
            LoiDinhDangDuLieuError: khi doc nguon loi.
            ThieuCotError: khi nguon thieu cot bat buoc.
        """
        df_day = self._bo_nap_day.nap()
        df_cat = self._bo_nap_cat.nap()

        tien_to = self._cau_hinh.tien_to_id
        day_id_khop = BoNapDuLieu.chuan_hoa_cot_id(df_day["id"], tien_to)
        cat_id_khop = BoNapDuLieu.chuan_hoa_cot_id(df_cat["id"], tien_to)

        tap_day = set(day_id_khop.dropna().unique())
        tap_cat = set(cat_id_khop.dropna().unique())
        khoa_khop = tap_day & tap_cat
        mo_coi_day = tap_day - tap_cat
        mo_coi_cat = tap_cat - tap_day

        self._thong_ke_doi_chieu = {
            "so_dong_day_tho": int(len(df_day)),
            "so_dong_cat_tho": int(len(df_cat)),
            "so_id_duy_nhat_day": int(len(tap_day)),
            "so_id_duy_nhat_cat": int(len(tap_cat)),
            "so_id_khop": int(len(khoa_khop)),
            "so_id_mo_coi_day": int(len(mo_coi_day)),
            "so_id_mo_coi_cat": int(len(mo_coi_cat)),
        }
        logger.info(
            "Doi chieu khoa hop nhat: day=%d dong (%d ID duy nhat), "
            "cat=%d dong (%d ID duy nhat), khop=%d ID, mo_coi_day=%d, mo_coi_cat=%d.",
            len(df_day),
            len(tap_day),
            len(df_cat),
            len(tap_cat),
            len(khoa_khop),
            len(mo_coi_day),
            len(mo_coi_cat),
        )

        # Giu cac cot phuc vu lam sach va phan tich de giam dung luong tep trung gian
        cot_day_can_giu = [
            c
            for c in (
                "id",
                "title",
                "journal-ref",
                "doi",
                "versions",
                "update_date",
                "authors_parsed",
            )
            if c in df_day.columns
        ]
        df_day_tam = df_day[cot_day_can_giu].assign(_id_khop=day_id_khop)
        df_cat_tam = (
            df_cat.assign(_id_khop=cat_id_khop)
            .dropna(subset=["_id_khop"])
            .drop_duplicates(subset=["_id_khop"], keep="last")
        )

        cot_cat_can_lay = ["_id_khop", "categories"]
        if "doi" in df_cat_tam.columns:
            cot_cat_can_lay.append("doi")

        df_hop = pd.merge(
            df_day_tam,
            df_cat_tam[cot_cat_can_lay],
            on="_id_khop",
            how="inner",
            suffixes=("", "_cat"),
            validate="many_to_one",
        )
        df_hop = df_hop.drop(columns=["_id_khop"])

        if "doi_cat" in df_hop.columns:
            if "doi" in df_hop.columns:
                df_hop["doi"] = df_hop["doi"].combine_first(df_hop["doi_cat"])
            else:
                df_hop["doi"] = df_hop["doi_cat"]
            df_hop = df_hop.drop(columns=["doi_cat"])

        if df_hop.empty:
            raise LoiDuLieuRongError(
                "Khong co ban ghi nao khop khoa id giua day.csv va category.json."
            )

        logger.info(
            "Hoan tat hop nhat: vao_day=%d, vao_cat=%d, ra=%d dong, loai_mo_coi_day=%d ID.",
            len(df_day),
            len(df_cat),
            len(df_hop),
            len(mo_coi_day),
        )
        return df_hop


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu tu mot tep CSV, JSON Lines hoac thu muc chua hai nguon arXiv.

    Tham so:
        duong_dan: duong dan toi tep CSV, tep JSON Lines, hoac thu muc nguon.

    Tra ve:
        Bang DataFrame duoc doc va kiem tra luoc do.

    Ngoai le:
        LoiDinhDangDuLieuError: khi duong dan khong ton tai hoac dinh dang khong ho tro.
        LoiDuLieuRongError: khi du lieu doc ra rong.
        ThieuCotError: khi bang du lieu thieu cot bat buoc.
    """
    path = Path(duong_dan)
    cau_hinh = CauHinh.mac_dinh()

    if path.is_dir():
        tep_day = path / "day.csv"
        tep_cat = path / "category.json"
        bo_day = BoNapCsv(tep_day, cau_hinh.luoc_do["cot_bat_buoc_day"])
        bo_cat = BoNapJson(tep_cat, cau_hinh.luoc_do["cot_bat_buoc_cat"])
        return BoHopNhatNguon(bo_day, bo_cat, cau_hinh).hop_nhat()

    duoi = path.suffix.lower()
    if duoi == ".csv":
        if "danh_muc" in path.stem.lower():
            bo_nap: BoNapDuLieu = BoNapDanhMuc(
                path, cau_hinh.luoc_do["cot_bat_buoc_danh_muc"]
            )
        else:
            bo_nap = BoNapCsv(path, cau_hinh.luoc_do["cot_bat_buoc_day"])
        return bo_nap.nap()

    if duoi in {".json", ".jsonl"}:
        bo_nap = BoNapJson(path, cau_hinh.luoc_do["cot_bat_buoc_cat"])
        return bo_nap.nap()

    raise LoiDinhDangDuLieuError(
        f"Dinh dang tep khong duoc ho tro cho '{path}' (chi ho tro .csv, .json, .jsonl)."
    )
