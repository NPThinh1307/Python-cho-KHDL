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

## Quyet dinh lam sach du lieu

| Khuyet tat gap phai | Cach xu ly | Ly do chon cach do |
| --- | --- | --- |
| Ma `id` khong dong nhat trong `day.csv` (1.939.005 dong thieu tien to `https://arxiv.org/abs/` sau khi ghep) | Them tien to chuan `https://arxiv.org/abs/` cho cac `id` chua co tien to truoc khi doi chieu trung lap va hop nhat. | Neu doi chieu trung lap truoc khi them tien to se bo sot toan bo ban ghi trung an; neu cat bo tien to tu `category.json` se khong dong nhat voi duong dan truy xuat truc tiep cua arXiv. |
| Ban ghi trung an sau chuan hoa `id` (145.657 dong trung trong tap hop nhat; 150.169 trong `day.csv`) | Sap xep on dinh theo `update_date` tang dan va giu ban ghi moi nhat (`keep="last"`). | Neu giu ban ghi dau tien hoac ngau nhien se mat thong tin cap nhat moi nhat (nhu `doi`, `journal-ref`, `versions` moi); neu khong loai se dem kep 5,3% so bai bao. |
| Khoa mo coi giua hai nguon (87.142 ID chi co trong `day.csv`; 407.109 ID chi co trong `category.json`) | Hop nhat bang `inner join` tren khoa `id` da chuan hoa tam va ghi nhat ky day du so khoa mo coi o ca hai phia. | Neu dung `outer join` se sinh hang tram nghin dong thieu hoan toan thoi gian cong bo hoac danh muc, lam lech chuoi thoi gian va ty trong nhom linh vuc. |
| Gia tri thieu o `doi` va `journal-ref` (3.807.653 o thieu trong tap hop nhat) | Khong xoa dong; chuyen thanh cac bien co nhi phan `co_doi`, `co_journal_ref`, `co_xuat_ban_chinh_thuc`. | Gia tri thieu o `doi`/`journal-ref` mang y nghia nghiep vu (bai preprint chua cong bo tap chi); neu xoa dong thieu se mat tren 60% kho du lieu va huy hoai cau hoi 5. |
| Truong `versions` va `authors_parsed` luu dang chuoi JSON long | Trich xuat `ngay_v1` (phien ban `v1`), `so_phien_ban`, va `so_tac_gia` sang kieu ngay/so nguyen; loai dong sai cu phap (0 dong loi tren tap that). | Dung `ngay_v1` thay vi `update_date` phan anh dung nam cong bo goc (1992--2026 thay vi bi don tu 2007); neu tinh trung binh tren `update_date` se lam sai lech xu huong lich su. |
| Ma danh muc cu va khoang trang trong `categories` (4.366 dong can chuan hoa) | Loai khoang trang thua, khu trung ma trong cung bai, tach `danh_muc_chinh` va anh xa toan bo 176 ma qua `danh_muc_arxiv.csv` ve 8 nhom linh vuc. | Cac ma cu nhu `alg-geom`, `cmp-lg`, `chao-dyn` neu khong anh xa ve nhom chuan se bi tach thanh nhom "Khac", gay dut gay chuoi thoi gian giai doan Truoc 2010. |

## Ket qua chinh

Toan bo so lieu duoi day duoc sinh ra tu 2.762.858 bai bao sach (hop nhat tu 2.908.515 dong khop trong 3.000.169 dong `day.csv` va 3.169.967 dong `category.json`), trung khop 100% voi `ket_qua/tom_tat.json`:

- **Cau hoi 1 -- Danh muc phat trien manh gan day (2022--2026)**:
  - Quy mo lon nhat: **`cs.LG` (Machine Learning)** voi **180.852 bai** (YoY **+17,88%**, CAGR **+17,18%/nam**), theo sau la **`cs.AI`** (**155.432 bai**, YoY **+29,75%**, CAGR **+41,02%/nam**), **`cs.CV`** (**132.063 bai**) va **`cs.CL`** (**84.368 bai**, CAGR **+31,95%/nam**).
  - Toc do tang truong kep CAGR cao nhat (dat nguong >= 500 bai gan day va >= 50 bai nam goc): **`cs.OS` (Operating Systems)** voi CAGR **+54,48%/nam** (YoY **+67,16%**), tiep theo la **`cs.AI`** (**+41,02%/nam**) va **`cs.SE`** (**+39,36%/nam**).
