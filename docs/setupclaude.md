#### 9 Workflow Claude Code thực sự giúp tôi tiết kiệm thời gian

Khi mới cài Claude Code, tôi dùng nó giống như hầu hết developer khác.

- hỏi một câu

- nhận code

- copy vào project

Nó hoạt động, nhưng không khác mấy so với dùng AI trên trình duyệt.

Giá trị thực sự chỉ xuất hiện khi tôi bắt đầu dùng Claude trong terminal như một phần của workflow phát triển.

Thay vì coi nó như chatbot, tôi bắt đầu coi nó như một developer làm việc cùng tôi trong shell.

Một vài thói quen sau đó giúp tôi tiết kiệm thời gian mỗi ngày.

Dưới đây là 9 workflow Claude Code tôi dùng thường xuyên.

#### 1\. Bắt đầu feature mới bằng Planning Mode

Cách nhanh nhất để phá project là để AI sửa file ngay lập tức trước khi hiểu codebase.

Tôi đã từng mắc lỗi này.

Bây giờ khi muốn thêm feature, tôi luôn yêu cầu Claude phân tích và lập kế hoạch trước.

Ví dụ:

Analyze this repository and create a step-by-step implementation plan for adding authentication. Do not modify any files yet.

Bước này giúp tránh việc sửa code lung tung.

Claude thường trả về:

- kế hoạch triển khai feature

- các file cần chỉnh sửa

- rủi ro tiềm ẩn

- chiến lược test

Khi tôi duyệt kế hoạch, Claude mới bắt đầu viết code.

Điều này giúp quá trình phát triển có kiểm soát thay vì hỗn loạn.

#### 2\. Để Claude phân tích repository trước

Trước khi xây dựng gì nghiêm túc, tôi yêu cầu Claude hiểu repo trước.

Explore this repository and summarize:\

- project architecture\
- important modules\
- dependencies\
- possible technical debt

Claude có thể xác định khá chính xác:

- entry points

- service layers

- utility modules

- logic lặp lại

Việc này giống như onboarding một developer mới vào project.

#### 3\. Tự động tạo commit message

Viết commit message là việc nhàm chán nhưng quan trọng.

Claude làm việc này rất tốt.

Tôi chỉ cần chạy:

Write a clear commit message for the staged changes. Use conventional commit format.

Ví dụ kết quả:

feat(auth): add JWT middleware for protected routes\

- implemented token verification\
- added error handling for expired tokens\
- updated authentication guards

Lịch sử commit vẫn sạch và rõ ràng mà không tốn thời gian.

#### 4\. Pipe error log trực tiếp vào Claude

Đây là một trong những workflow hữu ích nhất.

Thay vì copy lỗi lên Google, tôi pipe log trực tiếp:

cat error.log | claude "Explain this error and suggest a fix"

Claude đọc stack trace và thường giải thích:

- lỗi bắt đầu từ đâu

- dependency nào gây lỗi

- thay đổi nào có thể đã gây ra lỗi

Đối với lỗi framework hoặc dependency conflict, cách này tiết kiệm rất nhiều thời gian debug.

#### 5\. Refactor file lớn

File lớn là chuyện phổ biến trong project thực tế.

Khi file vượt vài trăm dòng, tôi thường yêu cầu Claude phân tích.

Analyze this file and suggest refactoring opportunities. Focus on readability and modularization.

Claude thường phát hiện:

- logic trùng lặp

- function làm quá nhiều việc

- tên biến không rõ ràng

- condition lồng quá sâu

Đôi khi nó còn đề xuất tách file thành nhiều module nhỏ hơn.

Điều này giúp codebase dễ quản lý khi project lớn lên.

#### 6\. Viết unit test

Testing thường bị bỏ qua khi deadline gấp.

Claude giúp tôi tạo test nhanh chóng.

Ví dụ:

Write unit tests for this module using Vitest. Cover edge cases and failure scenarios.

Claude sẽ tạo:

- cấu trúc test

- mock data

- edge case

