# Chính sách chất lượng GNSS — <robot>

> Thay mọi `<TBD>` bằng giá trị đo được. Xem CURRICULUM.md, mục 4.5.

| Trạng thái | Điều kiện vào | Hành vi fusion | Hành vi điều hướng |
|---|---|---|---|
| G0 Tốt | RTK Fixed, tuổi hiệu chỉnh < `<TBD>` s, σ < `<TBD>` m | | |
| G1 Suy giảm | RTK Float hoặc σ trong [`<TBD>`, `<TBD>`] m | | |
| G2 Kém | DGPS/standalone hoặc tuổi hiệu chỉnh > `<TBD>` s | | |
| G3 Mất | Không fix hoặc bị gating > `<TBD>` s | | |

## Ngân sách trôi

- Độ trôi odometry cục bộ đo được: `<TBD>` % (trên 100 m), dataset: `<TBD>`
- Dung sai ngang của tuyến: `<TBD>` m
- **Ngân sách trôi** = `<TBD>` m hoặc `<TBD>` s (ghi cách suy ra)

## Xử lý nhảy `map → odom` khi GNSS trở lại

- Chiến lược: _áp dụng ngay / làm mượt / chỉ khi đứng yên_
- Phản ứng của planner và controller: _…_
