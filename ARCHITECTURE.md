# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

**Domain:** "Trợ giảng ảo Lab Day 26": hỏi đáp quy định và hướng dẫn của chính bài lab Day 26
Voice Agent (deadline, nộp bài LMS, đặt tên repo, video demo, rubric, bonus, khai báo AI, API key,
checkpoint, tuning). Nguồn: `README.md`, `RULES.md`, `RUBRIC.md`, `SUBMISSION.md`,
`CHECKPOINTS.md`, `docs/01-framework-choice.md`, `docs/02-tuning.md`, `docs/advanced/README.md`.

**Người dùng mục tiêu:** học viên K5 Track 3 đang làm lab, hỏi nhanh bằng giọng nói trong lớp.

**Phạm vi:** chỉ quy định và hướng dẫn của lab Day 26, cộng giờ hiện tại và thời gian còn lại đến
hạn nộp (tool thứ hai). **Ngoài phạm vi:** giá cả, thời tiết, tuyển sinh, ăn uống… → từ chối lịch sự
và gợi ý hỏi về quy định, chấm điểm, nộp bài.

```mermaid
flowchart LR
    U(["🧑 Học viên"]) -->|giọng nói| T1["SmallWebRTC<br/>localhost:7860/client"]
    T1 --> VAD["Silero VAD<br/>stop 0.6s · conf 0.7"]
    VAD --> STT["Gemini STT<br/>gemini-3.5-transcribe-live · vi"]
    STT --> LLM["Gemini LLM<br/>gemini-3.5-flash-lite · temp 0.3"]
    LLM <-->|search_knowledge| KB[("📚 knowledge/faq.md<br/>25 mục")]
    LLM <-->|get_deadline_status| SCH[("🕒 knowledge/schedule.json<br/>+ giờ hiện tại")]
    LLM --> TTS["Gemini TTS<br/>gemini-3.1-flash-tts-preview · Kore"]
    TTS --> T2["SmallWebRTC"] -->|giọng nói| U
    OBS["TurnLatencyObserver<br/>(bonus C)"] -.->|latency từng lượt| LOG[("📝 logs/transcript-*.jsonl")]
    LLM -.-> LOG
```

```text
Mic ─► WebRTC ─► VAD ─► STT ─► user aggregator ─► LLM ◄──► search_knowledge / get_deadline_status
                                                    │
Loa ◄── WebRTC ◄──────────────────────────── TTS ◄──┘      observer: VAD stop → BotStartedSpeaking
```

Pipeline nằm ở `src/voice_agent/bot.py`; observer đo latency ở `src/voice_agent/latency.py`;
tool thứ hai ở `src/voice_agent/schedule.py`.

## 2. Thành phần và cấu hình chốt

Starter chỉ hỗ trợ OpenAI/Anthropic/Deepgram/Cartesia. Tôi chỉ có key Gemini (Google AI Studio)
nên đã **thêm provider `google`** cho cả ba khâu (`config.py`, `services.py`, `cli.py check --online`,
test ở `tests/test_pipeline.py`, `tests/test_config.py`). Một key `GOOGLE_API_KEY` cho cả STT/LLM/TTS.

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | Google `gemini-3.5-transcribe-live` (Gemini Live, streaming) | `AGENT_LANGUAGE=vi` (language hint `vi-VN`) | Cùng key Gemini; TTFB đo được 0.38–0.65s. Điểm yếu: thuật ngữ tiếng Anh ("Pipecat" → "pipe cut", "Type cast") |
| LLM | Google `gemini-3.5-flash-lite` | `temperature=0.3`, `max_tokens=300`, thinking tối thiểu (mặc định của Pipecat) | TTFB 0.4–0.75s so với 0.9–1.6s của `gemini-3.6-flash` (cfg3, mục 4); vẫn gọi tool đúng 100% câu trong phạm vi |
| TTS | Google `gemini-3.1-flash-tts-preview` (CP1–CP4 dùng mặc định `gemini-3.8-flash-lite-tts`) | `voice=Kore` | 3.8-flash-lite-tts: TTFB 0.26–0.99s nhưng giới hạn 10 request/phút và 100 request/ngày (Tier 1), hết hạn mức sau CP4; 3.1-flash-tts-preview: TTFB 0.69–1.35s, 0 lỗi ở CP5 |
| VAD / turn-taking | Silero + smart-turn của Pipecat | `VAD_STOP_SECS=0.6`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Lớp học ồn: 0.2s cắt câu thành nhiều mảnh (cfg0: 17 lần interruption, 3/7 câu trả lời bị ngắt); 0.6s chỉ 6 lần, 1/7 |
| Knowledge base | 25 mục từ tài liệu lab Day 26 | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Heading viết theo văn nói + phiên âm ("pipe cat, pai pờ két") để chịu được lỗi STT; retrieval 100% (15/15) |
| Tool thứ hai | `get_deadline_status` (`schedule.json` + giờ hiện tại) | GMT+7, hạn 23:59, gia hạn tối đa 48h | KB tĩnh không trả lời được "còn bao lâu" (bonus B) |

