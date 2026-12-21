---
opcos_id: agent-legal-team
area: plugins
kind: guide
index: "40"
links: [GUIDE.md, docs/index.vi.md, workspace.station.json]
cloud: git
title: Agent Legal Team guide in Vietnamese
status: active
---

# Hướng dẫn Agent Legal Team

[English](GUIDE.md)

## Cài riêng

Dùng Python từ phiên bản 3.10. Chạy lệnh từ bản sao Git trên máy. Nếu đã có bản sao, mở thư mục gốc của kho mã. Nếu chưa có, lấy bản sao bằng lệnh sau.

```powershell
git clone https://github.com/OPC-VN/agent-legal-team.git
cd agent-legal-team
```

Từ gốc kho mã, chạy `claude --plugin-dir .` để nạp plugin trong một phiên Claude Code. Khi dùng Codex, tệp khai báo plugin cục bộ là `.codex-plugin/plugin.json`. Cũng có thể làm trực tiếp theo [hướng dẫn tra nguồn](skills/legal-sources/SKILL.md) trên ứng dụng đang dùng. Sổ nguồn chạy trực tiếp bằng Python và không cần thư viện Python bổ sung.

## Cài trong OpcOS

Dùng bản sao plugin ở `plugins/agent-legal-team` trong OpcOS. Nạp bản sao đó vào ứng dụng trợ lý và chạy lệnh Python từ gốc kho mã. Bản đồ thư mục OpcOS cần khai báo phòng pháp chế. Kiểm tra vị trí được chọn trước khi tạo sổ.

```powershell
python scripts/station_resolve.py root
python scripts/station_resolve.py slot source_registry
```

## Thư mục tạo khi cài

Có thể nạp plugin trước khi tạo thư mục làm việc. Ở cả hai chế độ, sổ nguồn và sản phẩm nằm trong thư mục làm việc mà bộ phân giải chọn.

| Mục | Cài riêng | Cài trong OpcOS |
| --- | --- | --- |
| Vị trí trạm | Mặc định là `<repo>/workspaces/` khi chạy từ bản sao Git. | `station_resolve.py` tra bản đồ của OpcOS để tìm phòng `11_LEGAL` trong vùng làm việc đã cấu hình. |
| Ai tạo thư mục | Chạy `python scripts/station_resolve.py init` để tạo `station.json` và các thư mục bên dưới. Lần đầu chạy lệnh `init` của sổ cũng tạo bộ thư mục này nếu dùng đường mặc định khi cài riêng. | OpcOS dựng phòng theo bản đồ thư mục. Lệnh `init` của sổ tạo ô lưu sổ và các tệp cần thiết. |
| Biến môi trường | `WS_AGENT_LEGAL_TEAM` đổi thư mục gốc của trạm. Khi đổi đường, chạy riêng lệnh tạo trạm nếu cần đủ bộ thư mục. | `WS_AGENT_LEGAL_TEAM` cũng có thể đổi đích. `OPCOS_ROOT` trỏ nơi tìm bộ phân giải chung. Nếu thiếu biến này, bộ phân giải được tìm bên dưới thư mục cha của `OPCOS_WORKSPACES`. |
| Thứ tự phân giải | Ưu tiên `--station`, rồi `WS_AGENT_LEGAL_TEAM`, rồi cấu hình cục bộ `station`. Nếu không khai bộ phân giải chung, bản sao Git dùng `workspaces/`. | Các cách chỉ định trạm ở cột bên trái vẫn được ưu tiên trước bộ phân giải OpcOS. Khi đã khai OpcOS, bộ phân giải chung phải có mặt. |
| Chuyển sang OpcOS | Giữ một bản sao trạm cũ. Bỏ hoặc cập nhật biến và cấu hình vẫn trỏ về đó. | Xác định trạm đích, khởi tạo và chuyển dữ liệu vào đúng ô lưu tương ứng. Nếu sổ đích đã có dữ liệu, đối chiếu trước khi chép. Chạy `registry check` ở đích và giữ trạm cũ đến khi xác nhận chuyển đủ. |

Bộ thư mục tạo khi cài riêng lấy từ `standalone_scaffold` trong `workspace.station.json`. Các đường dưới đây tính từ gốc trạm.

- `01_LEGAL_STANDARDS/Legal_Source_Registry`
- `01_LEGAL_STANDARDS/Legal_Source_Snapshots`
- `02_LEGAL_DOCUMENTS`
- `03_LEGAL_REVIEWS`
- `99_MEETING_NOTES`

Dùng trạm nằm ngoài kho mã cho hồ sơ thật và quy chế doanh nghiệp. Giữ hồ sơ mỗi khách trong vùng riêng dưới `_PROJECTS` (thư mục trong trạm, mỗi khách một thư mục con). Lưu bản nháp và phiếu ký trong đúng thư mục vụ việc.

