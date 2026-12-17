# 대회 비서 실행 기록 — deadline_alert

- 실행 시각(샘플 시계): 2026-12-14T12:30:00+09:00
- 모델: mock-rule-based (no API key)

## 계획 (write_todos)
- [completed] 마감이 임박한 대회·해커톤부터 확인한다 (deadline_watcher) — deadline_watcher: 14건 확인
- [completed] 오늘 남은 제출 기회와 현재 점수·순위를 확인한다 (budget_tracker) — budget_tracker: 18건 확인
- [completed] 오늘의 정기 작업(커뮤니티 활동 등)을 확인한다 (community_checker) — community_checker: 1건 확인
- [completed] 우선순위가 정해진 오늘의 체크리스트를 만든다 — 체크리스트 4건
- [completed] 외부로 나가는 행동(제출·게시)은 승인 게이트를 거친다 — 승인 요청 1건 처리

## 오늘의 체크리스트 (마감 임박 순)
1. Enveda CASMI26 Molecule ID — 마감까지 20시간 · 오늘 제출 4회 남음
2. Europe-Asia Quantum Bridge Hackathon 2027 — D-6 · 부족한 것: resume_or_linkedin_link
3. LangChain Personal Agent Hackathon — D-7 · 부족한 것: demo_video, public_repo
4. AWS Builder Center 커뮤니티 댓글/좋아요 — 11:00 지남, 아직 안 됨

## 승인 게이트
- post_comment → aws-builder-community: AWS Builder Center 커뮤니티 댓글/좋아요 댓글 초안을 게시할까요?
  - 근거: 정기 작업이 11:00를 넘겼고 아직 완료되지 않았습니다. 게시 전 승인이 필요합니다.
  - 결정: waiting (no approval given; agent waits)

## 실행한 것 / 기다리는 것
- 대기: 대기 중: AWS Builder Center 커뮤니티 댓글/좋아요 댓글 초안을 게시할까요? (결정: waiting)

## 출처
- 대회 마감·점수: data/competitions_sample.json
- 해커톤 마감: data/hackathons_sample.json
- 정기 작업·정책: data/user_profile_sample.json
