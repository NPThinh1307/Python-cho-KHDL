import json
import logging
from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BoNapDuLieu,
    LoiDinhDangDuLieuError,
    LoiDuLieuRongError,
    ThieuCotError,
)

logger = logging.getLogger(__name__)


class BoNapCsv(BoNapDuLieu):
    """Doc file csv. Tham so gom duong dan va cac cot bat buoc."""

    def nap(self) -> pd.DataFrame:
        """Nap du lieu và tra ve Dataframe cua du lieu vua doc."""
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

    def kiem_tra_luoc_do(self, df: pd.DataFrame) -> None:
        """Kiem tra xem co thieu cot nao trong cot bat buoc khong."""
        if df.empty:
            raise LoiDuLieuRongError(f"Bang du lieu rong trong tep: {self._duong_dan}")
        thieu = [cot for cot in self._cot_bat_buoc if cot not in df.columns]
        if thieu:
            raise ThieuCotError(
                f"Tep '{self._duong_dan}' thieu cot bat buoc: {', '.join(thieu)}"
            )


class BoNapJson(BoNapDuLieu):
    """Doc file Jsonl. Tham so gom duong dan va cac cot bat buoc"""

    def nap(self) -> pd.DataFrame:
        """Doc du lieu va tra ve Dataframe cua du lieu vua doc"""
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

    def kiem_tra_luoc_do(self, df: pd.DataFrame) -> None:
        """Kiem tra xem co thieu cot bat buoc nao khong."""
        if df.empty:
            raise LoiDuLieuRongError(f"Bang du lieu rong trong tep: {self._duong_dan}")
        thieu = [cot for cot in self._cot_bat_buoc if cot not in df.columns]
        if thieu:
            raise ThieuCotError(
                f"Tep '{self._duong_dan}' thieu cot bat buoc: {', '.join(thieu)}"
            )
