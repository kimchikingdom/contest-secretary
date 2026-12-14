# 대회 비서 (Contest Secretary) — Demo Video Script

- File: `demo_video.mp4`
- Competition: LangChain Personal Agent Hackathon (submission deadline 2026-12-21 20:00 KST)
- Duration: 2:25 (144.64s, limit 3:00) · 1920×1080 · H.264 + AAC · 6.0 MB
- Narration: English, local Piper TTS (`en_US-amy-medium`), with the full
  narration burned in as captions at the bottom of every scene.
- Visuals: terminal-style slides showing actual commands and real output
  excerpts from `python3 run_demo.py --all` (records in `runs/`).
  No personal contact information appears anywhere in the video.
- Presenter framing: solo entry, job seeker (취업준비생) aiming to become
  an AI engineer.

## Scene list and narration

### 0:00–0:21 — Title / problem
On screen: 대회 비서 · Contest Secretary; 9 Kaggle competitions + several
hackathons; different deadlines and daily submission limits.

> "This is Contest Secretary, my entry for the LangChain Personal Agent
> Hackathon. I am a solo job seeker aiming to become an AI engineer,
> competing in nine Kaggle competitions and several hackathons at the same
> time. Each has its own deadline and daily submission limit, and one
> missed deadline cannot be recovered."

### 0:21–0:42 — How it works (Deep Agents pattern)
On screen: write_todos planner; deadline_watcher / budget_tracker /
community_checker subagents; approval gate (default: wait).

> "The agent follows the Deep Agents pattern. It writes an explicit plan,
> delegates to three subagents — deadline watcher, budget tracker, and
> community checker — then synthesises one checklist. Anything that leaves
> the machine, like submitting or posting, must pass a human approval gate.
> The default is wait."

### 0:42–1:04 — Moment 1: the agent helps (morning_briefing, 2026-12-14 09:00)
On screen: `$ python3 run_demo.py --scenario morning_briefing` and the real
checklist — 1. Enveda CASMI26 Molecule ID — 내일 마감 · 오늘 제출 4회 남음;
2. Quantum Bridge D-6; 3. LangChain Personal Agent Hackathon D-7;
4. AWS Builder Center 커뮤니티 댓글/좋아요 — 오늘 11:00까지.

> "Moment one: the agent helps. In the real morning briefing run for
> December fourteenth, Enveda, closing tomorrow, is put at the top, with
> four submission opportunities left today. Hackathon deadlines and the
> eleven o'clock community routine follow, sorted by urgency. No approval
> was requested, because nothing external was needed."

### 1:04–1:21 — Traceability
On screen: completed plan items (deadline_watcher 14건, budget_tracker
18건, community_checker 1건); 6 real runs in `runs/`, JSON + Markdown.

> "Every run leaves a trace: the plan history, each subagent's findings,
> and the approval decision, as JSON plus a readable briefing. Six real
> execution records are included, and every finding names its source, so I
> can always check why something was prioritised."

### 1:21–1:43 — Moment 2: good judgment, waiting (approval_request, 2026-12-14 15:00)
On screen: `$ python3 run_demo.py --scenario approval_request`;
submit_to_kaggle → santa-2026; Santa 2026: 124,502 → 124,310 (로컬 replay
검증 완료); 오늘 제출 기회가 98회 남아 있습니다; 결정: waiting (no approval
given; agent waits); "Nothing was submitted."

> "Moment two: good judgment. At three p.m., a validated Santa improvement
> is ready, from one hundred twenty-four thousand five hundred two to one
> hundred twenty-four thousand three hundred ten, with ninety-eight
> submissions left today. The agent still does not submit. It asks, records
> the decision as waiting, and nothing happens until I approve."

### 1:43–1:59 — Approval contrast + quiet day
On screen: `--approve` → 결정: approved; quiet_day (2027-04-01) →
체크리스트: (없음 — 조용히 종료), 승인 요청 없음.

> "With approval, the same flow executes — the only difference is my yes.
> And on a quiet day, with nothing due, the checklist is empty and the
> agent simply exits. Not creating a notification is also a decision."

### 1:59–2:25 — Tests, limitations, close
On screen: `$ python3 -m unittest discover -s tests -v` — Ran 5 tests, OK;
limitation: sample data + deterministic mock model, no API key needed,
Deep Agents adapter provided, live Kaggle API wiring is next.

> "Five smoke tests pass, covering the urgent deadline, waiting without
> approval, acting after approval, and the quiet day. Honestly, this runs
> on sample data with a deterministic mock model, so anyone can reproduce
> it without an API key. A Deep Agents adapter is provided for a real
> model. Contest Secretary prepares everything — and asks before it acts.
> Thank you."

## Verification (2026-12-14)

- `python3 run_demo.py --all` re-run: all 6 scenarios produced the outputs
  shown on screen (morning_briefing, deadline_alert, approval_request,
  weekly_review, quiet_day, approval_request approved).
- `python3 -m unittest discover -s tests -v`: Ran 5 tests — OK.
- `ffprobe demo_video.mp4`: duration 144.64s (≤180s), 1920×1080, H.264
  video + AAC audio, 6,200,931 bytes, faststart enabled.
- Frames extracted at 0:05, 0:50, 1:30, 2:10 and visually checked: text
  readable, nothing cut off, captions fully visible.