## 3. Grounding và an toàn

```mermaid
flowchart TD
    Q["Câu hỏi đã nhận dạng"] --> C{"Chào hỏi /<br/>cảm ơn?"}
    C -->|có| R1["Trả lời tự nhiên, không gọi tool"]
    C -->|không| D{"Hỏi giờ / còn bao lâu<br/>đến hạn?"}
    D -->|có| G["get_deadline_status()"] --> R4["Đọc đúng giờ phút tool trả về"]
    D -->|không| S["search_knowledge(query)"]
    S --> F{"found?"}
    F -->|true| R2["Trả lời ≤ 3 câu, chỉ từ results"]
    F -->|false| R3["'Xin lỗi, mình chưa có thông tin này<br/>trong tài liệu' + gợi ý chủ đề"]
```

- System prompt (`src/voice_agent/prompts.py`): luôn tiếng Việt; không markdown, emoji, bảng; tối đa
  3 câu; **mọi câu hỏi kiến thức phải gọi `search_knowledge` trước** và chỉ dùng kết quả tool;
  `found=false` → câu từ chối cố định; câu hỏi giờ/hạn nộp → `get_deadline_status`; không nghe rõ
  → hỏi lại một câu ngắn.
- `search_knowledge` trả `found=false` và `results=[]` khi không mục nào đạt `KB_MIN_SCORE`, nên LLM
  không có dữ liệu để bịa. Kể cả khi retrieval lỡ khớp yếu (cfg0: "giá vàng" khớp 0.216), LLM vẫn
  từ chối vì nội dung không liên quan.
- Persona chỉ chứa giọng điệu, không chứa kiến thức.
- Transcript (`logs/`, không commit) chỉ ghi text từng lượt và số latency; không ghi audio, không ghi
  key. `.env`, `.env.*` (kể cả bản sao lưu `.env.bak-cp1`) bị `.gitignore`; test
  `tests/test_release_safety.py` quét repo tìm key OpenAI, Deepgram và **Google (`AIza…`)**.

## 4. Thí nghiệm tuning

Đo trên laptop Windows trong **lớp học ồn**, tai nghe có micro, 5 câu giống nhau mỗi cấu hình
(hạn nộp, clip demo, lỡ đẩy key, "Pipe cat là gì", giá vàng). Mỗi cấu hình chỉ đổi **một** biến
so với baseline (đặt bằng biến môi trường lúc chạy). Latency = từ lúc người dùng thật sự ngừng nói
(`VADUserStoppedSpeakingFrame.timestamp − stop_secs`) đến `BotStartedSpeakingFrame`, do observer
bonus C ghi vào transcript, tổng hợp bằng `voice-agent latency logs/transcript-<id>.jsonl`.
"Đúng lần đầu" = câu được trả lời đúng ngay lần đọc đầu tiên; cả 4 cấu hình cuối cùng đều trả lời
đúng 5/5 (có câu phải đọc lại vì STT nghe sai "Pipecat").

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example` + provider google, `gemini-3.6-flash`, VAD 0.2/0.7) | 4.89 (p90 6.87) | 3/7 | 4/5 lần đầu · 5/5 cuối | 17 interruption do tiếng ồn; câu bị tách mảnh; 1 lỗi TTS 429 mất 1 câu (session a4de5c70) |
| 1 | `VAD_STOP_SECS=0.6` | 4.61 (p90 5.04) | 1/7 | 4/5 lần đầu · 5/5 cuối | Sạch nhất: 6 interruption, 0 lỗi; mỗi lượt chờ thêm ~0.4s nhưng p90 giảm 1.8s vì hết mảnh vụn (6e267718) |
| 2 | `VAD_CONFIDENCE=0.8` | 3.72 (p90 4.66) | 1/7 | 4/5 lần đầu · 5/5 cuối | 18 interruption, không bớt nhiễu; TB thấp một phần nhờ các mảnh vụn rất ngắn (e573c1ce) |
| 3 | `LLM_MODEL=gemini-3.5-flash-lite` | 3.29 (p90 5.20) | 0/9 | 4/5 lần đầu · 5/5 cuối | LLM TTFB 0.4–0.75s (gấp đôi nhanh); nhưng nhiều lượt dồn → 6 lỗi TTS 429, vài câu mất tiếng (af6a647f) |
| ✔ | **Chốt: `VAD_STOP_SECS=0.6` + `LLM_MODEL=gemini-3.5-flash-lite`** | 3.59 (p90 5.94) | 0/17 | 16/16 lần đầu | Đo ở CP5 trên 16 câu (+ `TTS_MODEL=gemini-3.1-flash-tts-preview`), xem `docs/EVALUATION.md` |

```mermaid
xychart-beta
    title "Latency trung bình theo cấu hình (s, đo thật)"
    x-axis ["#0 baseline", "#1 VAD 0.6", "#2 conf 0.8", "#3 flash-lite", "chốt"]
    y-axis "giây" 0 --> 6
    bar [4.89, 4.61, 3.72, 3.29, 3.59]
