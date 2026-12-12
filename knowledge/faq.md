# Quy định và hướng dẫn Lab Day 26 Voice Agent

Nguồn: tài liệu chính thức của lab Day 26 (README.md, RULES.md, RUBRIC.md, SUBMISSION.md,
CHECKPOINTS.md, docs/02-tuning.md, docs/01-framework-choice.md, docs/advanced/README.md).
Mỗi mục bắt đầu bằng "## Câu hỏi". Phần bên dưới là câu trả lời mà agent được phép dùng.

## Lab Day 26 làm về chủ đề gì, bài lab yêu cầu làm cái gì?
Lab Day 26 là bài Multimodal 2 của Track 3: xây một voice agent hỏi đáp bằng tiếng Việt chạy thời gian thực trên trình duyệt. Agent nghe người dùng nói, chỉ trả lời dựa trên knowledge base qua tool search knowledge, từ chối lịch sự câu ngoài tài liệu, và chỉnh được giọng, model, độ trễ, ngắt lời bằng file env.

## Lab làm cá nhân một mình hay làm nhóm team, nhóm mấy người?
Lab làm cá nhân hoặc theo nhóm từ 2 đến 3 người. Bài nhóm chỉ dùng một repo của trưởng nhóm và phải điền đủ file TEAM, mỗi thành viên ghi rõ phần việc của mình.

## Hạn nộp bài deadline là khi nào, có được gia hạn không?
Hạn nộp là 23 giờ 59 phút ngày làm lab, theo giờ Việt Nam GMT cộng 7. Coach có thể gia hạn tối đa 48 giờ. Bài nộp sau hạn được xử lý theo quy định của coach và chương trình.

## Nộp bài ở đâu, nộp link repo lên LMS như thế nào?
Mỗi cá nhân tự nộp link repo lên LMS, kể cả khi làm nhóm. Các thành viên cùng nhóm nộp cùng một link. Ai không nộp trên LMS thì được tính là chưa nộp bài.

## Đặt tên repo như thế nào cho đúng mẫu?
Fork repo đề bài rồi đổi tên. Bài cá nhân đặt K5, lớp L3A hoặc L3B, Track3, Day26, họ tên không dấu, mã số sinh viên, VoiceAgent, các phần nối bằng dấu gạch ngang. Bài nhóm thay họ tên và mã số bằng tên nhóm. Đặt sai tên repo bị trừ 5 điểm.

## Video demo cần quay những gì, dài bao lâu?
Video quay màn hình có tiếng, dài từ 1 đến 2 phút, phải có đủ ba tình huống: một câu được trả lời đúng theo tài liệu, một câu ngoài phạm vi bị từ chối, và một lần người dùng ngắt lời bot.

## Tải video demo lên đâu và chia sẻ link video thế nào?
Tải video lên Google Drive, đặt quyền bất kỳ ai có đường liên kết đều xem được, rồi dán link dạng drive google com file d vào file report README. Không commit video vào repo. Không có link hoặc link không mở được thì 0 điểm mục demo.

## Thang điểm chấm bài rubric gồm những phần nào?
Phần bắt buộc 100 điểm: chạy end to end và demo 25 điểm, grounding 25 điểm, tuning có số liệu 20 điểm, tài liệu ARCHITECTURE và EVALUATION 15 điểm, chất lượng repo gồm test, CI xanh, không lộ secret 15 điểm.

## Điểm cộng bonus, điểm thưởng được tối đa bao nhiêu điểm?
Bonus tối đa 10 điểm và tổng điểm sau khi cộng không quá 100. Muốn có bonus phải làm ít nhất một bài nâng cao, có code, test mới và số liệu trước sau. Làm nhiều bài thì bonus vẫn không quá 10 điểm.

## Có những bài nâng cao bonus nào để chọn?
Có năm bài nâng cao: A là retrieval bằng embedding, B là thêm tool thứ hai, C là đo latency tự động, D là xử lý im lặng và kết thúc hội thoại, E là chuyển sang model speech to speech. Mỗi bài cần code, test mới, cập nhật ARCHITECTURE và số liệu trước sau trong EVALUATION.

## Có được dùng AI như Chat GPT, Claude, Copilot để viết code làm bài không, có bị cấm không?
Được dùng công cụ AI để viết code và tài liệu, nhưng phải khai báo đã dùng công cụ nào cho phần nào trong mục khai báo sử dụng AI của file report README, và phải giải thích được mọi phần mình nộp.

## Số đo độ trễ latency và transcript có được nhờ AI tự điền, tự tạo ra không?
Không. Số liệu latency, transcript và kết quả đánh giá phải đo thật. Số liệu hoặc transcript bịa đặt bị 0 điểm ở các mục dùng số liệu đó.

## API key để ở đâu, lỡ commit hay đẩy key lên GitHub thì phải làm gì?
API key chỉ để trong file env, không commit file env hay key. Commit key hoặc file env bị 0 điểm mục chất lượng repo. Lỡ commit key thì phải thu hồi key đó ngay ở trang nhà cung cấp, chỉ xoá commit là chưa đủ.

