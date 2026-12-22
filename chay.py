"""Diem vao duy nhat cua chuong trinh phan tich xu huong arXiv."""

import argparse
import json
import logging
from pathlib import Path
import platform
import random
import sys
import time
from typing import Any

import numpy as np
import pandas as pd

CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")


