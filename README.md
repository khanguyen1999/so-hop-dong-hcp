# Sổ hợp đồng HCP

App web một trang để làm hợp đồng Speaker Agreement và file Yêu cầu thanh toán HCP.


## Đọc agenda có bảng đang lọc (29/12/2026)
- Nhập agenda / Excel: file có bảng đang bật bộ lọc (vd sheet ẩn New Rate Masters) trước đây báo lỗi `filterButton`, giờ đọc bình thường (`openXlsx`).
- Nhập agenda kèm FMV: lấy tên sự kiện, sản phẩm, phí đề xuất và tier từng BS từ sheet FMV (`agReadFmv`); FMV khác ngày agenda thì không lấy và báo.

## Lịch, Zalo, theo dõi BS (27/12/2026)
- Cài đặt → Lịch hạn chót: link .ics đăng ký cho Google Calendar / Lịch iPhone, tự cập nhật sau mỗi lần lưu; đổi link / tắt được.
- Nhắn Zalo: mẫu mời speaker, nhắc ký HĐ, nhắc lịch, xin thông tin, báo đã thanh toán.
- Hồ sơ BS: thẻ Năm (số lần / giới hạn, tổng phí). Sự kiện: chế độ Lịch tháng.

## Hiệu ứng + tiện ích chung từ app FC (27/12/2026)
- Chuyển trang bằng menu mượt (View Transitions), số ở Tổng quan đếm lên, nút nhún khi bấm; điện thoại: thanh đầu và thanh tab đáy kính mờ. Máy bật "giảm chuyển động" thì tắt hết.
- Tổng quan: biểu đồ Chi trả 6 tháng (Đã chi / Đã gửi admin), vẽ dần, chạm điểm để xem số.
- Mở lần đầu trên máy mới (đã đăng nhập): màn hình chờ có thanh tiến độ; quá 8 giây báo mạng chậm, quá 20 giây có nút Tải lại. Đang đồng bộ: vạch mỏng chạy trên đầu trang.
- Màn hình lỗi khi vẽ: báo lỗi + nút Tải lại / Về Tổng quan, không trắng trang.
- Lưu lên tài khoản lỗi: dải đỏ + nút Thử lại, tự thử lại mỗi 30 giây và khi có mạng.
- Đồng bộ tức thì giữa các máy: máy vừa lưu báo qua Supabase Realtime Broadcast (kênh `hcp-sync-<user id>`, chỉ gửi mốc giờ, không gửi dữ liệu); máy kia tự tải bản mới khi không đang gõ / mở hộp thoại.
- Sao lưu tự động mỗi đêm 23:30 (pg_cron `hcp-nightly-backup`, bảng `app_state_backup`, giữ 30 ngày, chỉ chụp khi có thay đổi). Cài đặt → Sao lưu tự động: xem và khôi phục.
- `sw.js`: mở được khi mất mạng (trang app lấy mạng trước, thư viện / font lưu lại).

```sql
create extension if not exists pg_cron;
create table public.app_state_backup (id bigint generated always as identity primary key, user_id uuid not null references auth.users(id) on delete cascade, data jsonb not null, state_at timestamptz, created_at timestamptz not null default now());
alter table public.app_state_backup enable row level security;
create policy "own backups read" on public.app_state_backup for select to authenticated using (user_id = auth.uid());
-- hàm public.backup_app_state() (security definer) + select cron.schedule('hcp-nightly-backup', '30 16 * * *', 'select public.backup_app_state()');
```

## Trợ lý event (20/12/2026)
- Trang sự kiện có **hành trình theo chặng** (kế hoạch → duyệt → hợp đồng → ngày diễn ra → đóng sự kiện → thanh toán), mỗi chặng 1 checklist; việc app tự biết thì tự đánh dấu.
- Form sự kiện thêm loại hoạt động, bữa ăn, ngân sách bữa ăn, "2 GM", hybrid, Business Discussion, Tài trợ bệnh viện; app kiểm tra qui định ngay khi nhập.
- Phiếu nhập hệ thống (bấm từng ô để copy), hạn chót từng việc (tự nhắc trên Tổng quan, thêm vào Google Calendar hoặc tải file .ics), email soạn sẵn, kế hoạch tháng (.xlsx), file thông tin tài trợ (.xlsx), hồ sơ chi phí bữa ăn 1 PDF.
- **Qui định nội bộ không nằm trong code.** Hạn mức, hạn chót, câu chữ checklist, mẫu email, thông tin xuất hóa đơn… nằm trong 1 file qui định (.json) lưu ở Supabase (`shared_config`, id `rules`). Chỉ email trong bảng `app_team` (và admin) đọc được qui định và mẫu Agenda / FMV. Chưa có qui định thì phần trợ lý chỉ hiện lời nhắc đăng nhập.
- Admin: Cài đặt → **Qui định & team**: nạp / tải file qui định, thêm / bỏ email trong team.