- test failure

Tôi vẫn review lại, nhưng tiết kiệm rất nhiều công setup.

#### 7\. Tạo documentation trong lúc code

Documentation thường bị để lại đến cuối project.

Bây giờ tôi tạo doc ngay trong quá trình phát triển.

Ví dụ:

Generate developer documentation for this module.\
Include:\

- function explanation\
- parameters\
- example usage

Claude tạo mô tả rõ ràng để đưa vào:

- README

- internal docs

- onboarding guide

Điều này giúp project dễ hiểu hơn cho contributor sau này.

#### 8\. Biến ý tưởng thô thành prototype

Đôi khi tôi chỉ muốn test nhanh một ý tưởng.

Thay vì thiết kế đầy đủ trước, tôi nhờ Claude tạo prototype.

Ví dụ:

Build a CLI tool that converts CSV files to JSON.\
Use Node.js and include argument parsing.

Claude thường tạo:

- cấu trúc folder

- main script

- CLI arguments

- error handling

Chỉ vài phút là có prototype chạy được.

Sau đó tôi tiếp tục refine.

#### 9\. Dùng Claude như code reviewer

Trước khi mở pull request, tôi thường nhờ Claude review code.

Ví dụ:

Review this code as a senior developer.\
Look for:\

- bugs\
- performance issues\
- security risks

Claude thường phát hiện:

- edge cases bị thiếu

- loop không tối ưu

- xử lý input không an toàn

Nó không thay thế code review thật, nhưng tạo thêm một lớp kiểm tra an toàn.

#### Kết luận

Claude Code trở nên hữu ích hơn nhiều khi trở thành một phần của workflow phát triển hàng ngày.

Sự thay đổi lớn nhất đối với tôi là cách tương tác với nó.

Thay vì hỏi câu hỏi ngẫu nhiên, tôi dùng nó cho các task cụ thể:

- lập kế hoạch feature

- hiểu repository

- debug lỗi

- review code

Khi dùng theo cách này, Claude không còn giống chatbot nữa.

Nó giống một developer làm việc cùng bạn trong terminal.

Và khi đã quen với các workflow này, rất khó quay lại cách làm việc cũ không có AI hỗ trợ.

---

#### Hầu hết mọi người đang dùng Claude Code sai cách. Đây là những thói quen giúp sửa điều đó.

Tôi đọc được ghi chú của một kỹ sư phần mềm có hơn 30 năm kinh nghiệm.\
Ông đã chuyển từ:

ChatGPT → Copilot → Cursor → Claude Code

Và nhận ra một điều rất đơn giản:

Claude Code không phải là một công cụ.

Nó là một hệ thống mà bạn phải học cách vận hành.

Khi hiểu được điều đó:

- Claude sẽ không còn cảm giác "không ổn định"

- mà giống như một kỹ sư đồng đội thật sự

Dưới đây là những cách dùng hiệu quả.

#### 1\. Đừng bắt đầu ngay với việc viết code

Nhiều người mở Claude và gõ ngay:

Build this...

Claude sẽ bắt đầu viết code ngay.

Đó chính là vấn đề.

Hãy dùng chế độ lập kế hoạch trước.

- khám phá nhiều cách tiếp cận

- so sánh trade-off

- thiết kế kiến trúc

Sau đó mới bắt đầu code.

Giống như cách bạn hướng dẫn một kỹ sư thật.

#### 2\. Đừng viết prompt lười

Prompt ngắn → kết quả nông.

Output tốt thường đến từ:

- spec chi tiết

- yêu cầu rõ ràng

- constraint cụ thể

Đôi khi prompt dài 1--2 trang.

Nguyên tắc:

Input tốt → Output tốt

#### 3\. Cấu trúc mọi thứ bằng Markdown

Prompt không có cấu trúc → Claude dễ hiểu sai.

Hãy dùng format như:

# Goal\

## Requirements\

## Constraints\

## Edge Cases

- case 1\
- case 2

Điều này giúp:

- loại bỏ mơ hồ

