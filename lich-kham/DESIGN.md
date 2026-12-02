# DESIGN.md — Lịch khám Tâm Anh

Hệ thiết kế cho trang `lich-kham/`, lấy theo phong cách website tamanhhospital.vn. Trang là công cụ tra cứu riêng, không phải trang của bệnh viện: không dùng logo, ảnh hay tên miền của Tâm Anh, và chân trang ghi rõ điều đó.

## Nguồn và cách lấy

- Trang tham khảo: https://tamanhhospital.vn/ và https://tamanhhospital.vn/chuyen-gia/, lấy ngày 02/12/2026.
- Màu, font, bo góc, bóng đổ: đọc từ stylesheet của trang (`/wp-content/themes/wg/css/style.css?v=1.4.9`) và dữ liệu branding do Firecrawl trích.
- Chưa xem được ảnh chụp màn hình (đường tải ảnh bị chặn từ máy dựng), nên bố cục dưới đây suy ra từ CSS và cấu trúc HTML, không phải từ pixel.

## Màu

| Token | Giá trị | Vai trò trên web gốc | Bằng chứng |
|---|---|---|---|
| `--brand` | `#102E9E` | Xanh navy: thanh menu chính, tiêu đề H2, nút đang chọn | `.divmain_menu`, `.cl_h2`, `.item_check button.active` |
| `--head` | `#1691E2` | Xanh dương sáng: thanh tiêu đề trên điện thoại, khối đặt lịch, nút "Xem thêm", mục breadcrumb hiện tại | `.bg_head`, `.div_booking`, `.div_more a` |
| `--section` | `#F0F2F1` | Nền xám của các section, breadcrumb | `.bg_section`, `.div_breadcrumb` |
| `--text` | `#686868` | Chữ thân bài | `body{color:#686868}` |
| `--text-strong` | `#373535` | Chữ đậm, tiêu đề phụ | xuất hiện 6 lần trong CSS |
| `--line` | `#E9E9E9` | Viền, đường kẻ | xuất hiện trong CSS |

Màu khoa (Nội Thận, Nội tiết, Tim mạch, Nội TQ, Béo phì) là bảng màu riêng của trang, đã kiểm tra phân biệt được với người mù màu; không lấy từ web gốc. Web gốc chỉ có giao diện sáng nên trang cũng chỉ dùng giao diện sáng.

## Chữ

- Thân bài: `HelveticaNeue` 15px (web gốc tự host font này). Trang dùng chuỗi `"Helvetica Neue", Helvetica, Arial, sans-serif`, nên trên Android sẽ ra Arial/Roboto. Đây là chỗ gần đúng, không giống hệt.
- Tiêu đề: web gốc dùng `HelveticaNeue-Bold`, line-height 1.3.
- Số và tiêu đề lớn: `Barlow` 500–700 (web gốc có tải Barlow từ Google Fonts cho một số khối).
- Cỡ chữ hay gặp trong CSS: 12, 13, 14, 15, 16, 18, 20, 24px.

## Hình khối

- Bo góc: thẻ 10px (phổ biến nhất), nút dạng viên thuốc 20–30px, ảnh tròn 50%.
- Bóng: `0 2px 8px rgba(99,99,99,.2)` cho thẻ nổi; `0 1px 3px #ccc` cho mục nhỏ.
- Nút chính trên web gốc: nền `#1691E2`, chữ trắng.

## Áp dụng vào trang lịch khám

- Thanh đầu trang nền navy, chữ trắng: tên trang, ô tìm bác sĩ, chọn cơ sở, chọn chế độ xem.
- Nền trang xám `#F0F2F1`, nội dung đặt trong thẻ trắng bo 10px có bóng nhẹ.
- Trạng thái đang chọn (khoa, ngày, tháng): nền navy. Hôm nay: viền xanh `#1691E2`.
- Tiêu đề nhóm khoa: chữ hoa màu navy, gạch chân ngắn xanh `#1691E2` (giống `.line_head`).
- Chip, nút chọn: bo 20px.

## Chưa xác định

- Khoảng cách chính xác giữa các khối, hiệu ứng hover và bố cục di động của web gốc: chưa đối chiếu bằng ảnh.
- Font HelveticaNeue gốc không tải được từ ngoài, nên chữ trên Android sẽ khác web gốc.
