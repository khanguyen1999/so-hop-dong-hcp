# DESIGN.md: Lịch khám Tâm Anh

Trang này dùng chung hệ thiết kế với app Sổ hợp đồng HCP (`../index.html`). Là trang tra cứu riêng, không dùng logo hay nhận diện của bệnh viện.

## Trang trả lời câu hỏi gì
1. **Theo ngày**: ai đang khám, phòng nào, đến mấy giờ.
2. **Bác sĩ**: khi nào gặp được bác sĩ này.
3. **Đã ghim**: đi ngày nào gặp được nhiều bác sĩ cần gặp nhất.

## Màu
- Khung (nền, chữ, viền, màu nhấn xanh lá `#1e6b4c`): lấy đúng token của app HCP, có chế độ tối theo máy.
- Màu khoa: Nội Thận xanh dương, Nội tiết cam, Tim mạch đỏ hồng, Nội TQ xám xanh, Béo phì tím. Tránh xanh lá để không lẫn với màu nhấn.
- Màu khoa chỉ dùng cho thanh giờ khám và chấm khoa.

## Chữ
Be Vietnam Pro 400, 500, 600. Nhãn viết thường, không viết hoa toàn bộ.

## Quy ước hiển thị
- Thanh đặc: khám ở cơ sở đang chọn. Viền rỗng: khám ở cơ sở kia. Sọc chéo: phòng VIP.
- Ba vạch trong ô ngày, từ trên xuống: sáng, trưa, chiều và ngoài giờ.
- Vạch đứng đậm: giờ hiện tại.
- Bấm vào bác sĩ mở hồ sơ: ngăn dưới trên điện thoại, ngăn phải trên máy tính.

## Bố cục
- Điện thoại: thanh tab dưới. Từ 1000px: cột điều hướng bên trái, dải lịch 2 tuần.
- Khung bo 20px, nút 10–12px, không đổ bóng.

## Khi sửa trang
- `cap-nhat.py` cần giữ nguyên hai chỗ trong `index.html`: dòng `const RAW = {...};` và cụm “lấy lần gần nhất ngày d/m/yyyy” ở chân trang. Việc kiểm tra tự động hằng tuần đọc `#subRange` để biết trang đã có lịch mới.
- `sw.js` luôn lấy bản mới từ mạng trước, mất mạng mới dùng bản đã lưu.
