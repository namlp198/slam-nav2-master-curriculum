# 8. Ma Trận Truy Vết (Traceability Matrix)

| Học phần / Mạch | Chuỗi Bài Lab Cấu thành | Dự án Tổng hợp | Cột mốc Đồ án | Được Kiểm chứng bởi các Bài Nghiệm thu Capstone |
|---|---|---|---|---|
| **M00** | `LAB-00-01` … `06` | `P01`, `P02` | `CM0` | Nền tảng cho toàn bộ (`TF2`, `URDF`, `MCAP`, động học) |
| **M01** | `LAB-01-01` … `07` | `P03`, `P04` (phần 1) | `CM1` | `CAP-001`, `CAP-013` |
| **M02** | `LAB-02-01` … `08` | `P04` (phần 2), `P05` | `CM2` | `CAP-001`, `CAP-006` (nền độ trôi LIO), `CAP-014` |
| **M03** | `LAB-03-01` … `09` | `P06`, `P07` | `CM3` | `CAP-003`, `CAP-008`, `CAP-015`, `CAP-P-xx-01` |
| **M04** | `LAB-04-01` … `09` | `P08`, `P09` (phần 1) | `CM4` | `CAP-002`, `CAP-004`, `CAP-005`, `CAP-006`, `CAP-007`, `CAP-013` |
| **M05** | `LAB-05-01` … `08` | `P09` (phần 2), `P10`, `P11` | `CM5` | `CAP-008`, `CAP-009`, `CAP-010`, `CAP-012`, `CAP-016`, `CAP-P-xx-01` |
| **M06** | `LAB-06-01` … `07` | `P12` | `CM6` | `CAP-011`, `CAP-014`, `CAP-017` |
| **M07** | `LAB-07-01` … `06` | `P13` | `CM7`, `CM8` | Kiểm chứng đa nền tảng + báo cáo tổng thể `CAP-001..017` |
| **T1 (An toàn)** | Tích hợp xuyên suốt M00–M07 | Nằm trong `P07, P09, P10, P12` | `CM0` … `CM8` | `CAP-006`, `CAP-008`, `CAP-009`, `CAP-014`, `CAP-015`, `CAP-016` |

Mọi yêu cầu kỹ thuật của đồ án trong thư mục `capstone/requirements/` phải được đánh mã định danh duy nhất (`REQ-SAF-001`, `REQ-LOC-004`, `REQ-NAV-002`) và liên kết hai chiều trong `capstone/traceability.md` tới bản thiết kế/ADR, gói mã nguồn thực thi và biên bản kết quả `CAP-xxx`.
