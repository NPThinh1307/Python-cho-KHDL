# Phân tích xu hướng phát triển các lĩnh vực nghiên cứu khoa học trên dữ liệu arXiv

## Câu hỏi phân tích

Trên kho lưu trữ arXiv (giai đoạn 1992--2026), dự án trả lời đồng thời 5 câu hỏi phân tích định lượng:

1. **Tăng trưởng gần đây**: Những lĩnh vực/danh mục (`categories`) nào phát triển mạnh nhất giai đoạn gần đây (2022--2026) xét theo số lượng bài báo, tốc độ tăng trưởng năm (YoY %) và tốc độ tăng trưởng kép hằng năm (CAGR %)?
2. **Phát triển qua các giai đoạn**: Quy mô bài báo, tỷ trọng (%) và trung bình trượt 3 năm của mỗi nhóm lĩnh vực dịch chuyển như thế nào qua 4 giai đoạn (`Truoc 2010`, `2010-2014`, `2015-2019`, `2020-nay`)?
3. **Tính liên ngành**: Tỷ lệ bài báo liên ngành (gắn từ 2 mã `categories` trở lên) thay đổi ra sao qua từng giai đoạn và những cặp danh mục nào đồng xuất hiện nhiều nhất?
4. **Quy mô tác giả và tần suất cập nhật**: Trung vị số tác giả (`so_tac_gia` từ `authors_parsed`) và trung bình số phiên bản (`so_phien_ban` từ `versions`) khác nhau ra sao giữa các nhóm lĩnh vực?
5. **Xuất bản chính thức**: Tỷ lệ bài báo có mã định danh `DOI` (`co_doi`) và thông tin tạp chí `journal-ref` (`co_journal_ref`) chênh lệch ra sao giữa các nhóm lĩnh vực?

## Nguồn dữ liệu

Dự án hợp nhất hai nguồn dữ liệu thô độc lập qua khóa `id` và một bảng tra cứu danh mục chuẩn của arXiv (giấy phép CC0 1.0 Public Domain trên Kaggle arXiv Dataset, cho phép sử dụng cho mục đích học tập):

- `data/raw/day.csv` (~1.45 GB, 3.000.169 dòng, 10 cột): Chứa mã định danh bài báo (`id` ở 2 dạng có/không có tiền tố URL), tiêu đề (`title`), lịch sử các phiên bản (`versions` dạng JSON), ngày cập nhật (`update_date`), danh sách tác giả đã tách (`authors_parsed` dạng JSON), `doi`, `journal-ref`, `comments`, `report-no`, `license`.
- `data/raw/category.json` (~943 MB, 3.169.967 dòng JSON Lines, 6 cột): Chứa mã định danh bài báo chuẩn (`id` có tiền tố `https://arxiv.org/abs/`), tiêu đề, người nộp (`submitter`), `doi`, danh sách mã danh mục (`categories`), và chuỗi tác giả (`authors`).
- `data/external/danh_muc_arxiv.csv` (176 dòng, 3 cột): Bảng tra cứu ánh xạ 176 mã danh mục arXiv (`ma_danh_muc`) sang tên tiếng Anh đầy đủ (`ten_linh_vuc`) và 8 nhóm lĩnh vực lớn (`nhom_linh_vuc`).

## Cách chạy

Đặt hai tệp dữ liệu thô (`day.csv`, `category.json`) vào `data/raw/` và bảng tra cứu (`danh_muc_arxiv.csv`) vào `data/external/`, sau đó chạy các lệnh sau từ thư mục gốc kho mã:

```bash
# 1. Tạo và kích hoạt môi trường ảo (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# (Trên Linux/macOS: source .venv/bin/activate)

# 2. Cài đặt phụ thuộc đúng phiên bản đã ghim
pip install -r requirements.txt

# 3. Chạy toàn bộ bộ kiểm thử (không cần mạng, không cần tệp trong data/)
pytest -q

# 4. Chạy toàn bộ quy trình 4 giai đoạn
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml

# Hoặc chạy riêng từng giai đoạn theo thứ tự:
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

## Cấu trúc thư mục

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
|   |-- raw/                  # Dữ liệu gốc, CHỈ ĐỌC (day.csv, category.json)
|   |-- external/             # Bảng tra cứu ngoài (danh_muc_arxiv.csv)
|   |-- interim/              # Dữ liệu trung gian sau hợp nhất, sinh ra từ mã
|   `-- processed/            # Dữ liệu sạch dùng cho phân tích, sinh ra từ mã
|-- src/
|   `-- xu_huong_arxiv/
|       |-- __init__.py       # Xuất đúng 6 hàm công khai theo mục 5.2
|       |-- cau_hinh.py       # Lớp CauHinh đọc và kiểm tra cau_hinh.yaml
|       |-- lop_co_so.py      # Hệ thống ngoại lệ riêng và lớp trừu tượng BoNapDuLieu
|       |-- nap.py            # Các lớp nạp dữ liệu, hợp nhất nguồn và nap_du_lieu
|       |-- lam_sach.py       # Lớp BoLamSachArxiv, hàm lam_sach và thong_ke_lam_sach
|       |-- phan_tich.py      # Lớp BoPhanTichXuHuong, hàm tong_hop và tra_loi_cau_hoi
|       `-- bieu_do.py        # Lớp BoVeBieuDo và hàm ve_bieu_do
|-- tests/
|   |-- conftest.py
|   |-- du_lieu_mau/          # Các tệp mẫu nhỏ dưới 100 KB cho kiểm thử
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/                 # 5 biểu đồ PNG độ phân giải 150 dpi
|   |-- bang/                 # 8 bảng kết quả CSV
|   |-- tom_tat.json          # Tổng hợp số liệu chính UTF-8 theo mục 5.4
|   `-- nhat_ky.log           # Nhật ký chạy chi tiết bằng logging
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md
```

## Danh sách lớp

| Tên lớp | Tệp chứa | Trách nhiệm |
| --- | --- | --- |
| `LoiDuAnArxiv` | `src/xu_huong_arxiv/lop_co_so.py` | Lớp ngoại lệ gốc kế thừa `Exception` cho mọi lỗi chủ động phát ra trong chương trình. |
| `LoiCauHinhError` | `src/xu_huong_arxiv/lop_co_so.py` | Phát ra khi tệp `cau_hinh.yaml` thiếu khóa hoặc có tham số ngoài miền hợp lệ. |
| `ThieuCotError` | `src/xu_huong_arxiv/lop_co_so.py` | Phát ra khi bảng dữ liệu thiếu một hoặc nhiều cột bắt buộc. |
| `LoiDinhDangDuLieuError` | `src/xu_huong_arxiv/lop_co_so.py` | Phát ra khi tệp nguồn không tồn tại, sai định dạng hoặc cột bắt buộc toàn giá trị thiếu. |
| `LoiDuLieuRongError` | `src/xu_huong_arxiv/lop_co_so.py` | Phát ra khi bảng dữ liệu rỗng không thể tiếp tục xử lý. |
| `BoNapDuLieu` | `src/xu_huong_arxiv/lop_co_so.py` | Lớp trừu tượng (`abc.ABC`) quy định giao diện `nap()` và `kiem_tra_luoc_do()` cho các nguồn dữ liệu. |
| `CauHinh` | `src/xu_huong_arxiv/cau_hinh.py` | Đọc, kiểm tra tính hợp lệ và cung cấp mọi đường dẫn, ngưỡng, mốc giai đoạn từ `cau_hinh.yaml`. |
| `BoNapCsv` | `src/xu_huong_arxiv/nap.py` | Lớp con của `BoNapDuLieu` đọc tệp CSV bảo toàn kiểu chuỗi cột `id` và kiểm tra lược đồ. |
| `BoNapJson` | `src/xu_huong_arxiv/nap.py` | Lớp con của `BoNapDuLieu` đọc tệp JSON Lines danh mục bài báo với cơ chế tối ưu bộ nhớ. |
| `BoNapDanhMuc` | `src/xu_huong_arxiv/nap.py` | Lớp con của `BoNapDuLieu` đọc bảng tra cứu danh mục arXiv và cung cấp tra cứu qua `__len__`, `__getitem__`. |
| `BoHopNhatNguon` | `src/xu_huong_arxiv/nap.py` | Chứa các đối tượng `BoNapDuLieu` để đối chiếu khóa khớp, đếm khóa mồ côi và hợp nhất hai nguồn. |
| `BoLamSachArxiv` | `src/xu_huong_arxiv/lam_sach.py` | Làm sạch dữ liệu arXiv, chuẩn hóa `id`, trích xuất thời gian/tác giả/phiên bản và thống kê khuyết tật. |
| `BoPhanTichXuHuong` | `src/xu_huong_arxiv/phan_tich.py` | Tổng hợp dữ liệu bảng và tính toán đầy đủ các chỉ số trả lời 5 câu hỏi phân tích. |
| `BoVeBieuDo` | `src/xu_huong_arxiv/bieu_do.py` | Chứa đối tượng `BoPhanTichXuHuong` để vẽ và lưu 5 biểu đồ PNG độ phân giải 150 dpi. |
| `QuyTrinhPhanTich` | `chay.py` | Điều phối chạy 4 giai đoạn từ dòng lệnh, ghi nhật ký `logging` và xuất `ket_qua/tom_tat.json`. |