## Ghép PDF (17/12/2026)
- Menu "Ghép PDF" (hoặc mở thẳng `#ghep-pdf`): chọn, dán hoặc kéo thả nhiều PDF / ảnh, đổi thứ tự bằng nút ☰, chọn trang cần lấy (`1-3, 5`; `3-1` = đảo ngược), đặt tên rồi tải về 1 file. Khổ trang mặc định: mọi trang về A4 dọc, nội dung phóng / thu cho vừa (kể cả chữ ký dạng chú thích); có lựa chọn để trang ngang nằm ngang hoặc giữ khổ gốc.
- Chạy trên máy (pdf-lib, pdf.js), không gửi file đi đâu; file giữ chung kho IndexedDB với Accrual, 14 ngày, đăng xuất là xoá.

## Accrual cuối năm (17/12/2026)
- Thanh toán → "Accrual cuối năm" (hoặc mở thẳng `#accrual`): dán các dòng Speaker Fees của mình từ Google Sheet, up hợp đồng và trang Veeva, tải PDF đã ghép, đặt tên `STT - Tên MR - dd.mm.yyyy Tên HCP.pdf`.
- Loại 1 (ký đủ 2 bên): chỉ hợp đồng. Loại 2 (chưa ký đủ): hợp đồng, rồi Event Detail, Description mở rộng (nếu có), Event Speaker, Expense Lines. Chọn / dán / kéo thả nhiều ảnh Veeva cùng lúc: app đọc chữ trên máy, tự nhận loại trang và event, trang không chắc thì hỏi. Veeva up 1 lần cho mọi BS cùng event.
- Giao diện chia 2 thẻ theo loại, mỗi loại có các bước riêng; dòng có thể phải xoá (gửi hồ sơ trước 20/11) nằm ở khung kiểm tra trên cùng. Tải xong được đánh dấu "Đã tải"; STT hay tên đổi thì app nhắc tải lại.
- Up hợp đồng xong, app đọc ngay trên máy: tên BS, ngày sự kiện có khớp danh sách không, từng ô ký (2 Bayer + BS) đã có nét mực chưa; gợi ý chuyển loại, có nút xem trang ký để kiểm bằng mắt. Chỉ là gợi ý, không tự chuyển loại, không chặn tải.
- File up lên giữ trên máy đang dùng (IndexedDB, 14 ngày), không gửi đi đâu; đăng xuất hoặc xoá toàn bộ dữ liệu là xoá luôn file. Danh sách dòng lưu cùng dữ liệu tài khoản (`state.accrual`).

## Phôi hợp đồng khoá (09/12/2026)
- Phôi chuẩn = hợp đồng hệ thống Bayer xuất (20261211, Dr. Hoài Vy), chỉ đổi khối thông tin Bayer sang tiếng Việt; các ô BS / sự kiện thay bằng {{...}}. Ngày và phí ghi đúng kiểu hệ thống: tháng.ngày.năm ({{ngay_su_kien_ht}}, {{ngay_hieu_luc_ht}}), 6,000,000.00 ({{phi_ht}}).
- Mỗi lần xuất, app so hợp đồng với phôi: mọi phần ngoài thân (chân trang, kiểu chữ, đánh số…) phải giống hệt, thân hợp đồng chỉ khác ở các ô {{...}}; phôi phải đúng mã SHA-256 lúc tải lên. Sai là chặn xuất.

## Nhập agenda có sẵn (06/12/2026)
- Sự kiện & HĐ → "Nhập agenda" (hoặc Nhập Excel ở trang Bác sĩ, app tự nhận ra file agenda): đọc ngày, giờ, địa điểm, nhà hàng, tham dự, chương trình, người trình bày.
- BS trùng tên với hồ sơ của bạn được tick sẵn và tạo hợp đồng (vai trò, chủ đề, thời lượng theo agenda; phí theo phí thường engage). BS không tick = "BS team khác": chỉ ghi trong agenda / GM report, không làm hợp đồng; sau này bấm "BS của tôi" để chuyển.
- Nhập lại cùng file / cùng ngày + cùng BS thì cập nhật sự kiện cũ. Xuất agenda giữ nguyên chương trình và dòng tham dự của file gốc.
- File gốc chưa có FMV mà có BS của bạn nhận phí: nút "Ghi nhận + Agenda & FMV" tải ngay bản agenda kèm FMV checklist (bước Agenda & FMV trên trang sự kiện vẫn mở cho tới khi xuất).

