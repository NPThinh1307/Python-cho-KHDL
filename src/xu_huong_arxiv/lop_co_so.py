"""Cac lop ngoai le rieng va lop truu tuong dung chung cho goi xu_huong_arxiv."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd

# ============================================================================
# PHAN 1: HE THONG 5 LOP NGOAI LE
# ============================================================================

class LoiDuAnArxiv(Exception):
    """Lop ngoai le goc cho toan bo chuong trinh phan tich arXiv."""
    thong_bao_mac_dinh = "Da xay ra loi trong chuong trinh phan tich arXiv"

    def __init__(self, thong_bao: str | None = None) -> None:
        #Neu khong truyen thong bao thi dung thong bao mac dinh cua lop
        noi_dung = thong_bao if thong_bao else self.thong_bao_mac_dinh
        super().__init__(noi_dung)

class LoiCauHinhError(LoiDuAnArxiv):
    """Phat ra khi tep cau hinh thieu khoa hoac gia tri khong hop le."""
    thong_bao_mac_dinh = "Tep cau hinh co gia tri khong hop le hoac thieu khoa"

class ThieuCotError(LoiDuAnArxiv):
    """Phat ra khi bang du lieu thieu cot bat buoc."""
    thong_bao_mac_dinh = "Bang du lieu thieu cot bat buoc"

class LoiDinhDangDuLieuError(LoiDuAnArxiv):
    """Phat ra khi tep nguon sai dinh dang hoac khong doc duoc."""
    thong_bao_mac_dinh = "Tep nguon sai dinh dang hoac khong doc duoc"

class LoiDuLieuRongError(LoiDuAnArxiv):
    """Phat ra khi bang du lieu rong khong the xu ly tiep."""
    thong_bao_mac_dinh = "Bang du lieu rong, khong the xu ly tiep"
def lop_truu_tuong():
    pass


  
class BoNapDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien nap du lieu tu mot nguon tep."""

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: list[str],
    ) -> None:
        """Khoi tao bo nap du lieu.

        Args:
            duong_dan: Duong dan toi tep du lieu nguon.
            cot_bat_buoc: Danh sach ten cot bat buoc.

        Returns:
            None.
        """
        self._duong_dan = Path(duong_dan)
        self._cot_bat_buoc = list(cot_bat_buoc)

    @property
    def duong_dan(self) -> Path:
        """Tra ve duong dan tep nguon dang Path."""
        return self._duong_dan

    @property
    @abstractmethod
    def dinh_dang(self) -> str:
        """Tra ve ten dinh dang tep ma lop con ho tro."""

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Doc du lieu tu tep nguon va tra ve DataFrame.

        Returns:
            DataFrame da doc va kiem tra luoc do.

        Raises:
            LoiDinhDangDuLieuError: Khi tep sai dinh dang hoac khong doc duoc.
            LoiDuLieuRongError: Khi DataFrame rong.
            ThieuCotError: Khi thieu cot bat buoc.
        """
        raise NotImplementedError

    def kiem_tra_luoc_do(self, df: pd.DataFrame) -> None:
        """Kiem tra DataFrame khong rong va co du cac cot bat buoc.

        Args:
            df: Bang du lieu vua doc.

        Returns:
            None.

        Raises:
            LoiDuLieuRongError: Khi DataFrame rong.
            ThieuCotError: Khi thieu it nhat mot cot bat buoc.
        """
        if df.empty:
            raise LoiDuLieuRongError(
                f"Du lieu doc tu '{self._duong_dan}' dang rong."
            )

        cot_thieu = [
            cot
            for cot in self._cot_bat_buoc
            if cot not in df.columns
        ]

        if cot_thieu:
            raise ThieuCotError(
                f"Du lieu thieu cac cot bat buoc: {cot_thieu}."
            )

    def __repr__(self) -> str:
        """Bieu dien chuoi cua doi tuong bo nap du lieu."""
        return (
            f"{self.__class__.__name__}"
            f"(duong_dan={str(self._duong_dan)!r})"
        )