---
opcos_id: agent-legal-team
area: plugins
kind: reference
index: "40"
links: [sample-output.md, ../../tests/fixtures/sources.jsonl, ../../tests/fixtures/relations.jsonl]
cloud: git
title: Fictional source lookup output in Vietnamese
status: active
---

# Tra nguồn theo ngày sự kiện

[English](sample-output.md)

Ví dụ dùng [hai nguồn giả](../../tests/fixtures/sources.jsonl) và [quan hệ thay thế giả](../../tests/fixtures/relations.jsonl). Quan hệ ghi rằng `synthetic-new` thay thế `synthetic-old` kể từ ngày 1 tháng 8 năm 2024. Bảng dưới trích một số trường từ kết quả tra sau khi nạp cả hai tệp vào sổ.

| Ngày sự kiện | Mã nguồn | Trạng thái | Văn bản thay thế | Có thể trích dẫn |
| --- | --- | --- | --- | --- |
| 2024-07-15 | `synthetic-old` | `in_force` | Chưa ghi nhận vào ngày này | Không |
| 2024-08-01 | `synthetic-old` | `superseded` | `synthetic-new` | Không |

Cả hai nguồn ở mức `metadata_only`, tức mới có thông tin nhận diện. Ngay cả khi còn hiệu lực theo ngày tra, sổ trả `is_citable: false` vì chưa có người kiểm điều khoản.
