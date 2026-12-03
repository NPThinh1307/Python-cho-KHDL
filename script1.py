"""Bai thuc hanh 2 - phan tu viet tai lop (muc A2, A3, A4).

Moi lan sua xong mot ham thi chay:   python tai_lop.py
roi doi chieu voi hop Moc kiem trong de.
"""

DONG_THO = [
    "  nguyen van an ; 24TTH ; 8.5 ",
    "TRAN THI BINH;24TTH;4",
    "le  van   chi ; 25KDL ; 9.25",
    "pham thu dung;25KDL;",
    "  hoang minh giang;24TTH; 7,5",
]


# ===================================================== A2 - nam ham nho

def tach_truong(dong):
    """Cat mot dong theo dau ; va bo khoang trang thua o TUNG manh.
    "  An ; 24TTH ; 8.5 "  ->  ["An", "24TTH", "8.5"]"""
    parts = dong.split(";")
    for i in range(len(parts)):
        parts[i] = parts[i].strip()
    return parts         # <-- CAN VIET LAI THAN HAM


def chuan_hoa_ten(ten):
    """Moi tu viet hoa chu dau, cac tu cach nhau dung mot dau cach.
    "  le  van   CHI "  ->  "Le Van Chi" """
    ten = ten.split()
    for i in range(len(ten)):
       ten[i] = ten[i].capitalize()
    return " ".join(ten)  # <-- CAN VIET LAI THAN HAM


def doc_diem(chuoi):
    """Doi chuoi diem sang so thuc. Chap nhan dau phay thap phan.
    "8.5" -> 8.5 ; "4" -> 4.0 ; "7,5" -> 7.5 ; "" -> None"""
    chuoi = chuoi.strip()
    if chuoi == "":
        return None
    chuoi = chuoi.replace(",", ".")
    return float(chuoi)  # <-- CAN VIET LAI THAN HAM


def dinh_dang_dong(ten, lop, diem):
    """Mot dong cua bang: ten canh trai 20 o, lop canh trai 7 o,
    diem canh phai 6 o voi 2 chu so le. diem la None thi in "--"."""
    if (diem == None):
        diem = '--'
    else:
        diem = f"{diem:.2f}"
    return f"{ten:<20} {lop:<7} {diem:>6}"         # <-- CAN VIET LAI THAN HAM


def chuan_hoa_bang(bang):
    """bang la list cac list [ten, lop, diem]. Tra ve bang MOI trong do
    ten da chuan hoa. Khong duoc sua bang ban dau."""
    bang_moi = []
    for ten, lop, diem in bang:
        ten = chuan_hoa_ten(ten)
        bang_moi.append([ten, lop, diem])
    return bang_moi       # <-- CAN VIET LAI THAN HAM


# ===================================================== A3 - ghep lai

def bao_cao(cac_dong):
    """Tra ve list cac dong cua bang diem, theo dung thu tu dau vao.
    Dong cuoi:  f"{'Trung binh':<27}{tb:>6.2f}"  voi tb la trung binh
    cua nhung nguoi CO diem. Khong duoc sua danh sach cac_dong."""
    res = []
    sum, cnt = 0, 0
    for dong in cac_dong:
        dong_da_tach = tach_truong(dong)
        ten = chuan_hoa_ten(dong_da_tach[0])
        lop = dong_da_tach[1]
        diem = doc_diem(dong_da_tach[2])
        res.append(dinh_dang_dong(ten, lop, diem))
        if diem is not None:
            sum += diem
            cnt += 1
    tb = sum /cnt
    print(f"{'Trung binh:': <29}{tb:>6.2f}")

    return res       # <-- CAN VIET LAI THAN HAM


# ===================================================== A4 - yeu cau them

def cao_thap_nhat(cac_dong):
    """Tra ve cap (ten nguoi cao nhat, ten nguoi thap nhat), ten da chuan
    hoa, chi xet nhung nguoi CO diem. Bang diem thi lay nguoi dung truoc.
    Khong ai co diem thi tra ve None."""
    # Buoc 1: ...      <-- GHI CAC BUOC TRUOC, ROI MOI VIET THAN HAM
    cao_nhat = 0
    thap_nhat = 10
    for dong in cac_dong:
        dong_da_tach = tach_truong(dong)
        diem = doc_diem(dong_da_tach[2])
        if diem is not None:
            if diem > cao_nhat:
                nguoi_cao_nhat = chuan_hoa_ten(dong_da_tach[0])
                cao_nhat = diem
            if diem < thap_nhat:
                nguoi_thap_nhat = chuan_hoa_ten(dong_da_tach[0])
                thap_nhat = diem
        if nguoi_cao_nhat is None or nguoi_thap_nhat is None:
            return None
    return (nguoi_cao_nhat, nguoi_thap_nhat)


if __name__ == "__main__":
    # print("--- A2")
    # print(tach_truong(DONG_THO[0]))
    # print(chuan_hoa_ten("  le  van   CHI "))
    # print(doc_diem("8.5"), doc_diem("4"), doc_diem("7,5"), doc_diem(""))
    # print("|" + dinh_dang_dong("Le Van Chi", "25KDL", 9.25) + "|")
    # print("|" + dinh_dang_dong("Pham Thu Dung", "25KDL", None) + "|")
    # bang = [["  le van CHI", "25KDL", 9.25], ["an", "24TTH", 8.5]]
    # bang_moi = chuan_hoa_bang(bang)
    # print(bang_moi)
    # print(bang)
    # print("--- A3")
    # for dong in bao_cao(DONG_THO):
    #     print(dong)
    # print(DONG_THO[0])
    print("--- A4")
    print(cao_thap_nhat(DONG_THO))
    print(cao_thap_nhat(["an;L1;", "binh;L1;"]))