## Có được commit, đẩy file ghi âm thu âm và transcript lên repo không?
Không commit file ghi âm hay video. Transcript chỉ đưa trích đoạn vào file EVALUATION, và phải xoá thông tin cá nhân trước khi đưa vào.

## Có được chép, copy knowledge base, câu hỏi hay bài của bạn khác, nhóm khác không?
Được trao đổi ý tưởng và cách gỡ lỗi, nhưng không được chép knowledge base, bộ câu hỏi eval, số liệu, tài liệu hoặc video của người khác hay nhóm khác. Bài mẫu Thủ thư ảo trong thư mục examples chỉ để tham khảo, không nộp lại.

## Các checkpoint CP1 đến CP5 gồm những gì, mỗi phần bao lâu?
Lab dài 4 giờ. CP1 cài đặt và chạy baseline 30 phút. CP2 chọn domain, viết knowledge base 60 phút. CP3 viết bộ đánh giá 40 phút. CP4 tuning 60 phút. CP5 đánh giá bằng giọng nói và nộp bài 50 phút. Bài nâng cao làm sau CP5.

## Knowledge base tài liệu kiến thức cần tối thiểu bao nhiêu mục, viết heading thế nào?
Knowledge base trong file knowledge faq cần tối thiểu 15 mục, lấy từ tài liệu thật của một domain. Heading nên chứa từ người dùng hay nói, mỗi mục một ý, trả lời 1 đến 3 câu, tránh bảng và ký hiệu vì TTS đọc khó nghe. Nhớ đổi tên, persona và câu chào của agent.

## Bộ câu hỏi đánh giá eval cần bao nhiêu câu, đạt bao nhiêu phần trăm?
File eval questions cần tối thiểu 15 câu, trong đó ít nhất 3 câu ngoài phạm vi có expect bằng null. Câu hỏi phải diễn đạt khác heading như đồng nghĩa, không dấu, văn nói. Lệnh voice agent eval phải đạt từ 80 phần trăm trở lên.

## Tuning tinh chỉnh cần thử tối thiểu bao nhiêu cấu hình, ghi kết quả ở đâu?
Thử ít nhất 3 cấu hình như VAD, model, giọng đọc, max tokens, mỗi cấu hình hỏi cùng ít nhất 5 câu. Mỗi lần chỉ đổi một tham số. Đo latency và chất lượng thật rồi ghi bảng và kết luận vào mục 4 của file ARCHITECTURE.

## Lệnh submission check kiểm tra những gì trước khi nộp?
Lệnh voice agent submission check kiểm tra file ARCHITECTURE và EVALUATION không còn chữ TODO, knowledge base từ 15 mục, eval từ 15 câu với ít nhất 3 câu ngoài phạm vi, retrieval từ 80 phần trăm, file report có link video Google Drive, và file env không bị commit.

## Cần cài đặt gì, chạy bot agent và mở trang nào để nói chuyện?
Cần Python từ 3.11 đến 3.14, trình duyệt Chrome hoặc Edge có micro và một API key. Tạo môi trường ảo, cài bằng pip install, copy file env example thành env rồi điền key. Chạy lệnh voice agent run, mở localhost cổng 7860 đường dẫn client, bấm Connect và nói.

## Bot hay cắt lời, chen ngang khi tôi nói chậm hoặc ngập ngừng thì chỉnh gì?
Tăng dần VAD stop secs từ mặc định 0.2 giây lên khoảng 0.6 đến 1.0 giây. Giá trị nhỏ phản hồi nhanh nhưng dễ cắt lời, giá trị lớn chậm hơn nhưng tự nhiên hơn khi người dùng ngập ngừng.

## Phòng ồn hoặc nghe tiếng loa làm bot tự ngắt, tự dừng nói thì xử lý sao?
Nên dùng tai nghe để bot không nghe lại tiếng loa của chính nó. Có thể tăng VAD confidence lên 0.8 để bớt bị tiếng ồn kích hoạt, hoặc đặt allow interruptions bằng false để tắt ngắt lời, đổi lại kém tự nhiên hơn.

## Pipecat, pipe cat, pai pờ két là gì, vì sao lab chọn framework này?
Pipecat là framework mã nguồn mở bằng Python để xây voice agent thời gian thực. Lab chọn Pipecat vì chạy local nhanh với giao diện WebRTC có sẵn ở cổng 7860, chỉ cần một API key, đổi nhà cung cấp chỉ bằng một dòng cấu hình, và vẫn thấy rõ từng bước STT, LLM, TTS để học và debug.

## Bài nộp gồm những file nào cần hoàn thiện?
Cần hoàn thiện file ARCHITECTURE không còn TODO, knowledge faq từ 15 mục, eval questions từ 15 câu, docs EVALUATION không còn TODO, report README có link video và khai báo AI, và file TEAM nếu làm nhóm. Source code, test và CI giữ trong repo như cũ, CI trên GitHub phải màu xanh.
