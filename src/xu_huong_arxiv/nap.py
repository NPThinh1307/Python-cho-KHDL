from pathlib import Path

import pandas as pd


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    return pd.read_csv(duong_dan)