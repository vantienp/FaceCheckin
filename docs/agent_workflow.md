Mọi thứ Claude Code có thể làm mà bạn chưa từng thử

Claude Code làm được nhiều hơn rất nhiều so với việc viết code.

Hầu hết mọi người chỉ dùng nó như autocomplete thông minh hơn.

Nhưng những developer đã hiểu nó thực sự là gì thì đang ở một đẳng cấp hoàn toàn khác.

Dưới đây là những thứ họ biết.

Tính năng 1: Agent Skills

Phù hợp nhất cho: làm cho Claude Code hiểu workflow của bạn mãi mãi, không cần phải nhắc lại mỗi session.

Claude Code có một tính năng gọi là Agent Skills.

Phần lớn mọi người chưa từng dùng nó.

Ý tưởng rất đơn giản:

Bạn tạo một folder.

Trong đó bạn đặt:

file SKILL.md (chứa hướng dẫn)

scripts

tài liệu tham khảo

templates

Claude Code sẽ tự động phát hiện folder này và sử dụng khi cần.

Kết quả:

Agent của bạn sẽ hiểu:

quy tắc code của project

quy trình deploy

tiêu chuẩn test

và ghi nhớ vĩnh viễn.

Cách thiết lập

Tạo folder:

/skills/deploy/

Thêm file:

SKILL.md

Viết hướng dẫn bằng tiếng Anh đơn giản.

Thêm các script hoặc tài liệu liên quan.

Claude Code sẽ tự động sử dụng skill đó từ sau này.

Điều thú vị là:

Tính năng này ban đầu chỉ có trong Claude Code.

Nhưng giờ đã trở thành một chuẩn mở cho agent.

Nhiều nền tảng agent đang bắt đầu dùng chuẩn này.

→ Skill bạn tạo hôm nay có thể dùng cho nhiều agent trong tương lai.

Đánh giá: 9/10

Thiết lập một lần, không bao giờ phải giải thích workflow nữa.

Tính năng 2: SessionStart Hooks

Phù hợp cho: các session coding dài.

Vấn đề:

Context window của Claude Code có giới hạn.

Sau khi chat lâu, hệ thống chạy lệnh:

/compact

Nó sẽ tóm tắt và nén conversation để tiếp tục.

Nhưng quá trình này làm mất:

branch hiện tại

các quyết định gần đây

rules của project

Bạn phải giải thích lại từ đầu.

SessionStart hooks giải quyết việc này.

Hook sẽ tự động chạy mỗi khi session bắt đầu hoặc sau khi:

/compact

/clear

Bạn có thể inject lại context quan trọng.

Ví dụ:

branch hiện tại

issue đang làm

các quyết định quan trọng

Cách thiết lập

Mở file:

settings.json

Thêm block:

hooks → SessionStart

Trỏ đến một shell script.

Script này chỉ cần:

echo thông tin context

Mỗi lần session reset → Claude đọc lại.

Đánh giá: 8/10

Cực kỳ hữu ích cho session coding dài nhiều giờ.

Tính năng 3: Retroactive Infrastructure as Code (AWS)

Phù hợp cho: dev có AWS resources tạo thủ công.

Bạn tạo tài nguyên AWS bằng console.

Lúc đầu nhanh.

Sau đó:

Bạn có 40 resources không nằm trong CloudFormation.

Đưa chúng vào CloudFormation thủ công là ác mộng:

audit toàn bộ service

viết template khớp 100%

sắp xếp dependency

Claude Code có thể làm toàn bộ việc này trong một session.

Workflow

Mở Claude Code

Yêu cầu audit AWS environment

Liệt kê resource chưa được quản lý

Tạo CloudFormation templates

Sắp xếp dependency

Import đúng thứ tự

Đánh giá: 9/10

Có thể tiết kiệm nhiều ngày làm việc infrastructure.

Tính năng 4: Fix “context rot” với GSD

Phù hợp cho: ai thấy Claude Code “ngu dần” sau vài task.

Sau 3–4 task:

Chất lượng output giảm.

Không phải vì model kém.

Mà vì context bị phình to.

Trong đó có:

log command

tool outputs

file reads

Agent bị quá tải thông tin cũ.

Một tool open source gọi là:

GSD (Get Shit Done)

giải quyết vấn đề này.

GSD giúp:

giảm context rot

tránh agent quên code vừa tạo

đảm bảo file được kết nối đúng

tránh session crash

tránh git bị phá

Cài đặt

npm install -g gsd-agent

gsd init

Hoạt động với:

Claude Code

Codex

Gemini CLI

OpenCode

Đánh giá: 10/10

Nên có trong mọi setup Claude Code.

Tính năng 5: Google Workspace integration

Phù hợp cho: tự động hóa email, calendar, docs.

Trước đây:

Dùng AI automation cho Gmail có thể bị khóa tài khoản.

Google cấm script tự động.

Nhưng Google vừa ra Workspace CLI chính thức cho AI agents.

Có 40+ capability:

Gmail

Calendar

Drive

Docs

Claude Code giờ có thể:

tìm và tóm tắt email

viết và gửi email

lên lịch calendar

đọc và chỉnh sửa Google Docs

quản lý Drive

Cách kết nối

cài Google Workspace CLI

đăng nhập Google

tạo skill cho Claude Code

Sau đó bạn chỉ cần prompt giống như nói chuyện với một trợ lý ảo.

Đánh giá: 8/10

Claude Code trở thành trợ lý điều hành thực sự.

Mẫu số chung

Những developer tận dụng Claude Code tốt nhất không coi nó là coding assistant.

Họ coi nó là:

một runtime cho AI agent có thể lập trình.

Họ:

tạo skills cho workflow

giải quyết context rot

tự động hóa infrastructure

kết nối với toàn bộ stack

Khoảng cách giữa nhóm này và những người còn lại đang ngày càng lớn.

---

- Mẹo vibe coding nhanh cho Opus 4.5
  > Hãy yêu cầu Claude tạo sơ đồ state machine cho các thành phần hiện có của ứng dụng/dự án của bạn.
  Việc làm này mang lại những lợi ích sau:
  - Bắt buộc Claude phải map đầy đủ mọi luồng (Claude sẽ khó bỏ qua các trường hợp riêng hoặc làm tắt)
  - Cho bạn cái nhìn ở mức hệ thống để kiểm tra tính đúng đắn
  - Nhìn ra các lỗ hổng logic hoặc những chỗ chuyển trạng thái bất ngờ mà bạn có thể đã bỏ sót
  - Cách biểu diễn trực quan giúp bạn dễ phát hiện vấn đề trước khi chúng biến thành bug