## Dùng sổ nguồn luật

Ví dụ dưới đây chỉ dùng dữ kiện giả. Nếu tên thư mục ví dụ đã có dữ liệu, chọn một thư mục mới. Chạy lần lượt các lệnh từ gốc kho mã.

```powershell
$demo = Join-Path $PWD 'workspaces/demo'
python scripts/station_resolve.py init --station $demo
python -m legal_team.registry init --station $demo
python -m legal_team.registry import tests/fixtures/sources.jsonl --station $demo
Copy-Item tests/fixtures/relations.jsonl (Join-Path $demo '01_LEGAL_STANDARDS/Legal_Source_Registry/relations.jsonl')
python -m legal_team.registry check --station $demo
python -m legal_team.registry lookup synthetic-old --as-of 2024-07-15 --station $demo
python -m legal_team.registry lookup synthetic-old --as-of 2024-08-01 --station $demo
```

Bash hoặc shell POSIX khác:

```bash
demo="$PWD/workspaces/demo"
python scripts/station_resolve.py init --station "$demo"
python -m legal_team.registry init --station "$demo"
python -m legal_team.registry import tests/fixtures/sources.jsonl --station "$demo"
cp tests/fixtures/relations.jsonl "$demo/01_LEGAL_STANDARDS/Legal_Source_Registry/relations.jsonl"
python -m legal_team.registry check --station "$demo"
python -m legal_team.registry lookup synthetic-old --as-of 2024-07-15 --station "$demo"
python -m legal_team.registry lookup synthetic-old --as-of 2024-08-01 --station "$demo"
```

Nếu đã đặt biến `WS_AGENT_LEGAL_TEAM__SLOT_SOURCE_REGISTRY`, đường dẫn trong biến được ưu tiên hơn `--station` khi chọn ô lưu sổ nguồn luật, nên `import` ghi vào đường dẫn đó còn `Copy-Item` vẫn chép tệp quan hệ vào thư mục ví dụ, khiến kết quả tra có thể khác ví dụ. Trước khi chạy ví dụ, xóa biến trong phiên hiện tại bằng lệnh `Remove-Item Env:WS_AGENT_LEGAL_TEAM__SLOT_SOURCE_REGISTRY -ErrorAction SilentlyContinue`.

Lệnh đầu của sổ tạo `sources.jsonl` và `relations.jsonl` trong ô lưu sổ. Lệnh nhập đọc một nguồn trên mỗi dòng. `import` chỉ nhận dòng nguồn; ví dụ chép tệp quan hệ giả vào ô lưu sổ, như người phụ trách làm với quan hệ thật. Hai lệnh tra cho thấy cùng một văn bản trước và sau ngày bị thay thế. Bỏ `--station` khi muốn dùng trạm đã cấu hình. Dùng `check <tệp>` để kiểm tệp nguồn trước khi nhập. Khi làm hồ sơ thật, dùng [danh mục nơi tra chính thống](skills/legal-sources/assets/source-catalog/lookup-places.json) để tìm văn bản. Ghi thông tin nhận diện ở mức `metadata_only` đến khi người rà duyệt đối chiếu điều khoản.

Lệnh tra dùng ngày sự kiện và dữ liệu hiện có trong sổ. Trước khi trích dẫn, đối chiếu số hiệu, điều hoặc khoản cụ thể, nguồn chính thống và hiệu lực vào ngày sự kiện. Người rà duyệt ghi `article_reviewed` sau khi kiểm điều khoản. [Ví dụ tra theo ngày](docs/media/sample-output.vi.md)

## Rà soát và ký

Giữ bản nháp `internal` trong bộ phận pháp chế. Với `client`, đặt tài liệu tại vùng làm việc của khách tương ứng. Gửi bản nháp cho người rà với trạng thái `needs_legal_review`. Chỉ người có thẩm quyền mới ký và ghi `approved`, `signed_by`, `signed_at`. Kiểm phiếu ký trước khi bàn giao bản đã duyệt cho khách.

Bản 0.1.0 chưa có lệnh dòng lệnh cho hồ sơ vụ việc; dùng API Python từ gốc kho mã:

```python
from legal_team.case import create_case, transition_case

create_case("case-001", mode="client", client_id="client-a")  # ghi CASE.json trạng thái draft
transition_case("case-001", "needs_legal_review", client_id="client-a")
```

`CASE.json` nằm ở `03_LEGAL_REVIEWS/<case_id>/CASE.json`, hoặc `_PROJECTS/<client_id>/<case_id>/CASE.json` khi có `client_id`. Các hàm từ chối đặt `approved` hoặc `signed_by`; người có thẩm quyền tự sửa `CASE.json` để ghi `approved`, `signed_by` và `signed_at`.
