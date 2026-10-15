# Báo cáo Phân tích Toàn diện Dataset Ảnh (`data/food-101`)

> [!NOTE]
> Báo cáo chỉ thực hiện kiểm tra và thống kê tĩnh trên dataset. **Không có bất kỳ file ảnh nào bị chỉnh sửa hoặc xóa.**

---

## 1. Tổng quan Dataset

| Chỉ số | Giá trị | Ghi chú |
| :--- | :--- | :--- |
| **Tên dataset** | Food-101 (Phân loại 101 món ăn) | Cấu trúc phân chia `train` và `validation` |
| **Tổng số lượng ảnh** | **101,000** ảnh | Đầy đủ 100% so với dataset chuẩn |
| **Tổng dung lượng đĩa** | **~4.77 GB** (5,116,621,947 bytes) | Trung bình ~50.66 KB / ảnh |
| **Số lượng nhãn (Classes)** | **101 classes** | Danh mục món ăn tiêu chuẩn |
| **Tập Huấn luyện (`train`)** | **95,950** ảnh | 95.0% tổng dữ liệu |
| **Tập Kiểm thử (`validation`)** | **5,050** ảnh | 5.0% tổng dữ liệu |
| **Ảnh hỏng / lỗi giải mã** | **0** ảnh (0.0%) | Tất cả 101,000 ảnh mở và giải mã thành công |
| **Số nhóm ảnh trùng lặp** | **8 nhóm** (16 ảnh) | Phát hiện qua băm MD5 |

---

## 2. Thống kê Phân bố Lớp (Class Distribution)

Dataset có tính cân bằng tuyệt đối (**perfectly balanced**):
- **Tập `train`:** Mỗi class có chính xác **950 ảnh** (101 classes × 950 = 95,950 ảnh).
- **Tập `validation`:** Mỗi class có chính xác **50 ảnh** (101 classes × 50 = 5,050 ảnh).
- **Tổng cộng mỗi class:** **1,000 ảnh**.

```mermaid
pie title Phân chia tập dữ liệu (Dataset Splits)
    "Train (950 ảnh/lớp)" : 95950
    "Validation (50 ảnh/lớp)" : 5050
```

> [!TIP]
> Do dataset cân bằng hoàn hảo giữa tất cả 101 lớp, mô hình sẽ không gặp hiện tượng mất cân bằng lớp (class imbalance). Độ đo Accuracy hoàn toàn phù hợp để đánh giá kết quả phân loại cơ bản.

---

## 3. Định dạng File và Chế độ Màu (Formats & Color Modes)

### 3.1. Định dạng file (Format & Extension)
- **Phần mở rộng (Extension):** 100% file mang đuôi `.jpg` (101,000 / 101,000 file).
- **Định dạng thực tế (PIL format):** 100% là định dạng ảnh **JPEG chuẩn**. Không có file giả mạo định dạng (ví dụ như PNG hoặc GIF đổi đuôi thành .jpg).

### 3.2. Chế độ màu (Color Modes)
- **RGB (3 kênh màu):** **100,997 ảnh** (99.997%).
- **Grayscale (`L` - 1 kênh màu xám):** **3 ảnh** (0.003%).

> [!WARNING]
> Mặc dù 99.997% ảnh là RGB, nhưng có **3 ảnh chỉ có 1 kênh màu xám (Grayscale)**. Khi nạp dữ liệu bằng PyTorch/TensorFlow hoặc OpenCV, nếu không chỉ định `convert('RGB')` hoặc `cv2.IMREAD_COLOR`, 3 ảnh này sẽ có tensor dạng `(H, W, 1)` hoặc `(H, W)` thay vì `(H, W, 3)`, dễ gây lỗi mismatch kênh (channel dimensions error) khi gom batch.

---

## 4. Kích thước và Độ phân giải (Image Dimensions)

Tất cả các ảnh trong Food-101 đã qua tiền xử lý chuẩn hóa cạnh dài nhất không vượt quá 512px.

### 4.1. Thông số Kích thước

| Chiều | Nhỏ nhất (Min) | Lớn nhất (Max) | Trung bình (Mean) | Trung vị (Median) | Percentile 75% |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Chiều rộng (Width)** | 193 px | 512 px | **495.79 px** | **512 px** | 512 px |
| **Chiều cao (Height)** | 122 px | 512 px | **475.37 px** | **512 px** | 512 px |
| **Dung lượng (File size)** | 6.72 KB | 244.78 KB | **50.66 KB** | 46.73 KB | 59.98 KB |

### 4.2. Top 10 Độ phân giải phổ biến nhất

| Hạng | Độ phân giải (Width × Height) | Tỷ lệ khung hình | Số lượng ảnh | Tỷ lệ (%) |
| :---: | :---: | :---: | :---: | :---: |
| 1 | **512 × 512** | 1:1 (Vuông) | **62,206** | **61.59%** |
| 2 | **512 × 384** | 4:3 (Ngang) | **14,791** | **14.64%** |
| 3 | **384 × 512** | 3:4 (Dọc) | **6,518** | **6.45%** |
| 4 | **382 × 512** | ~3:4 (Dọc) | **2,879** | **2.85%** |
| 5 | **512 × 382** | ~4:3 (Ngang) | **2,512** | **2.49%** |
| 6 | **512 × 341** | 3:2 (Ngang) | **1,508** | **1.49%** |
| 7 | **512 × 306** | 5:3 (Ngang) | **1,031** | **1.02%** |
| 8 | **512 × 289** | 16:9 (Ngang) | **911** | **0.90%** |
| 9 | **512 × 288** | 16:9 (Ngang) | **890** | **0.88%** |
| 10 | **511 × 512** | ~1:1 | **543** | **0.54%** |

*(Top 10 độ phân giải này chiếm 92.86% toàn bộ dataset).*

