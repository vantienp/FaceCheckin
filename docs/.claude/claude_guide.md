# Claude Code — Personal Usage Guide

> Ghi chú cá nhân về cách sử dụng Claude Code hiệu quả trong phát triển phần mềm.
> Tổng hợp từ: tài liệu nội bộ Anthropic, kinh nghiệm cộng đồng, và workflow thực chiến.

---

## Tư duy nền tảng (Đọc trước khi làm gì khác)

Claude Code **không phải là chatbot**. Nó là một **junior engineer làm việc trong terminal của bạn**.

Nếu bạn dùng nó như chatbot → kết quả trung bình.
Nếu bạn dùng nó như một hệ thống kỹ thuật có cấu trúc → năng suất nhân lên nhiều lần.

Sự thay đổi tư duy quan trọng nhất:

> Thay vì hỏi câu hỏi → giao nhiệm vụ có cấu trúc.

---

## Phần 1 — Thiết lập ban đầu (Làm 1 lần)

### Bước 1: Tạo file CLAUDE.md

Đây là file quan trọng nhất. Claude Code đọc file này mỗi khi bắt đầu session.

```bash
# Tạo file ở root của project
touch CLAUDE.md
```

Bên trong CLAUDE.md cần có (xem file CLAUDE.md đi kèm):
- Context của project (stack, mục tiêu, branch, câu lệnh build/test)
- Rules: always / never
- Workflow orchestration
- Code standards

**Mẹo từ Anthropic teams**: Càng document chi tiết trong CLAUDE.md, Claude càng perform tốt. Đây là đòn bẩy lớn nhất.

### Bước 2: Tạo thư mục tasks/

```bash
mkdir tasks
touch tasks/todo.md
touch tasks/lessons.md
```

- `todo.md` → kế hoạch và progress của task hiện tại
- `lessons.md` → tích lũy các pattern từ sai lầm, Claude tự cập nhật sau mỗi correction

### Bước 3: Tạo thư mục docs/ai/

```bash
mkdir -p docs/ai
```

Mọi file markdown Claude tạo ra → lưu vào đây, giữ repo sạch.

### Bước 4 (Nâng cao): Tạo SessionStart Hook

Khi context bị reset sau `/compact` hoặc `/clear`, hook này tự inject lại context quan trọng.

Thêm vào `settings.json`:
```json
{
  "hooks": {
    "SessionStart": ["bash", ".claude/session-start.sh"]
  }
}
```

Tạo file `.claude/session-start.sh`:
```bash
#!/bin/bash
echo "=== Session Context ==="
echo "Branch: $(git branch --show-current)"
echo "Last commit: $(git log -1 --oneline)"
echo "Open todos:"
cat tasks/todo.md 2>/dev/null | grep "\- \[ \]" | head -5
```

---

## Phần 2 — Workflow hàng ngày

### Bắt đầu một feature mới

**Bước 1: Lập kế hoạch trước, KHÔNG code ngay**

```
Analyze this repository and create a step-by-step implementation plan for adding [feature].
Do not modify any files yet. Output the plan to tasks/todo.md.
```

Claude sẽ trả về:
- Kế hoạch triển khai
- Danh sách file cần chỉnh sửa
- Rủi ro tiềm ẩn
- Chiến lược test

**Bước 2: Review kế hoạch**, sau đó mới cho Claude bắt đầu code.

---

### Phân loại task: Async vs Sync

Đây là kỹ năng quan trọng nhất khi dùng Claude Code.

| Async (để Claude tự chạy) | Sync (theo dõi sát) |
|---|---|
| Prototype / feature mới ở ngoài rìa | Core business logic |
| Viết test | Authentication / Security |
| Refactor file nhỏ | Database migrations |
| Tạo documentation | Critical bug fixes |
| Convert code giữa ngôn ngữ | State management phức tạp |

**Với Async tasks**: Bật `shift+tab` (auto-accept mode), để Claude chạy, review sau.

**Với Sync tasks**: Theo dõi từng bước, nhấn `Esc` để can thiệp khi cần.

---

### Debug lỗi

```bash
# Pipe log trực tiếp vào Claude
cat error.log | claude "Explain this error and suggest a fix"

# Hoặc paste stack trace vào chat
# Kèm theo: file nào đang chạy, thay đổi gần đây là gì
```

---

### Trước khi tạo Pull Request

```
Review this code as a senior developer.
Look for: bugs, performance issues, security risks, missing edge cases.
```

Đây không thay thế code review thật, nhưng là lớp kiểm tra bổ sung tốt.

---

### Viết unit test

```
Write unit tests for @module using [Vitest/Jest/pytest].
Cover: happy path, edge cases, and failure scenarios.
```

Mẹo: Yêu cầu Claude viết test trước khi viết code (TDD) → chất lượng cao hơn rõ rệt.

---

### Tạo commit message

```
Write a clear commit message for the staged changes.
Use conventional commit format.
```

**Cảnh báo**: Luôn review commit message trước khi approve. Không auto-approve git ops.

---

## Phần 3 — Quản lý Context

### Vấn đề: Context Rot

Sau 3–4 task lớn, chất lượng output của Claude giảm. Đây không phải model kém — đây là context quá dài, chứa nhiều log/output cũ không còn cần thiết.

### Giải pháp:

**Cách 1**: Dùng `/clear` sau mỗi task lớn
```
/clear
```

**Cách 2**: Dùng `/compact` khi muốn giữ tóm tắt
```
/compact
```

**Cách 3**: Commit checkpoint → mở instance mới
```bash
git add -A && git commit -m "checkpoint: before refactor"
# Mở Claude Code tab mới, bắt đầu với context sạch
```

