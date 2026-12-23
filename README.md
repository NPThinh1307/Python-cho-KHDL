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

