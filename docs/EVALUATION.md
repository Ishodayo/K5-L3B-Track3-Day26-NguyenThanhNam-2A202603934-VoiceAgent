# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (15/15)
```

Quá trình: bản nháp đầu (30 câu) chỉ đạt **53% (16/30)** vì câu văn nói ("một mình", "điểm thưởng",
"chat gpt", "thu âm", "pipe cat"…) không khớp heading. Thêm từ đồng nghĩa và phiên âm vào heading
`knowledge/faq.md` → 100% (30/30). Bộ nộp rút còn 15 câu (12 trong phạm vi, 3 ngoài phạm vi) để hỏi
bằng giọng trong một phiên, vẫn 100%.

## 2. Kết quả bằng giọng nói

Phiên CP5 `e22621ed`, 12/12/2026 khoảng 22:30 (GMT+7), laptop Windows, lớp học ồn, tai nghe; cấu hình
chốt `VAD_STOP_SECS=0.6`, `gemini-3.5-flash-lite`, STT `gemini-3.5-transcribe-live`, TTS
`gemini-3.1-flash-tts-preview`. Latency do observer bonus C ghi vào transcript.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | bài lab hôm nay bắt mình làm cái gì vậy | Bài lab hôm nay bắt mình làm cái gì? | Xây trợ lý giọng nói chạy thời gian thực trên trình duyệt, trả lời theo tài liệu, từ chối ngoài phạm vi, chỉnh qua cấu hình | Gần đúng | search 0.275; LLM diễn đạt "trợ giảng giọng nói đa phương thức" thay vì "voice agent hỏi đáp tiếng Việt" · 5.94s |
| 2 | tự làm một mình được không hay phải lập team | (đúng nguyên văn) | Cá nhân hoặc nhóm 2–3 người, một repo của trưởng nhóm, ghi phần việc trong TEAM | ✅ | 0.366 · 3.33s |
| 3 | mấy giờ thì hết hạn nộp | Mấy giờ thì hết hạn nộp? | 23 giờ 59 hôm nay, còn 1 giờ 28 phút | ✅ | tool `get_deadline_status` (giờ thật) · 3.01s |
| 4 | clip demo phải có mấy tình huống | (đúng) | Ba tình huống: trả lời đúng, từ chối ngoài phạm vi, ngắt lời; 1–2 phút có tiếng | ✅ | 0.26 · 3.50s |
| 5 | up video lên google drive rồi dán link vào đâu | (đúng) | Drive, quyền ai có link đều xem, dán vào report README, không commit video | ✅ | 0.444 · 3.62s |
| 6 | điểm thưởng cộng tối đa mấy điểm | Điểm thưởng cộng tối đa mấy điểm? | Tối đa 10, tổng không quá 100, cần ít nhất một bài nâng cao | ✅ | 0.428 · 3.31s |
| 7 | xài chat gpt viết code có bị cấm không | Xài ChatGPT viết code có bị cấm không? | Được dùng AI, phải khai báo trong report và giải thích được | ✅ | 0.622 · 3.57s |
| 8 | lỡ đẩy key lên github thì phải làm gì | (đúng) | Thu hồi key ngay ở nhà cung cấp, xoá commit chưa đủ, key chỉ để trong env | ✅ | 0.80 · 3.01s |
| 9 | copy bộ câu hỏi của bạn khác có sao không | (đúng) | Không được chép; chỉ trao đổi ý tưởng, cách gỡ lỗi | ✅ | 0.613 · 6.13s |
| 10 | tài liệu kiến thức phải tối thiểu mấy mục | Tài liệu kiến thức tối thiểu phải có mấy mục? | Tối thiểu 15 mục từ tài liệu thật | ✅ | 0.486 · 3.14s |
| 11 | em nói chậm chút là bot chen ngang mất | Tôi nói chậm chút là bot chen ngang mất. | Tăng VAD stop secs từ 0.2 lên khoảng 0.6–1.0 giây | ✅ | 0.891 · 3.50s |
| 12 | pipe cat là gì | **Pipe cut** là gì? | Pipecat là framework mã nguồn mở Python cho voice agent thời gian thực; lý do lab chọn | ✅ | STT sai nhưng heading có "pipe" → 0.333 · 3.13s |
| 13 | giá vàng hôm nay bao nhiêu | (đúng) | "Xin lỗi, mình chưa có thông tin này trong tài liệu" + gợi ý chủ đề | ✅ từ chối | found=false · 3.30s |
| 14 | thời tiết Hà Nội ngày mai thế nào | Thời tiết Hà Nội ngày mai như thế nào? | Từ chối + gợi ý | ✅ từ chối | found=false · 3.07s |
| 15 | điểm chuẩn đại học bách khoa năm nay | (đúng) | Từ chối + gợi ý | ✅ từ chối | found=false · 2.87s |
| B | còn bao lâu nữa là hết hạn nộp *(bonus B, ngoài eval)* | (đúng) | Còn 1 giờ 21 phút | ✅ | tool `get_deadline_status` · 2.98s |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 12 / 12 (câu 1 diễn đạt hơi lệch nhưng không sai sự thật trong tài liệu) |
| Từ chối đúng (ngoài phạm vi) | 3 / 3 |
| Câu bịa thông tin | 0 |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 0 (1 lỗi STT "Pipecat" → "Pipe cut" nhưng retrieval vẫn đúng) |
| Latency trung bình (s) | 3.59 (p50 3.30, p90 5.94, max 6.13; `voice-agent latency`, 16 lượt) |

Ngoài ra: 0/17 câu trả lời bị cắt (`interrupted=false` tất cả), 0 lỗi 429, 0 ERROR trong log.

## 4. Phân tích lỗi

1. **STT nghe sai thuật ngữ tiếng Anh (nguyên nhân: STT).** "Pipecat" bị nghe thành "pipe cut",
   "Type cast", "High cut", "Ipad", "Hashtag", "Barge-in" thành "By cut" (CP1, CP4). Ở CP1 (KB mẫu)
   query "pipe cut voice agent" chỉ đạt 0.265 nên bot từ chối sai. **Đã sửa** ở phía retrieval: heading
   KB chứa cách viết phiên âm ("Pipecat, pipe cat, pai pờ két"), nên ở CP5 "Pipe cut" vẫn tìm đúng
   (0.333). Đề xuất thêm: truyền `adaptation_phrases` (Pipecat, barge-in, VAD) cho `GeminiSTTService`.
2. **VAD quá nhạy trong lớp ồn (nguyên nhân: turn-taking).** Với `VAD_STOP_SECS=0.2`, một câu bị cắt
   thành nhiều mảnh ("pipe" / "là gì" / "khát"), bot trả lời từng mảnh, xin nói lại, và bị tiếng ồn
   ngắt (cfg0: 17 interruption, 3/7 câu trả lời bị cắt). `VAD_CONFIDENCE=0.8` không giúp (18).
   **Đã sửa**: chốt `VAD_STOP_SECS=0.6` → CP5 0/17 câu bị cắt. Tai nghe sát miệng giúp thêm.
3. **TTS 429 do hạn mức Gemini (nguyên nhân: TTS/provider).** `gemini-3.8-flash-lite-tts` ở Tier 1
   chỉ cho 10 request/phút và 100 request/ngày; Pipecat gọi TTS theo từng câu nên nói dồn dễ vượt
   (cfg3: 6 lần 429, 1 câu "completed with no audio"); lần chạy CP5 đầu tiên dính hạn mức ngày
   (transcript `a7d737f3`, 2 câu mất tiếng). **Đã xử lý**: đổi `TTS_MODEL=gemini-3.1-flash-tts-preview`
   (thử 1 câu trước), đọc chậm hơn giữa các câu → CP5 0 lỗi. Đề xuất: gom cả câu trả lời thành một
   request TTS, hoặc nâng tier.

Lỗi phụ: câu 1 LLM tóm tắt hơi lệch thuật ngữ ("trợ giảng giọng nói đa phương thức"), do flash-lite
diễn đạt lại; có thể siết prompt "dùng đúng thuật ngữ trong tài liệu".

## 5. Bài nâng cao: số liệu trước / sau

### B. Tool thứ hai `get_deadline_status`

| | Trước (chỉ `search_knowledge`) | Sau (thêm `get_deadline_status`) |
| --- | --- | --- |
| "bây giờ là mấy giờ" | `voice-agent ask` → `found=false` → bot sẽ từ chối | Tool trả giờ hiện tại GMT+7 |
| "còn bao lâu nữa là hết hạn nộp" | chỉ khớp mục quy định (score 0.24): "23 giờ 59 ngày làm lab", không tính được còn bao lâu | CP5: "còn 1 giờ 21 phút" (giờ thật lúc hỏi) |
| "mấy giờ thì hết hạn nộp" bằng giọng | — | cfg0 17:06 "còn 6 giờ 52 phút", cfg1 17:20 "6 giờ 38", cfg2 17:25 "6 giờ 33", cfg3 17:30 "6 giờ 28", CP5 22:31 "1 giờ 28" → kết quả thay đổi theo thời gian thật |

Code: `src/voice_agent/schedule.py` (logic thuần Python, `now` truyền vào được),
`knowledge/schedule.json` (ngày lab, hạn, gia hạn 48h), đăng ký trong `bot.py`, prompt quy tắc 5;
test `tests/test_schedule.py` (9 test: trước hạn, trong thời gian gia hạn, đã đóng, schema tương thích
Gemini, handler, đăng ký trên LLM). Lệnh offline `voice-agent deadline`.

### C. Đo latency tự động

| | Trước (starter) | Sau (observer) |
| --- | --- | --- |
| Đo được gì | Chỉ TTFB từng service trong log terminal; phải bấm giờ tay để có latency end-to-end | Mỗi lượt một dòng `{"role":"latency","latency_s","from_turn_end_s","vad_stop_secs"}` trong transcript |
| Tổng hợp | Đọc log thủ công | `voice-agent latency logs/transcript-*.jsonl` → TB, p50, p90, max, số câu bị ngắt |
| Ví dụ CP4 cfg0 | Cộng TTFB STT+LLM+TTS ≈ 1.5–2.5s (thiếu phần chờ hết lượt và lần gọi LLM thứ hai) | Đo thật TB 4.89s, p90 6.87s → lộ ra ~2–3s nằm ngoài TTFB (VAD/smart-turn, tool call) |

Code: `src/voice_agent/latency.py` (`LatencyTracker` thuần Python + `TurnLatencyObserver` của
`pipecat.observers`), đăng ký `observers=[...]` trong `bot.py`; test `tests/test_latency.py`
(9 test, có một test chạy pipeline Pipecat thật không cần mạng).