## Cắt bớt (24/11/2026)
- Bỏ dòng mô tả dưới tiêu đề trang; điện thoại không lặp tiêu đề (thanh trên đã có).
- Tổng quan chỉ còn "Việc cần làm" (bỏ 5 ô số liệu và bảng thù lao năm: tổng năm từng BS xem ở trang Bác sĩ, tô đỏ khi gần trần).
- Form sự kiện: đã chọn hình thức thì 3 ô hình thức thu thành 1 dòng "GM with … · Đổi"; sửa sự kiện cũ không hiện "Điền nhanh".
- Trang sự kiện: bỏ thành phố, UDA/SIO, người ký, bước "Diễn ra" (đã có ngày ở đầu trang).
- Bác sĩ: bỏ cột CCCD, ngân hàng (cột Hồ sơ đã báo thiếu gì); Nhập / Xuất gom vào 1 nút; Cài đặt bỏ các nút nhập/xuất trùng.
- Danh sách sự kiện, bác sĩ trên điện thoại thành thẻ gọn không nhãn cột. Cài đặt: bảng sản phẩm thu gọn.

## Giao diện gọn (23/11/2026)
- Tổng quan: việc cần làm gộp theo từng sự kiện (1 dòng/sự kiện, các việc còn thiếu là nhãn màu, 1 nút cho việc cần làm trước). Thẻ "Bắt đầu" chỉ hiện khi chưa có BS.
- Trang sự kiện: thanh 6 bước HĐ → Veeva → Agenda → Diễn ra → GM report → Thanh toán, mỗi bước có nút riêng, bước cần làm tiếp được làm nổi. GM report đã xuất thì thu gọn.
- Form sự kiện: chọn hình thức trước. With moderator: tab 1 Bác sĩ (bắt buộc ≥1 BS) → tab 2 Sự kiện & Agenda. With / without presentation: không có BS, 1 trang Sự kiện & Agenda, không có nút xuất HĐ; đổi sang hình thức này khi đang có BS thì app báo và bỏ BS khi lưu.
- Có nhà hàng / nơi mua hàng → agenda luôn có mục "Kết thúc chương trình & Dùng tea-break" (kể cả agenda sửa tay).
- Tự điền (ô nền xanh): tên sự kiện theo kiểu "yyyymmdd - HCM Hospital - BV … - Khoa …" (nhiều BV → XMeeting), sản phẩm, giờ bắt đầu, thành phần tham dự, số NVYT, chủ đề, nhà hàng lấy từ BS và sự kiện trước. Sửa tay thì app không ghi đè.
- Cài đặt có mục lục nhanh ở đầu trang.

## GM report (23/11/2026)
- Sự kiện qua ngày → trang sự kiện có khung **GM report**, Tổng quan nhắc "chưa có GM report" (60 ngày gần nhất, có nút Bỏ qua).
- GM with moderator: tự chọn 1 câu hỏi điều phối viên + 2 câu hỏi NVYT từ bộ câu hỏi theo sản phẩm (Adalat, Xarelto, Firialta), hợp chủ đề, tránh trùng 3 report gần nhất. Sửa tay, "Đổi bộ câu khác", hoặc "Tạo câu hỏi riêng bằng AI" (mở Claude với lời nhắc soạn sẵn) rồi "Dán kết quả AI".
- With / without presentation: điền thông tin + 3 dòng đánh giá.
- Xuất file `yymmdd - GM Report ….xlsx` từ mẫu Agenda GM, chỉ hiện sheet report; tìm ô theo nhãn cột A nên chạy được cả mẫu cũ và mẫu gọn. Xuất xong event được đánh dấu đã đóng.
- Bộ câu hỏi: `REPORT_BANK` trong index.html.

