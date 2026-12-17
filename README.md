# 대회 비서 (Contest Secretary)

한 사람을 위한 개인 에이전트입니다. Kaggle 대회 9개와 해커톤 여러 개를 동시에
뛰는 취업준비생(AI 엔지니어 지망, 솔로 참가)이 매일 확인해야 하는 마감일,
하루 제출 기회, 점수·순위, 정기 작업을 한곳에서 챙기고, **제출이나 게시처럼
밖으로 나가는 행동은 반드시 승인을 받은 뒤에만** 합니다.

LangChain Personal Agent Hackathon (제출 마감 2026-12-21 20:00 KST) 출품작입니다.

## 핵심 판단 두 가지

1. **도와주는 순간** — 마감이 내일인 대회를 아침 브리핑 맨 위에 올리고,
   오늘 남은 제출 기회와 부족한 준비물까지 함께 보여줍니다.
2. **기다리는 순간** — 검증된 개선이 있어도, 정기 작업이 늦었어도,
   승인 없이는 제출하지도 게시하지도 않고 기다립니다. 할 일이 없는 날에는
   조용히 종료합니다.

## 구조 (Deep Agents 패턴)

```
run_demo.py                  시나리오 실행 CLI
agent/
  contest_secretary.py       메인 에이전트: 계획 → 위임 → 종합 → 승인 게이트
  planner.py                 write_todos 방식 계획 도구 (상태 이력 포함)
  subagents.py               서브에이전트 3개
                               - deadline_watcher   마감 감시
                               - budget_tracker     제출 기회·점수 추적
                               - community_checker  정기 작업 확인
  tools.py                   도구: 마감/제출 기회/점수/정기 작업 조회, 제출 노트 초안
  approval.py                human-in-the-loop 승인 게이트 (기본값: 대기)
  mock_llm.py                API 키 없이 도는 결정적 mock 모델 (규칙 공개)
  deepagents_adapter.py      실제 LangChain Deep Agents 연결 (선택)
  trace.py                   실행 기록(JSON + Markdown) 작성
data/
  competitions_sample.json   Kaggle 대회 9개 샘플 (마감·한도·점수·순위)
  hackathons_sample.json     해커톤 마감 샘플
  user_profile_sample.json   개인화 프로필·정책 (연락처 정보 없음)
runs/                        실제 실행으로 생성된 실행 기록 7건
tests/test_secretary.py      스모크 테스트 6건
WRITEUP.md                   10페이지 분량 write-up 초안
```

## 실행 방법

의존성도 API 키도 필요 없습니다 (Python 3.10+ 표준 라이브러리만 사용).

```bash
cd langchain-project

# 전체 시나리오 실행 + 실행 기록 생성 (runs/ 아래)
python3 run_demo.py --all

# 개별 시나리오
python3 run_demo.py --scenario morning_briefing    # 아침 브리핑
python3 run_demo.py --scenario deadline_alert      # 정기 작업 지남 → 승인 요청
python3 run_demo.py --scenario approval_request    # 승인 없어 기다리는 순간
python3 run_demo.py --scenario approval_request --approve   # 승인 후 실행
python3 run_demo.py --scenario approval_request --decline   # 거절됨 → 취소, 다시 묻지 않음
python3 run_demo.py --scenario approval_request --interactive  # 터미널에서 직접 승인
python3 run_demo.py --scenario weekly_review
python3 run_demo.py --scenario quiet_day           # 조용히 종료하는 날

# 테스트
python3 -m unittest discover -s tests -v
```

각 실행은 `runs/<날짜_시각>_<시나리오>.json`(계획 이력·서브에이전트
발견·승인 결정 전체)과 같은 이름의 `.md`(사람이 읽는 브리핑)를 남깁니다.
시나리오마다 샘플 시계가 고정돼 있어 같은 입력이면 같은 기록이 나옵니다.

## 실제 모델로 돌리기 (선택)

`agent/deepagents_adapter.py`가 같은 도구·서브에이전트·승인 인터럽트를
LangChain Deep Agents 그래프로 조립합니다.

```bash
pip install deepagents langchain-anthropic   # 또는 langchain-openai
export ANTHROPIC_API_KEY=...                 # 또는 OPENAI_API_KEY
python3 -c "from pathlib import Path; from agent.deepagents_adapter import build_deep_agent; agent = build_deep_agent(Path('data')); print(agent.invoke({'messages': [{'role': 'user', 'content': '오늘 브리핑해줘'}]}))"
```

## 정책 (개인화 규칙)

`data/user_profile_sample.json`의 정책이 에이전트 판단을 지배합니다.

- 마감 임박 대회부터 최우선
- 하루 제출 기회는 검증된 개선에만 사용 (쿼터 채우기용 반복 제출 금지)
- 승인 없는 제출·게시 금지
- 할 일이 없으면 조용히 종료
- 모든 브리핑 항목에 출처 표기

## 알려진 한계

- 샘플 데이터 기반입니다. 실제 Kaggle API·커뮤니티 스레드 연동은 도구
  시그니처만 맞춰 둔 상태로, 연동 자체는 다음 단계입니다.
- mock 모델은 규칙 기반이라 표현이 정형화돼 있습니다. 실제 모델 연결 시
  같은 구조에서 자연어 브리핑으로 바뀝니다.
- 승인 게이트는 단일 사용자 전제입니다. 팀 단위 승인 흐름은 없습니다.
