# Quyết định: Chuẩn trực quan hóa, liên hệ thực tế và đồng bộ v1.2 cho 55 bài học SLAM & Nav2

- **Ngày:** 2026-12-19
- **Trạng thái:** Đã duyệt

## 1. Bối cảnh
Rà soát ban đầu cho thấy 10/55 bài (M06–M07) còn là khung trống, M04–M05 mỏng và thiếu YAML/C++, chỉ duy nhất M00 có hình SVG (6 hình), 0/55 bài nhắc `Mode H`/`Mode S` theo `CURRICULUM.md` v1.2, và chưa tận dụng khả năng render LaTeX MathML + Mermaid đã có sẵn trong `tools/export_docs.py`.

## 2. Quyết định
- **Phong cách biên soạn:** Tham chiếu trực tiếp `cheatsheets/truc-quan` — mở đầu bằng tình huống kỹ thuật thực tế, ưu tiên ví dụ số, công thức LaTeX (`$...$`/`$$...$$`), sơ đồ hệ thống Mermaid ở Mục 5, và hình vẽ SVG sinh bằng `tools/svgplot.py` lưu trong `<module>/assets/make_figures.py`.
- **Đồng bộ v1.2:** Mọi bài học (55/55) đều có khối ghi chú **Chế độ Thực thi (`Mode H` vs. `Mode S`) & Mạch xuyên suốt (`T1–T4`)** trong Mục 7, và chuẩn hóa ROS 2 Jazzy + `TwistStamped`.
- **Đáp án gợi ý Mục 10:** Dùng thẻ `<details>` gấp gọn cho các bài nâng cấp mới (M04–M07 và `templates/lesson-template.md`) để người tự học tự giải trước khi đối chiếu.

## 3. Hệ quả & Việc cần tuân thủ tiếp theo
- Khi sửa nội dung `.md` hoặc hình SVG, chạy lại `.venv\Scripts\python.exe tools\export_docs.py slam` từ thư mục gốc `curriculum` để cập nhật đồng bộ `export/{lessons,labs}/*.{html,pdf}`.