- **Cau hoi 2 -- Dich chuyen nhom linh vuc qua cac giai doan**:
  - Giai doan `Truoc 2010`: **Vat ly** chiem uu the tuyet doi **83,08%** (240.612 bai), trong khi **Khoa hoc May tinh** chi chiem **3,50%** (10.148 bai).
  - Giai doan `2020-nay`: **Khoa hoc May tinh** vuot len dan dau voi **40,35%** (589.826 bai, trung binh truot 3 nam dat 70.015,09 bai/nam), trong khi **Vat ly** giam ty trong xuong **33,00%** (482.395 bai) va **Toan hoc** dat **17,40%** (254.409 bai).
- **Cau hoi 3 -- Xu huong lien nganh va cap danh muc ket hop**:
  - Ty le bai bao lien nganh (>= 2 danh muc) tang lien tuc qua ca 4 giai doan: **33,00%** (`Truoc 2010`) -> **46,78%** (`2010-2014`) -> **46,98%** (`2015-2019`) -> **54,38%** (`2020-nay`); trung binh toan tap dat **49,40%**.
  - Cap danh muc dong xuat hien nhieu nhat: **`cs.AI + cs.LG`** voi **77.933 bai**, tiep theo la **`math-ph + math.MP`** (**76.560 bai**), **`cs.LG + stat.ML`** (**62.567 bai**) va **`cs.IT + math.IT`** (**52.371 bai**).
- **Cau hoi 4 -- Quy mo tac gia trung vi va so phien ban trung binh**:
  - Tac gia trung vi cao nhat: **Khoa hoc May tinh** (**4,0** tac gia/bai, TB 4,43) va **Ky thuat Dien & He thong** (**4,0**, TB 4,38); thap nhat la **Toan hoc** (**2,0**, TB 2,11), **Kinh te hoc** (**2,0**, TB 2,39) va **Tai chinh Dinh luong** (**2,0**, TB 2,51). **Vat ly** co trung vi **3,0** nhung trung binh len toi **6,72** do cac nhom thuc nghiem vat ly nang luong cao rat dong.
  - So phien ban trung binh cao nhat: **Kinh te hoc** (**1,91** phien ban/bai), **Thong ke** (**1,77**) va **Toan hoc** (**1,75**); thap nhat la **Ky thuat Dien & He thong** (**1,48**).
- **Cau hoi 5 -- Ty le xuat ban chinh thuc (DOI va journal-ref)**:
  - **Vat ly** dan dau vuot troi voi **67,67%** bai co DOI va **44,09%** co `journal-ref` (tong 69,78%), theo sau la **Sinh hoc Dinh luong** (32,77% DOI; 23,79% `journal-ref`).
  - **Khoa hoc May tinh** (14,28% DOI; 10,47% `journal-ref`) va **Kinh te hoc** (thap nhat: **12,68%** DOI; **9,06%** `journal-ref`) co ty le ghi nhan xuat ban chinh thuc tren arXiv thap nhat.

## Moi truong

- **Ngon ngu**: Python 3.14.7 (tuong thich Python >= 3.11)
- **He dieu hanh da chay thu**: Windows 11 (x86_64)
- **Thu vien chinh**: `pandas==3.1.2`, `numpy==2.5.5`, `matplotlib==3.11.2`, `PyYAML==6.0.4`, `pytest==9.2.0`
- **Thoi gian chay toan bo (`--giai-doan tat-ca`)**: ~216,5 giay (duoi nguong 5 phut tren tap du lieu that 2,5 GB)
- **Kiem thu (`pytest -q`)**: 24/24 ca kiem thu dat (100%), khong can mang va khong can tep trong `data/`
