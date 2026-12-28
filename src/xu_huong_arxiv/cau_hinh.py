"""Doc, kiem tra hop le va cung cap cau hinh tu tep cau_hinh.yaml."""

from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import LoiCauHinhError

DUONG_DAN_CAU_HINH_MAC_DINH = Path("cau_hinh.yaml")


class CauHinh:
    """Quan ly toan bo duong dan, nguong va tham so cau hinh cua du an.

    Tham so:
        du_lieu: tu dien cau hinh da duoc nap tu tep YAML.
        duong_dan_tep: duong dan tep cau hinh nguon (neu co).

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        LoiCauHinhError: khi cau hinh thieu nhom khoa bat buoc hoac sai gia tri.
    """

    KHOA_BAT_BUOC: tuple[str, ...] = ("du_an", "duong_dan", "luoc_do", "phan_tich")

    def __init__(
        self,
        du_lieu: dict[str, Any],
        duong_dan_tep: str | Path | None = None,
    ) -> None:
        """Khoi tao doi tuong cau hinh va kiem tra tinh hop le cua tham so.

        Tham so:
            du_lieu: tu dien chua cac nhom khoa cau hinh.
            duong_dan_tep: duong dan tep YAML nguon dung de ghi log.

        Tra ve:
            None.

        Ngoai le:
            LoiCauHinhError: khi thieu khoa hoac gia tri tham so khong hop le.
        """
        if not isinstance(du_lieu, dict):
            raise LoiCauHinhError("Noi dung cau hinh phai la mot anh xa YAML (dict).")
        self._du_lieu = du_lieu
        self._duong_dan_tep = Path(duong_dan_tep) if duong_dan_tep else None
        self._kiem_tra_hop_le()

    @classmethod
    def tu_tep(cls, duong_dan: str | Path = DUONG_DAN_CAU_HINH_MAC_DINH) -> "CauHinh":
        """Nap doi tuong CauHinh tu tep YAML tren dia.

        Tham so:
            duong_dan: duong dan tuong doi toi tep cau_hinh.yaml.

        Tra ve:
            Doi tuong CauHinh da duoc kiem tra hop le.

        Ngoai le:
            LoiCauHinhError: khi tep khong ton tai hoac cu phap YAML sai.
        """
        path = Path(duong_dan)
        if not path.exists() or not path.is_file():
            raise LoiCauHinhError(f"Khong tim thay tep cau hinh: {path}")
        try:
            with path.open("r", encoding="utf-8") as tep:
                du_lieu = yaml.safe_load(tep)
        except (OSError, yaml.YAMLError) as loi:
            raise LoiCauHinhError(
                f"Khong doc duoc tep cau hinh '{path}': {loi}"
            ) from loi
        return cls(du_lieu=du_lieu, duong_dan_tep=path)

    @classmethod
    def mac_dinh(cls) -> "CauHinh":
        """Nap cau hinh mac dinh tu cau_hinh.yaml neu co, nguoc lai dung gia tri chuan.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Doi tuong CauHinh hop le cho cac ham cong khai.

        Ngoai le:
            LoiCauHinhError: khi tep cau_hinh.yaml ton tai nhung bi loi.
        """
        if DUONG_DAN_CAU_HINH_MAC_DINH.exists():
            return cls.tu_tep(DUONG_DAN_CAU_HINH_MAC_DINH)
        return cls(du_lieu=cls._tao_cau_hinh_du_phong())

    @staticmethod
    def _tao_cau_hinh_du_phong() -> dict[str, Any]:
        """Tao tu dien cau hinh du phong khi khong co tep cau_hinh.yaml o thu muc hien hanh.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Tu dien cau hinh day du cac khoa mac dinh.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return {
            "du_an": {
                "nhom": "25",
                "ma_lop": "25KDL",
                "thanh_vien": ["25280006", "25280009", "25280018", "25280040"],
                "cau_hoi": (
                    "Tren kho luu tru arXiv, nhung linh vuc nao phat trien manh "
                    "gan day va dac trung cong bo thay doi ra sao qua cac giai doan?"
                ),
            },
            "duong_dan": {
                "day_csv": "data/raw/day.csv",
                "category_json": "data/raw/category.json",
                "danh_muc_ngoai": "data/external/danh_muc_arxiv.csv",
                "du_lieu_trung_gian": "data/interim/du_lieu_hop_nhat.csv",
                "du_lieu_sach": "data/processed/du_lieu_sach.csv",
                "thu_muc_ket_qua": "ket_qua",
                "thu_muc_hinh": "ket_qua/hinh",
                "thu_muc_bang": "ket_qua/bang",
                "tep_tom_tat": "ket_qua/tom_tat.json",
                "tep_nhat_ky": "ket_qua/nhat_ky.log",
            },
            "luoc_do": {
                "cot_bat_buoc_day": ["id", "title", "versions", "authors_parsed"],
                "cot_bat_buoc_cat": ["id", "categories"],
                "cot_bat_buoc_hop_nhat": [
                    "id",
                    "title",
                    "versions",
                    "authors_parsed",
                    "categories",
                ],
                "cot_bat_buoc_danh_muc": [
                    "ma_danh_muc",
                    "ten_linh_vuc",
                    "nhom_linh_vuc",
                ],
                "cot_bat_buoc_sach": [
                    "id",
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
                ],
                "cot_kiem_tra_thieu": [
                    "id",
                    "title",
                    "versions",
                    "authors_parsed",
                    "categories",
                    "doi",
                    "journal-ref",
                ],
                "cot_loai_bo": [
                    "update_date",
                    "comments",
                    "report-no",
                    "license",
                    "submitter",
                    "authors",
                    "versions",
                    "authors_parsed",
                ],
                "tien_to_id_chuan": "https://arxiv.org/abs/",
            },
            "chuan_hoa_danh_muc": {
                "danh_muc_cu_can_anh_xa": [
                    "acc-phys",
                    "adap-org",
                    "alg-geom",
                    "ao-sci",
                    "atom-ph",
                    "bayes-an",
                    "chao-dyn",
                    "chem-ph",
                    "cmp-lg",
                    "comp-gas",
                    "dg-ga",
                    "funct-an",
                    "mtrl-th",
                    "patt-sol",
                    "plasm-ph",
                    "q-alg",
                    "solv-int",
                    "supr-con",
                ],
                "quy_tac_nhom_du_phong": {
                    "cs": "Khoa hoc May tinh",
                    "cmp-lg": "Khoa hoc May tinh",
                    "math": "Toan hoc",
                    "alg-geom": "Toan hoc",
                    "dg-ga": "Toan hoc",
                    "funct-an": "Toan hoc",
                    "q-alg": "Toan hoc",
                    "stat": "Thong ke",
                    "eess": "Ky thuat Dien & He thong",
                    "econ": "Kinh te hoc",
                    "q-bio": "Sinh hoc Dinh luong",
                    "q-fin": "Tai chinh Dinh luong",
                    "astro-ph": "Vat ly",
                    "cond-mat": "Vat ly",
                    "gr-qc": "Vat ly",
                    "hep-ex": "Vat ly",
                    "hep-lat": "Vat ly",
                    "hep-ph": "Vat ly",
                    "hep-th": "Vat ly",
                    "math-ph": "Vat ly",
                    "nlin": "Vat ly",
                    "nucl-ex": "Vat ly",
                    "nucl-th": "Vat ly",
                    "physics": "Vat ly",
                    "quant-ph": "Vat ly",
                },
                "nhom_mac_dinh": "Khac",
            },
            "phan_tich": {
                "giai_doan_gan_day_so_nam": 5,
                "cua_so_trung_binh_truot": 3,
                "nguong_bai_toi_thieu_cagr": 500,
                "nguong_bai_toi_thieu_nam_dau_cagr": 50,
                "nguong_lien_nganh_so_danh_muc": 2,
                "nam_min_hop_le": 1990,
                "nam_max_hop_le": 2030,
                "cac_moc_giai_doan": [
                    {"ten": "Truoc 2010", "tu_nam": 1990, "den_nam": 2009},
                    {"ten": "2010-2014", "tu_nam": 2010, "den_nam": 2014},
                    {"ten": "2015-2019", "tu_nam": 2015, "den_nam": 2019},
                    {"ten": "2020-nay", "tu_nam": 2020, "den_nam": 2030},
                ],
                "top_linh_vuc": 10,
                "top_cap_lien_nganh": 10,
                "dpi_bieu_do": 150,
            },
        }

    def _kiem_tra_hop_le(self) -> None:
        """Kiem tra su ton tai va gia tri hop le cua cac khoa trong cau hinh.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            None.

        Ngoai le:
            LoiCauHinhError: khi thieu khoa hoac tham so so nam ngoai mien hop le.
        """
        thieu = [khoa for khoa in self.KHOA_BAT_BUOC if khoa not in self._du_lieu]
        if thieu:
            raise LoiCauHinhError(
                f"Tep cau hinh thieu nhom khoa bat buoc: {', '.join(thieu)}"
            )

        phan_tich = self._du_lieu["phan_tich"]
        if int(phan_tich.get("dpi_bieu_do", 0)) < 150:
            raise LoiCauHinhError(
                "Tham so 'phan_tich.dpi_bieu_do' phai tu 150 tro len."
            )
        if int(phan_tich.get("giai_doan_gan_day_so_nam", 0)) < 2:
            raise LoiCauHinhError(
                "Tham so 'phan_tich.giai_doan_gan_day_so_nam' phai tu 2 tro len."
            )
        if int(phan_tich.get("cua_so_trung_binh_truot", 0)) < 1:
            raise LoiCauHinhError(
                "Tham so 'phan_tich.cua_so_trung_binh_truot' phai la so nguyen duong."
            )
        if not phan_tich.get("cac_moc_giai_doan"):
            raise LoiCauHinhError(
                "Tham so 'phan_tich.cac_moc_giai_doan' khong duoc rong."
            )

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong CauHinh.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Chuoi mo ta nhom va tep nguon cua cau hinh.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return f"CauHinh(nhom={self.nhom!r}, " f"tep={str(self._duong_dan_tep)!r})"

    def __eq__(self, other: object) -> bool:
        """So sanh hai doi tuong CauHinh dua tren noi dung tu dien cau hinh.

        Tham so:
            other: doi tuong can so sanh.

        Tra ve:
            True neu hai doi tuong co cung noi dung cau hinh, nguoc lai False.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        if not isinstance(other, CauHinh):
            return False
        return self._du_lieu == other._du_lieu

    @property
    def du_an(self) -> dict[str, Any]:
        """Tra ve nhom thong tin chung cua du an.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Tu dien thong tin du an.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return dict(self._du_lieu["du_an"])

    @property
    def nhom(self) -> str:
        """Tra ve ma so nhom thuc hien do an.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Chuoi ma so nhom.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return str(self._du_lieu["du_an"].get("nhom", "25"))

    @property
    def thanh_vien(self) -> list[str]:
        """Tra ve danh sach MSSV cac thanh vien trong nhom.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Danh sach chuoi MSSV.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return [str(tv) for tv in self._du_lieu["du_an"].get("thanh_vien", [])]

    @property
    def cau_hoi(self) -> str:
        """Tra ve cau hoi phan tich chinh cua du an.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Chuoi cau hoi phan tich.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return str(self._du_lieu["du_an"].get("cau_hoi", ""))

    @property
    def duong_dan(self) -> dict[str, Path]:
        """Tra ve tu dien anh xa ten duong dan sang doi tuong Path.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Tu dien {ten_khoa: Path}.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return {k: Path(v) for k, v in self._du_lieu["duong_dan"].items()}

    @property
    def luoc_do(self) -> dict[str, Any]:
        """Tra ve nhom cau hinh luoc do cot va quy tac id.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Tu dien luoc do cot.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return dict(self._du_lieu["luoc_do"])

    @property
    def tien_to_id(self) -> str:
        """Tra ve tien to chuan cho ma dinh danh arXiv.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Chuoi tien to URL arXiv.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return str(
            self._du_lieu["luoc_do"].get("tien_to_id_chuan", "https://arxiv.org/abs/")
        )

    @property
    def chuan_hoa_danh_muc(self) -> dict[str, Any]:
        """Tra ve quy tac chuan hoa danh muc va anh xa nhom du phong.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Tu dien quy tac chuan hoa danh muc.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return dict(self._du_lieu.get("chuan_hoa_danh_muc", {}))

    @property
    def phan_tich(self) -> dict[str, Any]:
        """Tra ve nhom tham so phan tich va truc quan hoa.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Tu dien tham so phan tich.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return dict(self._du_lieu["phan_tich"])

    @property
    def cac_moc_giai_doan(self) -> list[dict[str, Any]]:
        """Tra ve danh sach cac moc giai doan thoi gian.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Danh sach tu dien {ten, tu_nam, den_nam}.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return list(self._du_lieu["phan_tich"]["cac_moc_giai_doan"])

    @property
    def top_linh_vuc(self) -> int:
        """Tra ve so luong linh vuc hang dau can thong ke va ve bieu do.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            So nguyen top_linh_vuc.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return int(self._du_lieu["phan_tich"].get("top_linh_vuc", 10))

    @property
    def top_cap_lien_nganh(self) -> int:
        """Tra ve so cap danh muc dong xuat hien hang dau.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            So nguyen top_cap_lien_nganh.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return int(self._du_lieu["phan_tich"].get("top_cap_lien_nganh", 10))

    @property
    def dpi_bieu_do(self) -> int:
        """Tra ve do phan giai DPI cua bieu do PNG.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            So nguyen DPI (>= 150).

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return int(self._du_lieu["phan_tich"].get("dpi_bieu_do", 150))

    @property
    def duong_dan_drive(self) -> str:
        """Tra ve duong dan den drive cua dataset

        Tham so:
            Khong nhan tham so

        Tra ve:
            Duong dan den drive cua dataset

        Ngoai le:
            Khong phat sinh ngoai le
        """
        return str(
            self._du_lieu.get(
                "duong_dan_drive",
                "https://drive.google.com/file/d/1XLUWaL3N4FjIZ5kblRsbVnccEQF6nvPS/view?usp=sharing",
            )
        )
