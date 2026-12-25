"""Cac lop ngoai le rieng va lop truu tuong dung chung cho goi xu_huong_arxiv."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class LoiDuAnArxiv(Exception):
    """Lop ngoai le goc cho toan bo chuong trinh phan tich arXiv.

    Tham so:
        thong_bao: noi dung mo ta loi, dung mac dinh neu khong truyen.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le phu.
    """

    thong_bao_mac_dinh: str = "Da xay ra loi trong chuong trinh phan tich arXiv."

    def __init__(self, thong_bao: str | None = None) -> None:
        """Khoi tao doi tuong ngoai le voi thong bao ro rang.

        Tham so:
            thong_bao: chuoi mo ta chi tiet loi.

        Tra ve:
            None.

        Ngoai le:
            Khong phat sinh ngoai le phu.
        """
        noi_dung = thong_bao if thong_bao is not None else self.thong_bao_mac_dinh
        super().__init__(noi_dung)


class LoiCauHinhError(LoiDuAnArxiv):
    """Phat ra khi tep cau hinh thieu khoa hoac gia tri khong hop le."""

    thong_bao_mac_dinh = "Tep cau hinh co gia tri khong hop le hoac thieu khoa."


class ThieuCotError(LoiDuAnArxiv):
    """Phat ra khi bang du lieu thieu mot hoac nhieu cot bat buoc."""

    thong_bao_mac_dinh = "Bang du lieu thieu cot bat buoc."


class LoiDinhDangDuLieuError(LoiDuAnArxiv):
    """Phat ra khi tep nguon khong ton tai, sai dinh dang hoac cot loi."""

    thong_bao_mac_dinh = "Tep nguon sai dinh dang hoac khong doc duoc."


class LoiDuLieuRongError(LoiDuAnArxiv):
    """Phat ra khi bang du lieu rong khong the xu ly tiep."""

    thong_bao_mac_dinh = "Bang du lieu rong, khong the xu ly tiep."


class BoNapDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien chuan cho cac bo nap du lieu nguon.

    Tham so:
        duong_dan: duong dan toi tep du lieu nguon.
        cot_bat_buoc: danh sach cac cot phai co trong tep nguon.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le khi khoi tao; kiem tra khi goi nap().
    """

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | None = None,
    ) -> None:
        """Khoi tao bo nap voi duong dan tep va danh sach cot bat buoc.

        Tham so:
            duong_dan: duong dan tuong doi toi tep du lieu.
            cot_bat_buoc: danh sach ten cot bat buoc phai ton tai.

        Tra ve:
            None.

        Ngoai le:
            Khong phat sinh ngoai le khi khoi tao.
        """
        self._duong_dan = Path(duong_dan)
        self._cot_bat_buoc = list(cot_bat_buoc) if cot_bat_buoc is not None else []

    @property
    def duong_dan(self) -> Path:
        """Tra ve duong dan tep nguon dang duoc quan ly.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Doi tuong Path tro toi tep nguon.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._duong_dan

    @property
    def cot_bat_buoc(self) -> list[str]:
        """Tra ve ban sao danh sach cot bat buoc cua nguon du lieu.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Danh sach ten cot bat buoc.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return list(self._cot_bat_buoc)

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong bo nap phuc vu ghi nhat ky.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Chuoi bieu dien ten lop va duong dan tep nguon.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return f"{self.__class__.__name__}(duong_dan={str(self._duong_dan)!r})"

    def kiem_tra_ton_tai(self) -> None:
        """Kiem tra tep nguon co ton tai va la tep hop le hay khong.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            None.

        Ngoai le:
            LoiDinhDangDuLieuError: khi tep khong ton tai hoac la thu muc.
        """
        if not self._duong_dan.exists() or not self._duong_dan.is_file():
            raise LoiDinhDangDuLieuError(
                f"Khong tim thay tep nguon hop le: {self._duong_dan}"
            )

    @staticmethod
    def chuan_hoa_cot_id(cot_id: pd.Series, tien_to: str) -> pd.Series:
        """Chuan hoa cot id ve dang day du co tien to URL arXiv.

        Tham so:
            cot_id: chuoi Series chua ma dinh danh bai bao tho.
            tien_to: tien to chuan, vi du 'https://arxiv.org/abs/'.

        Tra ve:
            Series moi chua cac id da duoc chuan hoa; giu nguyen NaN neu thieu.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        ket_qua = cot_id.copy()
        la_hop_le = ket_qua.notna()
        chuoi = ket_qua.loc[la_hop_le].astype(str).str.strip()
        la_rong = chuoi.eq("")
        chuoi = chuoi.mask(la_rong, pd.NA)

        con_hop_le = chuoi.notna()
        gia_tri = chuoi.loc[con_hop_le]
        thieu_tien_to = ~gia_tri.str.startswith(tien_to)
        gia_tri = gia_tri.where(~thieu_tien_to, tien_to + gia_tri)

        ket_qua = pd.Series(pd.NA, index=cot_id.index, dtype="object")
        ket_qua.loc[gia_tri.index] = gia_tri
        return ket_qua

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Doc tep du lieu nguon va tra ve DataFrame da kiem tra luoc do.

        Tham so:
            Khong nhan tham so.

        Tra ve:
            Bang DataFrame duoc nap tu tep nguon.

        Ngoai le:
            LoiDinhDangDuLieuError: khi tep loi hoac khong doc duoc.
            LoiDuLieuRongError: khi bang doc ra rong.
            ThieuCotError: khi bang thieu cot bat buoc.
        """

    def kiem_tra_luoc_do(self, df: pd.DataFrame) -> None:
        """Kiem tra bang du lieu co day du cot bat buoc va hop le khong.
        Tham so:
            df: bang DataFrame vua doc tu tep nguon.

        Tra ve:
            None.

        Ngoai le:
            LoiDuLieuRongError: khi bang du lieu rong.
            ThieuCotError: khi thieu cot bat buoc.
        """
        if df.empty:
            raise LoiDuLieuRongError(f"Bang du lieu rong trong tep: {self._duong_dan}")
        thieu = [cot for cot in self._cot_bat_buoc if cot not in df.columns]
        if thieu:
            raise ThieuCotError(
                f"Tep '{self._duong_dan}' thieu cot bat buoc: {', '.join(thieu)}"
            )
