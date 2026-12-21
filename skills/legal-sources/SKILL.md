---
name: legal-sources
description: "Use when initializing or checking a legal source registry, finding official Vietnamese legal sources, or checking a document against an event date. Not: legal advice or signing a case."
license: MIT
compatibility: "Python 3.10 or newer. Run commands from the plugin repository."
metadata:
  pack: "agent-legal-team"
  version: "0.1.0"
  when_to_use: "Check legal source metadata, amendments and dates."
  not_for: "Providing legal advice or approving case files."
---

# Tra nguồn luật

> **Tóm tắt.** Tìm nguồn chính thống và kiểm sổ ở trạm theo ngày sự kiện. Chỉ người rà mới ghi mức đã đối chiếu điều/khoản.

## Tra và quản lý sổ

Chạy ở gốc repo. Bộ phân giải trạm tìm ô `source_registry` theo cấu hình trạm. Dùng `--station <thư-mục>` để chỉ định gốc trạm khi cần.

```powershell
python -m legal_team.registry init
python -m legal_team.registry import <tệp-nguồn.jsonl>
python -m legal_team.registry check
python -m legal_team.registry lookup <source_id> --as-of <YYYY-MM-DD>
```

- Chọn nơi tra từ [danh mục cổng chính thống](assets/source-catalog/lookup-places.json). Dùng Cơ sở dữ liệu quốc gia về văn bản pháp luật để đối chiếu hiệu lực và quan hệ, Công báo để đối chiếu bản công bố. Trang tổng hợp chỉ giúp tìm số hiệu.
- Nếu sổ rỗng hoặc chỉ có metadata, ghi «chưa có căn cứ đã kiểm». Repo không kèm dòng văn bản nào: chỉ kèm [danh mục nơi tra](assets/source-catalog/lookup-places.json). Dòng văn bản chỉ vào repo khi người đã đối chiếu nguồn chính thức.
- Đọc `as_of` theo ngày sự kiện. `effective_from` là ngày bắt đầu, `effective_to` là ngày cuối còn hiệu lực. Dòng `supersedes` trong `relations.jsonl` ghi `source_id` là văn bản thay thế, `target_id` là văn bản bị thay thế và `effective_from` là ngày quan hệ có hiệu lực. `import` chỉ nhận tệp nguồn. Người phụ trách cập nhật quan hệ tại trạm rồi chạy `check`.
- Khi trích dẫn, đối chiếu số hiệu, điều/khoản đã kiểm, link chính thống và hiệu lực tại ngày sự kiện. Chỉ dùng nguồn `official` đã được người duyệt ghi `article_reviewed`, có `article_locator`, `reviewed_by` và `verified_at`. Rà tiếp phạm vi áp dụng và thay đổi tại điều/khoản ngay cả khi `lookup` trả `is_citable: true`. Dự thảo, mẫu và metadata chỉ dùng để tra cứu.
- Giữ `sources.jsonl`, `relations.jsonl` và hồ sơ khách tại trạm. Với quy chế `company_policy`, dùng trạm đặt ngoài repo, kể cả khi cài riêng. Dùng `check <tệp>` để kiểm một tệp nguồn trước khi nhập.
- Agent chuyển hồ sơ sang `needs_legal_review` khi xin duyệt. Người có thẩm quyền tự ghi `approved`, `signed_by` và `signed_at` sau khi ký. Với khách ngoài, kiểm phiếu ký trong `CASE.json` của hồ sơ trước khi bàn giao.