## Agenda & FMV (23/11/2026)
- Tạo sự kiện → phần **Agenda & FMV** trong form: chọn hình thức (GM with moderator · with presentation · without presentation), giờ bắt đầu, số NVYT, thành phần tham dự. Agenda tự tạo theo danh sách BS (khai mạc, từng bài, thảo luận, tổng kết), sửa tay được.
- Có BS nhận phí → xuất **Agenda & FMV Checklist V9.1 (.xlsm)**: điền agenda + FMV (requestor, brand, loại hoạt động RTM / Hospital meeting, BS, vai trò, phân loại, tier, số lần trong năm, phí). Giữ nguyên macro, công thức FMV, danh sách chọn.
- Không có phí / TDV báo bài / không trình bày → xuất **Agenda GM (.xlsx)**: chỉ hiện sheet agenda của hình thức đó.
- Thông tin không tự đoán được thì hỏi trước khi xuất. Gợi ý các giá trị đã dùng và nút "Điền nhanh giống sự kiện trước".
- File mẫu lưu ở Supabase (bảng `shared_config`, id `tpl-agenda`), chỉ người đăng nhập đọc được; admin tải lên ở Cài đặt. Không đưa file mẫu lên GitHub.

## Giao diện điện thoại (22/11/2026)
- Thanh tab dưới đáy (Tổng quan · Sự kiện · Thanh toán · Bác sĩ · Cài đặt), tự ẩn khi lướt xuống hoặc đang gõ; thanh trên cùng chỉ còn logo + tên trang.
- Bảng chuyển thành thẻ (nhãn cột bên trái), không phải vuốt ngang; danh sách BS chỉ hiện khoa – bệnh viện, thù lao năm, tình trạng hồ sơ.
- Hộp thoại dạng tấm trượt từ đáy, nền trang khoá khi mở, nút Lưu luôn ở đáy tấm.
- Ô nhập chữ 16px (iPhone không tự phóng to), nút cao tối thiểu 40px.
- Rời app / chuyển app: đẩy ngay thay đổi đang chờ đồng bộ.
- Báo "App có bản mới · Tải lại" khi đã deploy bản mới. **Khi deploy: sửa `APP_VER` trong index.html và `ver.json` cùng số** (số mới phải lớn hơn, dạng YYYY.MM.DD.n).

## Tính năng
- Danh bạ bác sĩ: lưu thông tin để điền hợp đồng và file thanh toán; nhập từ Excel YCTT cũ hoặc từ hợp đồng cũ.
- Nhập từ hợp đồng cũ: nhận Word (.docx, .doc), PDF, PDF scan và ảnh chụp (nhiều ảnh chọn cùng lúc = các trang của 1 hợp đồng). Mẫu nào cũng đọc: tự tìm tên BS, CCCD, địa chỉ, khoa – bệnh viện, ngày sự kiện, vai trò, thù lao, chủ đề, số tài khoản, ngân hàng; hiện lại để sửa trước khi nhập. Bản scan / ảnh được đọc chữ ngay trên máy, không gửi đi đâu.
- Sự kiện & hợp đồng: chọn sản phẩm/hoạt động (Adalat U, Xarelto, Firialta), chọn BS, điền chủ đề/phí, xuất hợp đồng .docx từ phôi (nhiều BS → 1 file .zip). Người ký Marketing tự đổi theo sản phẩm.
- Mã ngân hàng tự điền theo bảng mã Citi 31/03/2025.
- Thêm nhanh BS: dán tin nhắn Zalo/email hoặc ảnh chụp màn hình (đọc chữ tiếng Việt ngay trên máy bằng tesseract.js), app tự tách họ tên, CCCD, SĐT, email, STK, ngân hàng, khoa, bệnh viện.
- Theo dõi tiến độ: HĐ → Raise Veeva → Event → Gửi admin → Đã chi.
- Thanh toán: chọn nhiều BS, xuất file "Yêu cầu thanh toán hợp đồng HCP" đúng mẫu 20 cột; BU/UDA/SIO lấy theo sản phẩm của từng sự kiện.
- Tổng quan: việc cần làm, thù lao theo năm từng BS, nhắc sao lưu.

