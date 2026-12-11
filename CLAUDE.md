# meme-agent

실시간 인터넷 밈을 조사해 `data/`에 기록하고 GitHub(YANGWANSOO/meme-agent, 공개 저장소)에 올리는 프로젝트입니다.

## 핵심 규칙
- 조사 규칙의 원본은 [README.md](README.md)입니다. 조사 전에 항상 README.md를 읽고 그대로 따릅니다. 규칙을 바꿔야 하면 README.md를 고치고, 이 파일에 규칙을 따로 복사하지 않습니다.
- 밈 조사 요청("밈 조사해줘", "이번 주 밈 업데이트", 예약 실행 등)은 `meme-research` 스킬(`.claude/skills/meme-research/SKILL.md`)로 처리합니다.
- 조사 결과는 `data/YYYY-MM-DD.md`와 `data/YYYY-MM-DD.json` 두 파일로 저장합니다. 같은 날 두 번째 조사는 `-2`, `-3`을 붙이고 기존 파일을 덮어쓰지 않습니다.
- 이전 조사 파일은 수정하지 않습니다. 상태 변화(상승 → 정점 등)는 새 파일에 기록합니다.
- 기록하는 밈은 최근 7일 안의 `published_date`와 날짜가 보이는 1차 출처가 있어야 합니다(README 4-1). 열지 못한 사이트는 "확인 못 함"으로 남기고 대체 출처를 씁니다(README 4-2). `scripts/build_outputs.py` 검증에 실패하면 커밋하지 않고, 검증 규칙을 느슨하게 바꿔 통과시키지 않습니다.
- 결과는 웹사이트로 만들지 않고 `outputs/outputs.md`로 보여 줍니다. 조사 후 `python scripts/build_outputs.py`로 이 파일을 다시 만들고(손으로 고치지 않음), 보고할 때 이 파일 주소를 알립니다. JSON 형식을 바꾸면 스크립트도 같이 고칩니다.

## 자동 커밋·푸시
- 사용자는 조사 결과를 `main` 브랜치에 커밋하고 바로 푸시하는 것을 미리 허락했습니다. 조사가 끝나면 묻지 않고 커밋·푸시합니다.
- 이 허락은 `README.md`, `CLAUDE.md`, `data/`, `outputs/`, `scripts/`, `.claude/skills/` 안의 파일에만 해당합니다. 그 밖의 파일, 강제 푸시(`--force`), 브랜치 삭제, 히스토리 수정은 하지 않습니다.
- 커밋 메시지 형식: `data: meme report YYYY-MM-DD` (규칙 변경은 `docs: ...`).
- 공개 저장소이므로 토큰, 개인정보, 일반인 신상이 담긴 내용은 절대 커밋하지 않습니다.
- 푸시가 실패하면(인증, 충돌 등) 강제로 해결하지 말고 원인과 함께 사용자에게 알립니다. 원격에 새 커밋이 있으면 `git pull --rebase` 후 다시 푸시합니다.

## 환경
- 이 저장소의 git 작성자는 `YANGWANSOO` / GitHub noreply 이메일로 로컬 설정돼 있습니다.
- GitHub 인증은 `gh` CLI(YANGWANSOO 계정)를 씁니다.
