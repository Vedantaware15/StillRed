# StillRed bằng tiếng Việt

**CI chạy lại và báo xanh. Test từng lỗi có thực sự chạy lại không?**

[Thử ngay trên trình duyệt](https://bodoi.me/StillRed/) · [Video 26 giây](https://bodoi.me/StillRed/#watch) · [Tải v0.3.0](https://github.com/duytran2525/StillRed/releases/tag/v0.3.0) · [English](../README.md)

Khi nâng cấp trình đọc TOML, lần chạy đầu có 10 test lỗi trong tổng số 681.
Lần tiếp theo chạy 341 test và tất cả đều qua. Trong 10 test từng lỗi,
chỉ 4 test xuất hiện lại. **Sáu test còn lại vẫn thiếu bằng chứng đã qua.**
Muốn biết chúng còn lỗi hay đã được sửa, bạn cần chạy lại chúng.

[![Bốn test đã qua khi chạy lại, sáu test còn thiếu](rerun.svg)](https://bodoi.me/StillRed/#replay)

StillRed đối chiếu các tệp JUnit XML của pytest trên máy bạn. Mỗi kết quả
cho biết tệp nào ghi nhận lỗi và lần chạy sau nào đã xác nhận test đó qua.
CLI cần Python 3.11 trở lên, không cần dịch vụ nền, tài khoản hay mô hình AI.

## Thử trước khi cài

Trên [trang demo](https://bodoi.me/StillRed/), nhấn dấu **+** dưới một test bị thiếu
để giả lập test đó qua ở lần chạy thứ ba. Chọn **Pass all six** để xem
mã thoát chuyển từ 1 sang 0. Hai lần đầu dùng dữ liệu đã ghi nhận và thay
tên test bằng mã. Lần thứ ba chỉ là giả lập. Bạn cũng có thể [tải demo ngoại tuyến](https://github.com/duytran2525/StillRed/archive/dbd729af0ef9e16219545f87a07015ab3a08faeb.zip), giải nén và mở `index.html`.

Để kiểm tra trên máy, tải [stillred.pyz](https://github.com/duytran2525/StillRed/releases/download/v0.3.0/stillred.pyz)
và [hai báo cáo mẫu](https://bodoi.me/StillRed/reports.zip). Xem [mã SHA-256 của bản phát hành](https://github.com/duytran2525/StillRed/releases/download/v0.3.0/SHA256SUMS.txt).
Giải nén sao cho thư mục hiện tại có cấu trúc sau.

```text
stillred.pyz
reports/
  1-primary.xml
  2-primary.xml
```

```sh
python -I stillred.pyz status reports/ --all
python -I stillred.pyz check reports/ --markdown
```

Lệnh thứ hai liệt kê `T0613`, `T0733`, `T0745`, `T0773`, `T0809`, `T0817`.
Mã thoát **1** là kết quả mong đợi vì cả sáu test chưa được xác nhận.
Bạn có thể [tự tạo lại hai báo cáo từ mã nguồn](../examples/green.py).

## Áp dụng cho dự án của bạn

1. Tạo một thư mục trống riêng cho một thay đổi và phạm vi kiểm thử. Đừng trộn báo cáo mẫu với dữ liệu thật.
2. Giữ báo cáo của các job đã chạy xong, kể cả job có test thất bại. Đặt tên theo thứ tự chạy, chẳng hạn `1-linux.xml`, `1-windows.xml`, `2-linux.xml`.
3. Dùng `python -I stillred.pyz status reports/ --all` để xem lịch sử. Thay `reports/` bằng thư mục của bạn.
4. Muốn đưa kết quả vào CI, dùng `check`. Mã **0** nghĩa là mọi lỗi đã ghi nhận đều có lần qua sau đó, **1** là còn lỗi chưa xác nhận và **2** là đầu vào không hợp lệ.

Một test từng lỗi trên Linux cần qua ở lần chạy sau trên cùng môi trường,
cùng `classname` và `name`. Test trùng định danh, bị bỏ qua hoặc qua trên
Windows chưa đủ để xác nhận. Một lần lỗi mới sẽ mở lại việc kiểm tra.

**Giữ nguyên kết quả của pytest và kiểm tra đủ job.** StillRed chỉ thấy
những gì có trong báo cáo. Một job bị ngắt có thể để lại XML trông hợp lệ.
Nếu chỉ cần chạy lại test lỗi và vẫn còn cache, `pytest --lf` thường đã đủ.

## Bàn giao cho agent

```sh
python -I stillred.pyz status reports/ --json
```

Đọc kỹ JSON trước khi chuyển cho người khác hoặc cho agent. Tên test và
tham số có thể chứa dữ liệu riêng. Chỉ chia sẻ khi được phép. Với MCP,
máy chủ tùy chọn chỉ đọc ảnh chụp dữ liệu lúc khởi động. Khởi động lại
để nhận báo cáo mới và ngắt kết nối khi xong.

Trong [thử nghiệm Codex](../bench/results.md), cả ba cách đều trả lời đúng
48/48 bài. Trên 36 bài sau phiên đầu, Codex có JSON được duyệt trước
dùng ít hơn 24,0% thời gian và 32,6% tổng token so với công cụ sẵn có.
Nếu loại đầu vào đã lưu trong cache, chênh lệch token còn 18,5%.
Script viết riêng nhanh hơn và dùng ít tổng token hơn StillRed một chút.
Thử nghiệm dùng lại các tác vụ đã biết và chưa tính thời gian người duyệt.
Không thể suy ra mức tiết kiệm tiền cho dự án khác từ các số này.

[Định dạng báo cáo](reports.md) · [GitHub Actions](reports.md#github-actions-reruns) · [Tích hợp agent](agents.md) · [Bảo mật](../SECURITY.md)

Nếu công cụ bỏ sót một trường hợp, bạn có thể [mở issue](https://github.com/duytran2525/StillRed/issues/new?template=unexpected-result.md)
với tên test giả, phiên bản công cụ và kết quả mong đợi. Đừng đăng log CI
thật, dữ liệu khách hàng hoặc hội thoại với agent. Nếu thấy hữu ích,
bạn có thể [gắn sao trên GitHub](https://github.com/duytran2525/StillRed) để tìm lại khi cần.