## Dữ liệu
- Code trong repo **không chứa dữ liệu bác sĩ và không chứa phôi hợp đồng**.
- Chưa đăng nhập: dữ liệu (kể cả CCCD, số tài khoản) và phôi chỉ lưu trong trình duyệt trên máy đang dùng.
- Đã đăng nhập (khi `SUPABASE_URL`/`SUPABASE_KEY` trong `index.html` được điền): dữ liệu và phôi lưu trên Supabase, mỗi tài khoản chỉ đọc/ghi được dữ liệu của mình (Row Level Security). Mở app trên máy khác, đăng nhập là thấy cùng dữ liệu.
- Hai thiết bị cùng sửa: app phát hiện và hỏi giữ bản nào.
- Đăng xuất sẽ xoá bản lưu trên máy đó (dữ liệu vẫn còn trên tài khoản).
- Chỉ điền **Project URL** và **publishable/anon key** vào code. Không bao giờ đưa secret/service_role key vào repo.

## Thiết lập Supabase
1. Tạo project (region Singapore).
2. SQL Editor → chạy:
```sql
create table public.app_state (
  user_id uuid primary key default auth.uid() references auth.users(id) on delete cascade,
  data jsonb not null default '{}'::jsonb,
  template jsonb,
  updated_at timestamptz not null default now()
);
alter table public.app_state enable row level security;
create policy "doc cua minh" on public.app_state for select to authenticated using (auth.uid() = user_id);
create policy "them cua minh" on public.app_state for insert to authenticated with check (auth.uid() = user_id);
create policy "sua cua minh" on public.app_state for update to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);
```
3. Cấu hình chung (admin quản lý phôi hợp đồng và bảng sản phẩm cho mọi tài khoản) — chạy thêm:
```sql
create table public.app_admins (email text primary key);
insert into public.app_admins (email) values ('nguyenthanhkha1999@gmail.com');
alter table public.app_admins enable row level security;
create policy "doc danh sach admin" on public.app_admins for select to authenticated using (true);

create table public.shared_config (
  id text primary key,
  products jsonb,
  template jsonb,
  updated_at timestamptz not null default now(),
  updated_by text
);
alter table public.shared_config enable row level security;
create policy "ai dang nhap cung doc" on public.shared_config for select to authenticated using (true);
create policy "chi admin them" on public.shared_config for insert to authenticated
  with check (exists (select 1 from public.app_admins a where a.email = lower(auth.jwt() ->> 'email')));
create policy "chi admin sua" on public.shared_config for update to authenticated
  using (exists (select 1 from public.app_admins a where a.email = lower(auth.jwt() ->> 'email')))
  with check (exists (select 1 from public.app_admins a where a.email = lower(auth.jwt() ->> 'email')));
```
   Thêm admin: `insert into public.app_admins (email) values ('email@...');` và thêm email đó vào `ADMIN_EMAILS` trong `index.html`.
   Danh sách team (được đọc qui định và mẫu Agenda / FMV):
```sql
create table public.app_team (email text primary key check (email = lower(email)), added_at timestamptz not null default now(), added_by text);
alter table public.app_team enable row level security;
create or replace function public.is_app_admin() returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from app_admins a where a.email = lower(auth.jwt() ->> 'email')); $$;
create or replace function public.is_app_team() returns boolean language sql stable security definer set search_path = public as $$
  select public.is_app_admin() or exists (select 1 from app_team t where t.email = lower(auth.jwt() ->> 'email')); $$;
create policy "team doc ban than, admin doc het" on public.app_team for select to authenticated using (email = lower(auth.jwt() ->> 'email') or public.is_app_admin());
create policy "admin them team" on public.app_team for insert to authenticated with check (public.is_app_admin());
create policy "admin bo team" on public.app_team for delete to authenticated using (public.is_app_admin());
drop policy "ai dang nhap cung doc" on public.shared_config;
create policy "doc cau hinh chung, rieng qui dinh chi team" on public.shared_config for select to authenticated
  using (id not in ('rules', 'tpl-agenda') or public.is_app_team());
```
4. Authentication → URL Configuration → Site URL = link GitHub Pages của app.
5. Điền `SUPABASE_URL` và `SUPABASE_KEY` trong `index.html`.
- `.gitignore` chặn mọi file .docx/.xlsx/.json để không lỡ đẩy dữ liệu lên GitHub.

## Chạy
Mở `index.html` bằng trình duyệt, hoặc deploy thư mục này lên Vercel / Netlify / GitHub Pages (static site, không cần build).

Thư viện tải từ jsDelivr: pizzip 3.2.0, docxtemplater 3.67.0, exceljs 4.4.0, @supabase/supabase-js 2.117.2, tesseract.js 6.0.1, pdf-lib 1.17.1, pdfjs-dist 4.10.38 (bản legacy, chạy với isEvalSupported:false).