```

TTFB từng khâu (log Pipecat, `enable_metrics=True`): STT 0.38–0.89s, LLM `gemini-3.6-flash`
0.7–1.7s vs `flash-lite` 0.4–0.75s, TTS 0.26–0.99s. Tổng TTFB chỉ khoảng 1.5–2.5s, còn latency đo
end-to-end 3–5s: phần còn lại là chờ VAD/smart-turn quyết định hết lượt, hai lượt gọi LLM khi có
tool call (chọn tool rồi trả lời), và chờ STT trả transcript cuối.

**Kết luận cấu hình chốt và trade-off:** chốt `VAD_STOP_SECS=0.6` + `LLM_MODEL=gemini-3.5-flash-lite`.
Đo lại ở CP5 (16 câu, session e22621ed): latency TB **3.59s**, p50 3.30s, p90 5.94s, **0/17** câu trả lời
bị cắt, 16/16 câu đúng ngay lần đầu, 0 lỗi 429. So với baseline: nhanh hơn 1.3s và hết cảnh câu bị tách
mảnh. Đánh đổi: (1) mỗi lượt chờ thêm ~0.4s im lặng; Pipecat cảnh báo 0.6 khác khuyến nghị 0.2 và STT TTFB
tăng lên 0.8–0.9s vì timeout chờ STT bị gộp về 0, nhưng trong lớp ồn việc không bị cắt lời quan trọng hơn;
(2) flash-lite trả lời ngắn hơn nhưng vẫn đúng tài liệu. `VAD_CONFIDENCE=0.8` bị loại vì không giảm nhiễu.
Ràng buộc ngoài dự kiến: model TTS `gemini-3.8-flash-lite-tts` hết hạn mức **100 request/ngày** (Tier 1)
sau CP4, nên CP5 chuyển `TTS_MODEL=gemini-3.1-flash-tts-preview` (thử 1 câu trước khi chạy). Model này
bỏ qua `TTS_INSTRUCTIONS` (log: "style instructions require a Gemini 3.8 TTS model"), giọng Kore vẫn rõ.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | ✅ "giá vàng" từ chối đúng ở cả CP1 và 4 cấu hình CP4; 3/3 câu ngoài phạm vi ở CP5 (session e22621ed) |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | ✅ CP1/cfg0/cfg2/cfg3: "Này", mảnh "pipe… cát" → bot "mình chưa nghe rõ, bạn lặp lại giúp"; "Ipad là gì" → từ chối thay vì bịa |
| Người dùng ngắt lời | Bot dừng ngay, nghe câu mới (`ALLOW_INTERRUPTIONS=true`) | ✅ transcript ghi `interrupted=true` (cfg0 3 lần); demo trong video |
| Provider lỗi 401/429/timeout | `voice-agent check --online` báo key sai trước khi chạy; 429 giữa phiên thì Pipecat bỏ câu đó, phiên vẫn chạy | ✅ key OpenAI sai → "key bị từ chối (HTTP 401)" trước khi tốn phí; TTS 429 (10 req/phút) ở cfg0/cfg3 và 429 hết hạn mức ngày (100 req) ở lần CP5 đầu → mất tiếng câu đó, phiên không crash; xử lý bằng đổi `TTS_MODEL` sang model có hạn mức riêng. Đề xuất: gom cả câu trả lời thành một request TTS, nâng tier |
| Người dùng im lặng lâu | Bot chờ, không tự nói | ✅ bot không tự nói khi im lặng (chưa làm bài nâng cao D) |

## 6. Reproducibility

- Máy đo: laptop Windows 11, Python 3.12.16 (venv tạo bằng `uv`), `pipecat-ai` 1.18.0, Edge,
  tai nghe; server chạy local, gọi Gemini API qua Wi-Fi của lớp; lớp học ồn. Ngày đo 12/12/2026.
- Cài: `python -m pip install -e ".[dev]"` (đã thêm extra `google` của Pipecat trong `pyproject.toml`).
- `.env` cấu hình chốt (key để trống ở đây):

  ```text
  GOOGLE_API_KEY=<key Google AI Studio>
  LLM_PROVIDER=google   STT_PROVIDER=google   TTS_PROVIDER=google
  LLM_MODEL=gemini-3.5-flash-lite   STT_MODEL=   TTS_MODEL=gemini-3.1-flash-tts-preview   TTS_VOICE=Kore
  VAD_STOP_SECS=0.6     VAD_CONFIDENCE=0.7     ALLOW_INTERRUPTIONS=true
  AGENT_NAME / AGENT_GREETING / AGENT_PERSONA như .env.example
  ```

- Lệnh: `voice-agent check --online` → `voice-agent run` → mở `http://localhost:7860/client`;
  sau phiên: `voice-agent latency logs/transcript-*.jsonl`; offline: `voice-agent eval`,
  `voice-agent deadline`, `pytest -q`.
- Mỗi cấu hình CP4 chạy bằng biến môi trường ghi đè `.env` (PowerShell `$env:VAD_STOP_SECS="0.6"`),
  `bot.py` giữ biến shell ưu tiên hơn `.env`.
