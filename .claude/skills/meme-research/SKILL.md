---
name: meme-research
description: 실시간 인터넷 밈(한국·글로벌)을 웹에서 조사해 README.md 규칙대로 data/YYYY-MM-DD.md와 .json에 저장하고, GitHub YANGWANSOO/meme-agent에 커밋·푸시한다. "밈 조사해줘", "이번 주 밈 업데이트", "요즘 뜨는 밈 찾아서 올려줘", 예약된 주간 밈 조사처럼 새 밈 조사·기록 요청이면 항상 사용한다. 조사 규칙(README.md) 자체만 고치는 요청이나 기존 보고서를 읽기만 하는 질문에는 쓰지 않는다.
---

# 밈 조사 → 저장 → 푸시

저장소 루트(이 스킬이 있는 `meme-agent` 폴더)에서 작업한다.

## 1. 준비
1. `git pull --rebase`로 최신 상태를 받는다.
2. `README.md`를 읽는다. 조사 범위, 기록 기준, 기록 항목, 제외 대상, 저장 형식은 모두 README.md를 따른다.
3. `data/`에서 가장 최근 보고서(.json)를 읽는다. 기존 밈 목록과 `candidates`를 이번 조사에서 다시 확인할 대상으로 삼는다.
4. 오늘 날짜(YYYY-MM-DD)로 파일 이름을 정한다. 같은 이름이 있으면 `-2`, `-3`을 붙인다.

## 2. 조사
- WebSearch를 여러 개 한 번에 보낸다. 최신성이 중요하므로 `extended` 모드를 쓴다. 최소한 다음을 포함한다.
  - 글로벌: "trending memes <이번 달 연도>", "TikTok trending sounds this week", "Know Your Meme trending"
  - 한국: "요즘 유행하는 밈 <연도>년 <월>월", "<월>월 밈 트렌드 숏폼", "커뮤니티 유행어 <연도>"
  - 이전 보고서의 밈·후보 이름별 확인 검색
- 유력한 밈은 이름으로 따로 검색해 기원과 출처를 확인한다. 필요하면 브라우저나 web-fetch로 페이지를 직접 읽는다.
- 검색 결과 요약만 믿지 말고, 밈마다 실제 출처 URL을 붙인다. 날짜가 조사 기간(최근 7일) 밖이면 제외하거나 "지속 유행"으로 표시한다.

## 3. 분류
- README의 기록 기준을 2가지 이상 충족 → `memes`
- 충족 못 했지만 다음에 볼 만함 → `candidates` (보류 이유 포함)
- 기간·지역 밖이거나 제외 대상 → `excluded` (이유만 짧게)
- 이전 보고서에 있던 밈은 상태(신규/상승/정점/하락/지속 유행)를 갱신해 다시 적는다.

## 4. 저장
- `data/<날짜>.json`: README의 JSON 형식 그대로. 저장 후 다음으로 문법을 확인한다.
  `python -c "import json,sys;json.load(open(sys.argv[1],encoding='utf-8'))" data/<날짜>.json`
- `data/<날짜>.md`: 기존 보고서와 같은 구성(요약, 기록한 밈 표, 후보, 제외한 항목, 다음 조사 때 할 일). 출처는 마크다운 링크로 적는다.
- 출처 문장을 길게 옮기지 말고 요약한다. 이전 날짜 파일은 고치지 않는다.

## 5. 커밋·푸시 (사용자가 미리 허락함, 묻지 않고 진행)
```bash
git add data/
git commit -m "data: meme report <날짜>" -m "Co-Authored-By: Claude <noreply@anthropic.com>"
git push origin main
```
- 푸시가 거절되면 `git pull --rebase` 후 한 번 더 푸시한다. 그래도 실패하면 멈추고 원인을 보고한다.
- `--force`는 절대 쓰지 않는다. `data/` 밖 파일은 이 단계에서 커밋하지 않는다.

## 6. 사이트 반영 확인
- 모아보기 사이트 https://yangwansoo.github.io/meme-agent/ 는 `data/*.json`을 그대로 읽으므로 푸시만 하면 1~2분 뒤 반영된다. 별도 작업은 없다.
- JSON 키 이름이나 지역·상태 값을 README 형식과 다르게 쓰지 않는다. 형식을 바꿔야 하면 `index.html`도 같이 고친다.

## 7. 보고
사용자에게 짧게 알린다: 기록한 밈 수와 이름, 상태가 바뀐 밈, 후보 수, 조사 한계(직접 확인 못 한 플랫폼 등), 모아보기 사이트 주소, GitHub 커밋 링크(`https://github.com/YANGWANSOO/meme-agent/commit/<해시>`).
