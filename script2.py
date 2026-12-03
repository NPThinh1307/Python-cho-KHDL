# dong = " Nguyen Van An ; 24TTH "
# for  ky_tu in dong.split(';'):
#     print(ky_tu.strip())

# print(dong)

# print(list(range(5)))

# def tong(*cac_so):
#     print(cac_so)
#     kq = 0
#     for s in cac_so:
#         kq += s
#     return kq

# def ghi_log(muc, **thong_tin):
#     print(muc, thong_tin)
# ghi_log("LOI", dong=42, tep="diem.csv")

# # print(tong(1, 2, 3))
# print(tong(1, 2, 3)) # 6 cac_so la tuple (1, 2, 3)
# print(tong()) # 0 cac_so la tuple rong ()
# print(tong([4, 5, 6])) # 15 dau * trai danh sach thanh doi so vi tri


# s = "abc"
# truoc = id(s)
# s += "d"
# print(truoc, id(s))

a = [1, 2]
b = a
b.append(3)
print(a)