# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Nguyễn Thành Nam - 2A202603934 (bài cá nhân)
- Lớp (L3A / L3B): L3B
- Domain đã chọn: "Trợ giảng ảo Lab Day 26" — hỏi đáp quy định và hướng dẫn của chính lab Day 26
  (deadline, nộp LMS, đặt tên repo, video demo, rubric, bonus, khai báo AI, API key, checkpoint, tuning)

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: https://drive.google.com/file/d/1n3ly7kmcBokmbph4KhiRZnY9mP_t4Cjj/view?usp=sharing

## Bài nâng cao đã làm

- **B. Tool thứ hai** `get_deadline_status` (`src/voice_agent/schedule.py`, `knowledge/schedule.json`,
  `tests/test_schedule.py`, lệnh `voice-agent deadline`).
- **C. Đo latency tự động**: observer Pipecat ghi latency từng lượt vào transcript
  (`src/voice_agent/latency.py`, `tests/test_latency.py`, lệnh `voice-agent latency logs/transcript-*.jsonl`).
- Ngoài ra: thêm provider `google` (Gemini) cho STT/LLM/TTS vì tôi dùng key Gemini.

Số liệu trước/sau: `docs/EVALUATION.md` mục 5.

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude (Claude Code) | Đọc đề và rubric, viết code provider `google`, bài nâng cao B và C cùng test; soạn nháp `knowledge/faq.md` (từ tài liệu của lab) và `eval/questions.json`; điều khiển các lệnh chạy trên laptop; tổng hợp số liệu từ log/transcript và soạn `ARCHITECTURE.md`, `docs/EVALUATION.md`, file này |
| Tôi tự làm | Nói toàn bộ câu hỏi bằng giọng ở CP1, CP4 (4 cấu hình) và CP5; quay video demo; kiểm tra lại nội dung và quyết định cấu hình chốt |

Số liệu latency, transcript và kết quả đánh giá đều lấy từ các lần chạy thật trên laptop của tôi
(`logs/transcript-*.jsonl`, log Pipecat); AI chỉ đọc và tổng hợp, không tạo ra số liệu.
