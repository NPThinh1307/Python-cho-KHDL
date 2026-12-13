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