## Quyết định làm sạch dữ liệu

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| --- | --- | --- |
| Mã `id` không đồng nhất trong `day.csv` (1.939.005 dòng thiếu tiền tố `https://arxiv.org/abs/` sau khi ghép) | Thêm tiền tố chuẩn `https://arxiv.org/abs/` cho các `id` chưa có tiền tố trước khi đối chiếu trùng lặp và hợp nhất. | Nếu đối chiếu trùng lặp trước khi thêm tiền tố sẽ bỏ sót toàn bộ bản ghi trùng ẩn; nếu cắt bỏ tiền tố từ `category.json` sẽ không đồng nhất với đường dẫn truy xuất trực tiếp của arXiv. |
| Bản ghi trùng ẩn sau chuẩn hóa `id` (145.657 dòng trùng trong tập hợp nhất; 150.169 trong `day.csv`) | Sắp xếp ổn định theo `update_date` tăng dần và giữ bản ghi mới nhất (`keep="last"`). | Nếu giữ bản ghi đầu tiên hoặc ngẫu nhiên sẽ mất thông tin cập nhật mới nhất (như `doi`, `journal-ref`, `versions` mới); nếu không loại sẽ đếm kép 5,3% số bài báo. |
| Khóa mồ côi giữa hai nguồn (87.142 ID chỉ có trong `day.csv`; 407.109 ID chỉ có trong `category.json`) | Hợp nhất bằng `inner join` trên khóa `id` đã chuẩn hóa tạm và ghi nhật ký đầy đủ số khóa mồ côi ở cả hai phía. | Nếu dùng `outer join` sẽ sinh hàng trăm nghìn dòng thiếu hoàn toàn thời gian công bố hoặc danh mục, làm lệch chuỗi thời gian và tỷ trọng nhóm lĩnh vực. |
| Giá trị thiếu ở `doi` và `journal-ref` (3.807.653 ô thiếu trong tập hợp nhất) | Không xóa dòng; chuyển thành các biến cờ nhị phân `co_doi`, `co_journal_ref`, `co_xuat_ban_chinh_thuc`. | Giá trị thiếu ở `doi`/`journal-ref` mang ý nghĩa nghiệp vụ (bài preprint chưa công bố tạp chí); nếu xóa dòng thiếu sẽ mất trên 60% kho dữ liệu và hủy hoại câu hỏi 5. |
| Trường `versions` và `authors_parsed` lưu dạng chuỗi JSON lồng | Trích xuất `ngay_v1` (phiên bản `v1`), `so_phien_ban`, và `so_tac_gia` sang kiểu ngày/số nguyên; loại dòng sai cú pháp (0 dòng lỗi trên tập thật). | Dùng `ngay_v1` thay vì `update_date` phản ánh đúng năm công bố gốc (1992--2026 thay vì bị dồn từ 2007); nếu tính trung bình trên `update_date` sẽ làm sai lệch xu hướng lịch sử. |
| Mã danh mục cũ và khoảng trắng trong `categories` (4.366 dòng cần chuẩn hóa) | Loại khoảng trắng thừa, khử trùng mã trong cùng bài, tách `danh_muc_chinh` và ánh xạ toàn bộ 176 mã qua `danh_muc_arxiv.csv` về 8 nhóm lĩnh vực. | Các mã cũ như `alg-geom`, `cmp-lg`, `chao-dyn` nếu không ánh xạ về nhóm chuẩn sẽ bị tách thành nhóm "Khác", gây đứt gãy chuỗi thời gian giai đoạn Trước 2010. |

## Kết quả chính

Toàn bộ số liệu dưới đây được sinh ra từ 2.762.858 bài báo sạch (hợp nhất từ 2.908.515 dòng khớp trong 3.000.169 dòng `day.csv` và 3.169.967 dòng `category.json`), trùng khớp 100% với `ket_qua/tom_tat.json`:

- **Câu hỏi 1 -- Danh mục phát triển mạnh gần đây (2022--2026)**:
  - Quy mô lớn nhất: **`cs.LG` (Machine Learning)** với **180.852 bài** (YoY **+17,88%**, CAGR **+17,18%/năm**), theo sau là **`cs.AI`** (**155.432 bài**, YoY **+29,75%**, CAGR **+41,02%/năm**), **`cs.CV`** (**132.063 bài**) và **`cs.CL`** (**84.368 bài**, CAGR **+31,95%/năm**).
  - Tốc độ tăng trưởng kép CAGR cao nhất (đạt ngưỡng >= 500 bài gần đây và >= 50 bài năm gốc): **`cs.OS` (Operating Systems)** với CAGR **+54,48%/năm** (YoY **+67,16%**), tiếp theo là **`cs.AI`** (**+41,02%/năm**) và **`cs.SE`** (**+39,36%/năm**).
- **Câu hỏi 2 -- Dịch chuyển nhóm lĩnh vực qua các giai đoạn**:
  - Giai đoạn `Truoc 2010`: **Vật lý** chiếm ưu thế tuyệt đối **83,08%** (240.612 bài), trong khi **Khoa học Máy tính** chỉ chiếm **3,50%** (10.148 bài).
  - Giai đoạn `2020-nay`: **Khoa học Máy tính** vượt lên dẫn đầu với **40,35%** (589.826 bài, trung bình trượt 3 năm đạt 70.015,09 bài/năm), trong khi **Vật lý** giảm tỷ trọng xuống **33,00%** (482.395 bài) và **Toán học** đạt **17,40%** (254.409 bài).
- **Câu hỏi 3 -- Xu hướng liên ngành và cặp danh mục kết hợp**:
  - Tỷ lệ bài báo liên ngành (>= 2 danh mục) tăng liên tục qua cả 4 giai đoạn: **33,00%** (`Truoc 2010`) -> **46,78%** (`2010-2014`) -> **46,98%** (`2015-2019`) -> **54,38%** (`2020-nay`); trung bình toàn tập đạt **49,40%**.
  - Cặp danh mục đồng xuất hiện nhiều nhất: **`cs.AI + cs.LG`** với **77.933 bài**, tiếp theo là **`math-ph + math.MP`** (**76.560 bài**), **`cs.LG + stat.ML`** (**62.567 bài**) và **`cs.IT + math.IT`** (**52.371 bài**).
- **Câu hỏi 4 -- Quy mô tác giả trung vị và số phiên bản trung bình**:
  - Tác giả trung vị cao nhất: **Khoa học Máy tính** (**4,0** tác giả/bài, TB 4,43) và **Kỹ thuật Điện & Hệ thống** (**4,0**, TB 4,38); thấp nhất là **Toán học** (**2,0**, TB 2,11), **Kinh tế học** (**2,0**, TB 2,39) và **Tài chính Định lượng** (**2,0**, TB 2,51). **Vật lý** có trung vị **3,0** nhưng trung bình lên tới **6,72** do các nhóm thực nghiệm vật lý năng lượng cao rất đông.
  - Số phiên bản trung bình cao nhất: **Kinh tế học** (**1,91** phiên bản/bài), **Thống kê** (**1,77**) và **Toán học** (**1,75**); thấp nhất là **Kỹ thuật Điện & Hệ thống** (**1,48**).
- **Câu hỏi 5 -- Tỷ lệ xuất bản chính thức (DOI và journal-ref)**:
  - **Vật lý** dẫn đầu vượt trội với **67,67%** bài có DOI và **44,09%** có `journal-ref` (tổng 69,78%), theo sau là **Sinh học Định lượng** (32,77% DOI; 23,79% `journal-ref`).
  - **Khoa học Máy tính** (14,28% DOI; 10,47% `journal-ref`) và **Kinh tế học** (thấp nhất: **12,68%** DOI; **9,06%** `journal-ref`) có tỷ lệ ghi nhận xuất bản chính thức trên arXiv thấp nhất.

## Môi trường

- **Ngôn ngữ**: Python 3.14.7 (tương thích Python >= 3.11)
- **Hệ điều hành đã chạy thử**: Windows 11 (x86_64)
- **Thư viện chính**: `pandas==3.1.2`, `numpy==2.5.5`, `matplotlib==3.11.2`, `PyYAML==6.0.4`, `pytest==9.2.0`
- **Thời gian chạy toàn bộ (`--giai-doan tat-ca`)**: ~216,5 giây (dưới ngưỡng 5 phút trên tập dữ liệu thật 2,5 GB)
- **Kiểm thử (`pytest -q`)**: 24/24 ca kiểm thử đạt (100%), không cần mạng và không cần tệp trong `data/`
