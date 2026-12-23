# Phan tich xu huong phat trien cac linh vuc nghien cuu khoa hoc tren du lieu arXiv

## Cau hoi phan tich

Tren kho luu tru arXiv (giai doan 1992--2026), du an tra loi dong thoi 5 cau hoi phan tich dinh luong:

1. **Tang truong gan day**: Nhung linh vuc/danh muc (`categories`) nao phat trien manh nhat giai doan gan day (2022--2026) xet theo so luong bai bao, toc do tang truong nam (YoY %) va toc do tang truong kep hang nam (CAGR %)?
2. **Phat trien qua cac giai doan**: Quy mo bai bao, ty trong (%) va trung binh truot 3 nam cua moi nhom linh vuc dich chuyen nhu the nao qua 4 giai doan (`Truoc 2010`, `2010-2014`, `2015-2019`, `2020-nay`)?
3. **Tinh lien nganh**: Ty le bai bao lien nganh (gan tu 2 ma `categories` tro len) thay doi ra sao qua tung giai doan va nhung cap danh muc nao dong xuat hien nhieu nhat?
4. **Quy mo tac gia va tan suat cap nhat**: Trung vi so tac gia (`so_tac_gia` tu `authors_parsed`) va trung binh so phien ban (`so_phien_ban` tu `versions`) khac nhau ra sao giua cac nhom linh vuc?
5. **Xuat ban chinh thuc**: Ty le bai bao co ma dinh danh `DOI` (`co_doi`) va thong tin tap chi `journal-ref` (`co_journal_ref`) chenh lech ra sao giua cac nhom linh vuc?

## Nguon du lieu

Du an hop nhat hai nguon du lieu tho doc lap qua khoa `id` va mot bang tra cuu danh muc chuan cua arXiv (giay phep CC0 1.0 Public Domain tren Kaggle arXiv Dataset, cho phep su dung cho muc dich hoc tap):

- `data/raw/day.csv` (~1.45 GB, 3.000.169 dong, 10 cot): Chua ma dinh danh bai bao (`id` o 2 dang co/khong co tien to URL), tieu de (`title`), lich su cac phien ban (`versions` dang JSON), ngay cap nhat (`update_date`), danh sach tac gia da tach (`authors_parsed` dang JSON), `doi`, `journal-ref`, `comments`, `report-no`, `license`.
- `data/raw/category.json` (~943 MB, 3.169.967 dong JSON Lines, 6 cot): Chua ma dinh danh bai bao chuan (`id` co tien to `https://arxiv.org/abs/`), tieu de, nguoi nop (`submitter`), `doi`, danh sach ma danh muc (`categories`), va chuoi tac gia (`authors`).
- `data/external/danh_muc_arxiv.csv` (176 dong, 3 cot): Bang tra cuu anh xa 176 ma danh muc arXiv (`ma_danh_muc`) sang ten tieng Anh day du (`ten_linh_vuc`) va 8 nhom linh vuc lon (`nhom_linh_vuc`).


## Cach chay

Dat hai tep du lieu tho (`day.csv`, `category.json`) vao `data/raw/` va bang tra cuu (`danh_muc_arxiv.csv`) vao `data/external/`, sau do chay cac lenh sau tu thu muc goc kho ma:

```bash
# 1. Tao va kich hoat moi truong ao (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# (Tren Linux/macOS: source .venv/bin/activate)

# 2. Cai dat phu thuoc dung phien ban da ghim
pip install -r requirements.txt

# 3. Chay toan bo bo kiem thu (khong can mang, khong can tep trong data/)
pytest -q

# 4. Chay toan bo quy trinh 4 giai doan
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml

# Hoac chay rieng tung giai doan theo thu tu:
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

## Cau truc thu muc

```text
nhom25_xu_huong_arxiv/
|-- README.md
|-- PHAN_CONG.md
|-- DUONG_DAN_KHO.txt
|-- requirements.txt
|-- cau_hinh.yaml
|-- chay.py
|-- .gitignore
|-- data/
|   |-- raw/                  # Du lieu goc, CHI DOC (day.csv, category.json)
|   |-- external/             # Bang tra cuu ngoai (danh_muc_arxiv.csv)
|   |-- interim/              # Du lieu trung gian sau hop nhat, sinh ra tu ma
|   `-- processed/            # Du lieu sach dung cho phan tich, sinh ra tu ma
|-- src/
|   `-- xu_huong_arxiv/
|       |-- __init__.py       # Xuat dung 6 ham cong khai theo muc 5.2
|       |-- cau_hinh.py       # Lop CauHinh doc va kiem tra cau_hinh.yaml
|       |-- lop_co_so.py      # He thong ngoai le rieng va lop truu tuong BoNapDuLieu
|       |-- nap.py            # Cac lop nap du lieu, hop nhat nguon va nap_du_lieu
|       |-- lam_sach.py       # Lop BoLamSachArxiv, ham lam_sach va thong_ke_lam_sach
|       |-- phan_tich.py      # Lop BoPhanTichXuHuong, ham tong_hop va tra_loi_cau_hoi
|       `-- bieu_do.py        # Lop BoVeBieuDo va ham ve_bieu_do
|-- tests/
|   |-- conftest.py
|   |-- du_lieu_mau/          # Cac tep mau nho duoi 100 KB cho kiem thu
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/                 # 5 bieu do PNG do phan giai 150 dpi
|   |-- bang/                 # 8 bang ket qua CSV
|   |-- tom_tat.json          # Tong hop so lieu chinh UTF-8 theo muc 5.4
|   `-- nhat_ky.log           # Nhat ky chay chi tiet bang logging
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md
```

## Danh sach lop

| Ten lop | Tep chua | Trach nhiem |
| --- | --- | --- |
| `LoiDuAnArxiv` | `src/xu_huong_arxiv/lop_co_so.py` | Lop ngoai le goc ke thua `Exception` cho moi loi chu dong phat ra trong chuong trinh. |
| `LoiCauHinhError` | `src/xu_huong_arxiv/lop_co_so.py` | Phat ra khi tep `cau_hinh.yaml` thieu khoa hoac co tham so ngoai mien hop le. |
| `ThieuCotError` | `src/xu_huong_arxiv/lop_co_so.py` | Phat ra khi bang du lieu thieu mot hoac nhieu cot bat buoc. |
| `LoiDinhDangDuLieuError` | `src/xu_huong_arxiv/lop_co_so.py` | Phat ra khi tep nguon khong ton tai, sai dinh dang hoac cot bat buoc toan gia tri thieu. |
| `LoiDuLieuRongError` | `src/xu_huong_arxiv/lop_co_so.py` | Phat ra khi bang du lieu rong khong the tiep tuc xu ly. |
| `BoNapDuLieu` | `src/xu_huong_arxiv/lop_co_so.py` | Lop truu tuong (`abc.ABC`) quy dinh giao dien `nap()` va `kiem_tra_luoc_do()` cho cac nguon du lieu. |
| `CauHinh` | `src/xu_huong_arxiv/cau_hinh.py` | Doc, kiem tra tinh hop le va cung cap moi duong dan, nguong, moc giai doan tu `cau_hinh.yaml`. |
| `BoNapCsv` | `src/xu_huong_arxiv/nap.py` | Lop con cua `BoNapDuLieu` doc tep CSV bao toan kieu chuoi cot `id` va kiem tra luoc do. |
| `BoNapJson` | `src/xu_huong_arxiv/nap.py` | Lop con cua `BoNapDuLieu` doc tep JSON Lines danh muc bai bao voi co che toi uu bo nho. |
| `BoNapDanhMuc` | `src/xu_huong_arxiv/nap.py` | Lop con cua `BoNapDuLieu` doc bang tra cuu danh muc arXiv va cung cap tra cuu qua `__len__`, `__getitem__`. |
| `BoHopNhatNguon` | `src/xu_huong_arxiv/nap.py` | Chua cac doi tuong `BoNapDuLieu` de doi chieu khoa khop, dem khoa mo coi va hop nhat hai nguon. |
| `BoLamSachArxiv` | `src/xu_huong_arxiv/lam_sach.py` | Lam sach du lieu arXiv, chuan hoa `id`, trich xuat thoi gian/tac gia/phien ban va thong ke khuyet tat. |
| `BoPhanTichXuHuong` | `src/xu_huong_arxiv/phan_tich.py` | Tong hop du lieu bang va tinh toan day du cac chi so tra loi 5 cau hoi phan tich. |
| `BoVeBieuDo` | `src/xu_huong_arxiv/bieu_do.py` | Chua doi tuong `BoPhanTichXuHuong` de ve va luu 5 bieu do PNG do phan giai 150 dpi. |
| `QuyTrinhPhanTich` | `chay.py` | Dieu phoi chay 4 giai doan tu dong lenh, ghi nhat ky `logging` va xuat `ket_qua/tom_tat.json`. |