### Rule đơn giản:
- Task nhỏ, độc lập → 1 session
- Task lớn nhiều giờ → commit checkpoint thường xuyên, dùng `/compact` khi cần
- Mỗi ngày mới → thường nên `/clear` và bắt đầu fresh

---

## Phần 4 — Các Lệnh Prompt Hiệu Quả

### Cấu trúc prompt tốt

Dùng Markdown để cấu trúc prompt dài:

```markdown
# Goal
Thêm tính năng authentication cho API

## Requirements
- JWT-based token
- Refresh token support
- Rate limiting

## Constraints
- Không thay đổi database schema hiện tại
- Tương thích với middleware hiện có

## Out of scope
- OAuth social login (later)
```

### Think levels — Dùng đúng lúc

| Lệnh | Dùng khi |
|---|---|
| `think` | Task bình thường có logic |
| `think hard` | Bug phức tạp, architecture decision |
| `think harder` | System design, performance issue |
| `ultrathink` | Vấn đề cực kỳ phức tạp, nhiều ràng buộc |

### Reference file đúng cách

```
# Tốt
Analyze @src/auth/middleware.ts and suggest improvements

# Không tốt
Analyze that auth file
```

---

## Phần 5 — Mẹo từ các Team tại Anthropic

### Từ Data Infrastructure Team
- Viết CLAUDE.md chi tiết nhất có thể — đây là đầu tư một lần, lợi ích mãi mãi
- Dùng MCP servers thay vì CLI cho sensitive data (bảo mật tốt hơn)
- Tổ chức buổi chia sẻ workflow với team để học hỏi lẫn nhau

### Từ Product Development Team
- Bắt đầu từ **git state sạch** trước mỗi autonomous task
- Setup vòng lặp tự kiểm tra: build → test → lint
- Học cách phân biệt task async vs sync (kỹ năng quan trọng nhất)

### Từ Security Engineering Team
- Tạo **custom slash commands** cho workflow lặp lại (`/commit`, `/review`, `/cleanup`)
- "Let Claude talk first" — cho Claude chạy autonomous trước, check in sau
- Claude giỏi synthesize documentation — tận dụng điều này

### Từ Data Science Team
- Treat it like a **slot machine**: save state → let it run 30 min → accept hoặc restart
- Interrupt và yêu cầu "try something simpler" khi Claude overcomplicate
- Thay vì Jupyter notebooks throwaway → build React dashboards tái sử dụng được

### Từ Growth Marketing Team
- Identify **API-enabled repetitive tasks** — đây là nơi Claude tạo ra giá trị lớn nhất
- Break complex workflows into **specialized sub-agents**
- Brainstorm trong claude.ai trước → build trong Claude Code sau

### Từ Legal Team (non-technical users)
- **Plan trong claude.ai, build trong Claude Code** — two-step process
- Paste screenshots để show Claude interface bạn muốn
- Chia sẻ prototype dù chưa hoàn chỉnh — đừng ngại "toy projects"

---

## Phần 6 — Tình huống thường gặp

### Claude đang đi sai hướng?
```
Esc → gõ correction → Enter
```
Không cần chờ Claude hoàn thành rồi mới sửa.

### Claude làm ra quá nhiều file lộn xộn?
Thêm vào CLAUDE.md:
```
## File Organization
- Store all AI-generated markdown in /docs/ai/
- Clean up temp scripts before any commit
```

### Output quality giảm sau nhiều task?
```
/clear
```
Bắt đầu session mới với context sạch.

### Claude lặp lại cùng một lỗi?
Yêu cầu Claude cập nhật `tasks/lessons.md` với pattern cụ thể. Sau đó nhắc đọc file này ở đầu session.

### Muốn chạy song song nhiều task?
Mở nhiều tab/instance Claude Code, mỗi instance một repo/task riêng biệt. Mỗi instance giữ đầy đủ context của nó.

---

## Phần 7 — Checklist Hàng Ngày

### Bắt đầu ngày làm việc

- [ ] Đọc `tasks/todo.md` — task hôm nay là gì?
- [ ] Đọc `tasks/lessons.md` — có pattern nào cần nhớ?
- [ ] Kiểm tra branch hiện tại
- [ ] Git state sạch? Nếu không, commit hoặc stash

### Trước khi bắt đầu task mới

- [ ] Đã lập kế hoạch chưa? (plan mode)
- [ ] Task này async hay sync?
- [ ] Đã commit checkpoint chưa?
- [ ] Context còn sạch chưa? (nếu cần, `/clear`)

### Trước khi tạo commit / PR

- [ ] Build pass chưa?
- [ ] Tests pass chưa?
- [ ] Không còn `console.log` / debug code?
- [ ] Không còn temp files?
- [ ] Commit message rõ ràng, conventional format?
- [ ] Đã review code lần cuối chưa?

---

## Quick Reference

| Lệnh | Tác dụng |
|---|---|
| `shift+tab` | Toggle auto-accept mode |
| `Esc` | Dừng, can thiệp giữa chừng |
| `/clear` | Reset context hoàn toàn |
| `/compact` | Nén context, giữ tóm tắt |
| `@filename` | Reference file cụ thể |
| `think hard` | Suy nghĩ sâu hơn về vấn đề |
| `/commit` | Custom slash command (nếu đã tạo) |

---

## Ghi nhớ cuối cùng

**Input tốt → Output tốt.**

Thời gian bỏ ra để viết prompt rõ ràng, cấu trúc CLAUDE.md tốt, và plan trước khi code — đó là đòn bẩy thực sự. Không phải việc tìm "magic prompt".

Claude Code giỏi nhất khi bạn đối xử với nó như **một kỹ sư thật sự đang onboarding vào project của bạn** — cần context, cần rules, cần feedback loop.