## Trang phụ: Lịch khám Tâm Anh
Thư mục `lich-kham/` là trang tĩnh xem lịch khám BS Nội Thận, Nội tiết, Tim mạch (TTTM), Nội tổng quát và Điều trị béo phì tại BVĐK Tâm Anh TP.HCM và PKĐK Tâm Anh Quận 7 (12/11/2026–27/1/2027, chọn theo tháng). Có 4 chế độ xem (tổng quan, theo ngày, bác sĩ, đã ghim), xem được khi mất mạng. Độc lập với app hợp đồng: không dùng Supabase, không đụng dữ liệu HCP. Mở tại `<link GitHub Pages>/lich-kham/`. Giao diện theo `lich-kham/DESIGN.md`. Cập nhật: lưu 2 file JSON của API rồi chạy `python3 lich-kham/cap-nhat.py <tan-binh.json> <quan-7.json> --ghi` (bỏ `--ghi` để chỉ xem thay đổi; script tự dừng nếu dữ liệu bất thường). Nguồn: API của form đặt lịch, `https://webgw.tahospital.vn/publicapp/service/public/utils/appointment/hcm/getJobScheduled?site_code=1` (Tân Bình) và `site_code=3` (Quận 7). Nếu API lỗi: mở trang đặt lịch của bệnh viện, tìm `getJobScheduled` trong các file JS của form để lấy địa chỉ mới.

## Hồ sơ thanh toán (mỗi BS 1 PDF)
- Trong trang sự kiện có khung **Hồ sơ thanh toán**. Thứ tự trong PDF: HĐ đã ký → Agenda → 2 ảnh báo cáo → 2 ảnh slide → Veeva (Event Detail, Description, Event Speaker, Expense Lines).
- Agenda và Veeva dùng chung cả sự kiện. HĐ và ảnh theo từng BS. HĐ/Veeva đã chọn ở trang Accrual được dùng lại.
- Chọn hoặc kéo thả hết file một lượt, hoặc Ctrl+V ảnh chụp Veeva: app tự xếp. PDF theo tên file và chữ trong file, ảnh chụp màn hình đọc chữ để nhận trang Veeva, ảnh chụp thường xếp 2 báo cáo rồi 2 slide.
- Ảnh 2 tấm/trang A4, nén còn 1600px. File nằm trên máy (IndexedDB, 60 ngày) và, khi đăng nhập, được đồng bộ lên kho riêng `hoso` trên Supabase Storage (mỗi tài khoản 1 thư mục theo user id, chỉ chủ đọc được, tự xoá sau 90 ngày). Máy khác tự tải về khi mở sự kiện.
  ```sql
  insert into storage.buckets (id, name, public, file_size_limit) values ('hoso', 'hoso', false, 26214400);
  create policy "hoso: doc file cua minh" on storage.objects for select to authenticated using (bucket_id = 'hoso' and (storage.foldername(name))[1] = auth.uid()::text);
  create policy "hoso: tai len vao thu muc cua minh" on storage.objects for insert to authenticated with check (bucket_id = 'hoso' and (storage.foldername(name))[1] = auth.uid()::text);
  create policy "hoso: sua file cua minh" on storage.objects for update to authenticated using (bucket_id = 'hoso' and (storage.foldername(name))[1] = auth.uid()::text);
  create policy "hoso: xoa file cua minh" on storage.objects for delete to authenticated using (bucket_id = 'hoso' and (storage.foldername(name))[1] = auth.uid()::text);
  ```
- Trang Thanh toán: nút **YCTT + hồ sơ PDF (.zip)** gom file YCTT (nhiều BS) và mỗi BS 1 PDF vào 1 file zip.

## Ghép PDF: chọn, xoay, sắp trang
- Mỗi file hiện đủ trang dạng ảnh nhỏ. Bấm trang để bỏ / lấy lại, ↻ để xoay 90°, kéo trang để đổi chỗ (điện thoại: giữ 0,3 giây rồi kéo). Bàn phím: mũi tên trái phải, phím R.
- "Bỏ hết / Lấy hết", "Xoay hết" theo từng file. Ảnh được xoay điểm ảnh trước khi đưa vào trang.
- Dấu trang theo tên file (bật sẵn): mở PDF là thấy mục lục bên trái. File hồ sơ thanh toán cũng có dấu trang: Hợp đồng đã ký, Agenda, Ảnh báo cáo, Ảnh slide, Veeva.
