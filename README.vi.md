---
opcos_id: agent-legal-team
area: plugins
kind: entry
index: "40"
links: [README.md, GUIDE.vi.md]
cloud: git
title: Agent Legal Team
---

# Agent Legal Team

![Phiếu nguồn, dòng thời gian hiệu lực và phiếu rà soát](docs/media/hero.svg)

**Phiên bản 0.1.0 · Bản phát hành công khai đầu tiên.** [English](README.md)

## Tính năng

Lưu thông tin nguồn luật Việt Nam tại máy và tra xem sổ ghi nhận văn bản ở trạng thái nào vào ngày xảy ra sự việc. Bản đầu theo dõi thông tin nhận diện nguồn, ngày văn bản được thay thế và kết quả người rà duyệt đã kiểm tra điều khoản. Đây không phải tư vấn pháp luật.

## Cài đặt

Dùng Python từ phiên bản 3.10 và mở bản sao kho mã trên máy. Hướng dẫn chỉ cách nạp plugin và xác định thư mục lưu hồ sơ. Chạy các lệnh quản lý sổ từ thư mục gốc của kho mã. [Hướng dẫn cài đặt](GUIDE.vi.md)

## Cách dùng

Chọn `internal` cho bản nháp lưu hành trong bộ phận pháp chế. Chọn `client` nếu chuẩn bị bản nháp cho khách. Bản nháp đã trình duyệt giữ trạng thái `needs_legal_review` trong lúc chờ xử lý. Chỉ người có thẩm quyền mới được ký và ghi `approved`. Chỉ bàn giao cho khách sau khi được ký duyệt.

Bản 0.1.0 chưa có lệnh dòng lệnh cho hồ sơ vụ việc; dùng API Python:

```python
from legal_team.case import create_case, transition_case

create_case("case-001", mode="internal")  # ghi CASE.json trạng thái draft
transition_case("case-001", "needs_legal_review")  # xin rà duyệt
```

`CASE.json` nằm trong thư mục vụ việc ở ô rà soát (`03_LEGAL_REVIEWS/<case_id>/`), hoặc `_PROJECTS/<client_id>/<case_id>/` với vụ việc của khách. Các hàm từ chối đặt `approved` hoặc `signed_by`: người có thẩm quyền tự sửa `CASE.json` để ghi `approved`, `signed_by` và `signed_at`.

## Skill và lệnh

Dùng skill `legal-sources` khi cần tìm nguồn chính thống hoặc tra văn bản theo ngày sự kiện. Các lệnh của sổ giúp tạo sổ, nhập thông tin nguồn, kiểm tra dữ liệu và tra từng văn bản. [Cách tra nguồn](skills/legal-sources/SKILL.md)

## Ví dụ

Hai văn bản giả cho thấy trạng thái của cùng một văn bản trước và sau ngày bị thay thế. Ví dụ cũng chỉ ra vì sao thông tin nhận diện mới đủ để tra cứu và cần người kiểm điều khoản trước khi trích dẫn. [Xem đầu ra mẫu](docs/media/sample-output.vi.md)

## Engine và model

Sổ nguồn dùng thư viện chuẩn của Python và chạy tại máy. Plugin không kèm bộ xử lý chuyên dụng hay mô hình riêng. Khi dùng skill qua trợ lý, trợ lý dùng mô hình được chọn trên ứng dụng đang chạy.

## OpcOS

Agent Legal Team là một phần của hệ sinh thái OpcOS và có thể cài riêng. Bản cài riêng có thể tạo thư mục làm việc tại máy. Khi cài cùng OpcOS, plugin tìm phòng pháp chế theo bản đồ thư mục dùng chung.

## Tác giả

Dự án ghi nhận Nguyễn Quang Đức và OPC Vietnam community. Trang web của tác giả và trang tổ chức trên GitHub cung cấp thông tin về dự án và nơi theo dõi quá trình phát triển. [Trang tác giả](https://opc-os.one) · [Tổ chức trên GitHub](https://github.com/OPC-VN)

## Giấy phép

Giấy phép MIT cho phép dùng, sao chép, chỉnh sửa và phân phối lại phần mềm, kể cả cho mục đích thương mại. Giữ thông báo bản quyền và nội dung cấp phép khi chia sẻ bản sao hoặc phần đáng kể của phần mềm. [Toàn văn giấy phép](LICENSE)