---

## 5. Kiểm tra Ảnh Lỗi (Corrupted Images)

- **Số ảnh không thể đọc / lỗi cấu trúc header:** **0 ảnh**.
- Quá trình quét đã thực hiện kiểm tra `PIL.Image.open()` và `verify()` trên từng file trong toàn bộ 101,000 file.
- Không phát hiện file 0 byte, file hỏng định dạng hoặc bị cắt cụt (truncated stream).

---

## 6. Phân tích Ảnh Trùng Lặp (Duplicate Images)

Qua thuật toán băm nội dung byte (MD5 hash), phát hiện **8 nhóm ảnh trùng lặp tuyệt đối** (tổng cộng 16 file).

Các trường hợp được chia làm 3 loại:

```mermaid
graph TD
    Duplicates["8 Nhóm Trùng Lặp (16 file)"]
    Duplicates --> Intra["6 Nhóm: Trùng nội bộ lớp (Intra-class in Train)"]
    Duplicates --> Inter["1 Nhóm: Xung đột nhãn (Cross-class Collision)"]
    Duplicates --> Leak["1 Nhóm: Rò rỉ dữ liệu (Train - Val Leakage)"]
```

### 6.1. Rò rỉ dữ liệu Train - Validation & Sai nhãn (Mức độ: Nghiêm trọng)
Trường hợp này ảnh hưởng trực tiếp đến tính khách quan khi đánh giá mô hình:

> [!CAUTION]
> **Nhóm trùng lặp 4 (MD5: `529006edf79da6cca279b64b0764fa46`)**
> - File 1: [`data/food-101/train/omelette/2619753.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/omelette/2619753.jpg) (Nhãn: **omelette**)
> - File 2: [`data/food-101/validation/pancakes/2619752.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/validation/pancakes/2619752.jpg) (Nhãn: **pancakes**)
> 
> **Vấn đề:** 
> 1. **Data Leakage:** Cùng 1 ảnh xuất hiện ở cả tập Train và Validation.
> 2. **Label Conflict:** Tập Train gán nhãn là trứng ốp-lết (*omelette*), trong khi tập Validation lại gán nhãn là bánh kếp (*pancakes*). Nếu mô hình học theo Train, nó chắc chắn sẽ bị tính là đoán sai ở Validation!

### 6.2. Xung đột nhãn chéo giữa các Class trong tập Train (Mức độ: Cảnh báo)

> [!WARNING]
> **Nhóm trùng lặp 8 (MD5: `b21da6362b7150b329c80cc65c56d4a5`)**
> - File 1: [`data/food-101/train/prime_rib/76271.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/prime_rib/76271.jpg) (Nhãn: **prime_rib**)
> - File 2: [`data/food-101/train/steak/97656.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/steak/97656.jpg) (Nhãn: **steak**)
> 
> **Vấn đề:** Cùng một ảnh nhưng được gán vào 2 lớp khác nhau trong tập Train (`prime_rib` và `steak`), gây nhiễu cho hàm loss của mô hình.

### 6.3. Trùng lặp nội bộ cùng Class trong tập Train (Mức độ: Nhẹ)
Các cặp ảnh này giống nhau hoàn toàn nhưng nằm cùng một nhãn trong tập Train, chỉ làm dư thừa nhẹ 1 mẫu:
1. **Lớp `churros`:**
   - [`train/churros/2547960.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/churros/2547960.jpg)
   - [`train/churros/2617186.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/churros/2617186.jpg)
2. **Lớp `dumplings`:**
   - [`train/dumplings/167000.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/dumplings/167000.jpg)
   - [`train/dumplings/180290.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/dumplings/180290.jpg)
3. **Lớp `hamburger`:**
   - [`train/hamburger/3578279.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/hamburger/3578279.jpg)
   - [`train/hamburger/3783650.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/hamburger/3783650.jpg)
4. **Lớp `paella`:**
   - [`train/paella/2199939.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/paella/2199939.jpg)
   - [`train/paella/2199941.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/paella/2199941.jpg)
5. **Lớp `pho` (Cặp 1):**
   - [`train/pho/4787.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/pho/4787.jpg)
   - [`train/pho/51112.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/pho/51112.jpg)
6. **Lớp `pho` (Cặp 2):**
   - [`train/pho/51122.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/pho/51122.jpg)
   - [`train/pho/651427.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/train/pho/651427.jpg)

---

## 7. Khuyến nghị Tiền xử lý cho Huấn luyện Mô hình

1. **Chuẩn hóa chế độ màu (Color Mode Handling):**
   - Luôn sử dụng `.convert('RGB')` khi mở ảnh bằng PIL (hoặc `cv2.IMREAD_COLOR` với OpenCV) để tự động đưa 3 ảnh Grayscale về dạng 3 kênh, tránh lỗi batch tensor.
2. **Resize / Crop ảnh:**
   - Kích thước ảnh dao động từ 122px đến 512px (đa phần 512px). Khi đưa vào các mạng CNN hoặc Vision Transformer (ViT), cần áp dụng pipeline tiền xử lý: `Resize((256, 256))` kèm `RandomCrop((224, 224))` hoặc `Resize((224, 224))` trực tiếp.
3. **Xử lý ảnh rò rỉ và xung đột nhãn:**
   - Cần loại bỏ hoặc thay thế file rò rỉ [`data/food-101/validation/pancakes/2619752.jpg`](file:///c:/Users/hoang/OneDrive/Documents/01_University/02_N%C4%83m%20hai/HK1/Python-cho-KHDL/data/food-101/validation/pancakes/2619752.jpg) để tập validation phản ánh độ chính xác thực tế.
   - Kiểm tra và xử lý cặp nhãn xung đột giữa `prime_rib` và `steak`.