- cải thiện output ngay lập tức.

#### 4\. Chốt kế hoạch trước khi build

Trước khi Claude bắt đầu code:

Yêu cầu Claude tạo:

- kế hoạch đầy đủ

- danh sách task

- checklist

Sau đó lưu thành file:

plan.md

Vì khi task dài:

Claude có thể mất mạch suy nghĩ.

#### 5\. Prototype trước khi xây

Một mẹo ít người dùng:

Yêu cầu Claude tạo mockup trước.

Ví dụ:

- UI preview

- flow

- prototype

Lợi ích:

- kiểm tra sớm

- lặp nhanh

- tránh phải làm lại.

#### 6\. Dùng file `CLAUDE.md` làm lớp điều khiển

File này cực kỳ quan trọng.

Bên trong có thể chứa:

- context dự án

- rule (always / never)

- build instructions

- run instructions

- log locations

Theo thời gian Claude sẽ thích nghi với workflow của bạn.

#### 7\. Giữ project có tổ chức

Claude có xu hướng tạo file lộn xộn.

Bạn nên đặt rule:

Store all markdown in /docs/ai/

Một thay đổi nhỏ.

Nhưng giúp project gọn gàng hơn rất nhiều.

#### 8\. Tạo slash commands riêng

Biến workflow lặp lại thành command.

Ví dụ:

/commit\
/build-run\
/cleanup

Claude sẽ hoạt động giống dev environment tùy chỉnh của bạn.

#### 9\. Dùng các mức "think" đúng lúc

Claude có nhiều mức suy nghĩ:

think\
think hard\
think harder\
ultrathink

Dùng cho:

- logic phức tạp

- debug

- thiết kế architecture

#### 10\. Quản lý context

Session quá dài → hiệu suất giảm.

Quy tắc đơn giản:

/clear

sau các task lớn.

Context mới → kết quả tốt hơn.

#### 11\. Điều khiển Claude khi nó đang làm việc

Ít người biết:

Bạn có thể can thiệp giữa chừng.

Ví dụ:

- nhấn Esc → tạm dừng

- gõ thêm instruction

- tiếp tục

Bạn đang cộng tác, không phải chờ AI.

#### 12\. Chỉ rõ file

Đừng nói mơ hồ.

Thay vì:

that file

hãy dùng:

@filename

Điều này giúp:

- tránh nhầm lẫn

- tăng tốc workflow.

#### 13\. Dùng Claude cho Git (nhưng cẩn thận)

Claude viết commit message rất tốt.

Nhưng:

đừng auto-approve.

Luôn review trước.

#### 14\. Xây vòng lặp phản hồi

Đây là nơi Claude trở nên mạnh.

Tạo loop:

Build\
↓\
Run\
↓\
Check logs\
↓\
Fix\
↓\
Repeat

Claude có thể tự lặp lại cho đến khi fix xong bug.

#### 15\. Cung cấp input debug tốt hơn

Thay vì đoán lỗi:

hãy cung cấp:

- screenshot

- log

Context nhiều hơn → sửa lỗi nhanh hơn.

#### 16\. Dọn dẹp trước khi commit

Claude thường tạo:

- script tạm

- file debug

Trước khi commit:

cleanup

để repo sạch.

#### 17\. Biết khi nào nên reset

Nếu mọi thứ bắt đầu rối:

- revert changes

- clear context

- bắt đầu lại

Đôi khi reset nhanh hơn sửa lỗi.

#### Insight quan trọng

Hầu hết mọi người nghĩ rằng:

Cải thiện prompt → kết quả tốt hơn

Nhưng thực ra không phải vậy.

Đòn bẩy thật sự là:

- planning

- structure

- context control

- feedback loop

#### Kết luận

Claude Code không chỉ là AI.

Nó giống như:

junior engineer

Nếu bạn dùng như chatbot:

→ kết quả trung bình.

Nếu bạn dùng như một hệ thống kỹ sư phần mềm:

→ năng suất gấp 10 lần.
