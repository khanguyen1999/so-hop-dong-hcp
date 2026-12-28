# DESIGN.md: Lịch khám Tâm Anh

Trang này dùng chung hệ thiết kế với app Sổ hợp đồng HCP (`../index.html`). Là trang tra cứu riêng, không dùng logo hay nhận diện của bệnh viện.

## Trang trả lời câu hỏi gì
1. **Tổng quan** (màn mở đầu): lúc này bệnh viện đông tới đâu, ai đang khám, hôm nay nên gặp ai lúc mấy giờ, lịch có gì khác thường.
2. **Theo ngày**: ai đang khám, phòng nào, đến mấy giờ.
3. **Bác sĩ**: khi nào gặp được bác sĩ này.
4. **Đã ghim**: vòng đi và lịch của các bác sĩ cần gặp.

## Màu
- Khung (nền, chữ, viền, màu nhấn xanh lá `#1e6b4c`): lấy đúng token của app HCP, có chế độ tối theo máy.
- Màu khoa: Nội Thận xanh dương, Nội tiết cam, Tim mạch đỏ hồng, Nội TQ xám xanh, Béo phì tím. Tránh xanh lá để không lẫn với màu nhấn.
- Nền xanh đậm chỉ dành cho ngày đang chọn, tab đang mở và nút chính. Bộ lọc đang chọn dùng nền xanh nhạt.
- Màu khoa chỉ dùng cho thanh giờ khám và chấm khoa.

## Chữ
Be Vietnam Pro 400, 500, 600. Chỉ 5 cỡ: 11 nhãn trục, 12 thông tin phụ, 13 nút và nội dung phụ, 14 tên bác sĩ và tên khoa, 18 tiêu đề. Riêng ô tìm kiếm trên điện thoại để 16 vì iPhone tự phóng to màn hình khi ô nhập nhỏ hơn 16. Nhãn viết thường, không viết hoa toàn bộ. Khoảng cách theo bội số 4.

## Quy ước hiển thị
- Thanh đặc: khám ở cơ sở đang chọn. Viền rỗng: khám ở cơ sở kia.
- Khám VIP: hình thoi vàng, dùng chung một ký hiệu ở nhãn cạnh tên phòng, đầu thanh giờ và góc ô ngày. Khám thường không có ký hiệu.
- Chấm xanh trước tên: đang khám. Chữ mờ: hết ca.
- Nhãn ngày, nhãn giờ chỉ ghi một lần ở đầu mỗi khung, không lặp ở từng dòng.
- Ba vạch trong ô ngày, từ trên xuống: sáng, trưa, chiều và ngoài giờ.
- Vạch đứng đậm: giờ hiện tại.
- Bấm vào bác sĩ mở hồ sơ: ngăn dưới trên điện thoại, ngăn phải trên máy tính.

## Tổng quan
- Khoảnh khắc chính là biểu đồ nhịp khám: mỗi vạch là một bác sĩ, xếp chồng theo khoa, chiều cao tại một giờ đúng bằng số bác sĩ khám giờ đó. Kéo để đổi giờ. Màu và độ chi tiết dồn vào đây, các khối khác giữ yên tĩnh. Con số lớn được phép 48px.
- **Vòng đi**: giờ gặp được là lúc nghỉ giữa hai ca hoặc 30 phút sau khi hết ca, mỗi người 20 phút, ghép sao cho gặp được nhiều người nhất.
- **Lịch khác thường lệ**: so với 4 ngày cùng thứ gần nhất, bỏ Chủ nhật, ngày lễ và ngày thiếu lịch. Không báo đổi phòng vì phòng luân phiên thường xuyên.
- Không làm: điểm dễ gặp tính bằng phần trăm, gợi ý phòng gần nhau (dữ liệu không có tầng, khu, số bệnh nhân).

## Bố cục
- Điện thoại: thanh tab dưới. Từ 1000px: cột điều hướng bên trái, dải lịch 2 tuần.
- Khung bo 16px, nút 8px, không đổ bóng. Mỗi bác sĩ một dòng khoảng 72px trên điện thoại, 56px trên máy tính.

## Khi sửa trang
- `cap-nhat.py` cần giữ nguyên hai chỗ trong `index.html`: dòng `const RAW = {...};` và cụm “lấy lần gần nhất ngày d/m/yyyy” ở chân trang. Việc kiểm tra tự động hằng tuần đọc `#subRange` để biết trang đã có lịch mới.
- `sw.js` lấy bản mới từ mạng trước; mạng chậm quá 3 giây hoặc mất mạng thì mở bản đã lưu.
- Dữ liệu người dùng chỉ lưu trên máy (localStorage): `ta-lich-pins` ghim, `ta-lich-met` ngày đã gặp, `ta-lich-ui` bộ lọc.
