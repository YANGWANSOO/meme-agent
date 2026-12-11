"""data/*.json 조사 결과를 검증하고, 통과하면 outputs/outputs.md를 만든다.

사용법 (저장소 루트에서):
  python scripts/build_outputs.py          검증 후 outputs/outputs.md 생성
  python scripts/build_outputs.py --check  검증만 (파일을 쓰지 않음)
검증에 실패하면 오류 목록을 출력하고 종료 코드 1로 끝나며 outputs.md를 쓰지 않는다.
outputs/outputs.md는 이 스크립트가 매번 새로 쓰므로 손으로 고치지 않는다.
"""
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "outputs" / "outputs.md"
NAME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:-(\d+))?\.json$")
WINDOW_DAYS = 7

# 게시일 규칙(README 4-1)이 생기기 전 보고서: 검증하지 않고 경고만 한다.
LEGACY_REPORTS = {"2026-12-11", "2026-12-11-2", "2026-12-11-3"}

# 보조 출처(정리글·백과·순위/집계 사이트·블로그). 첫 번째 출처로 쓸 수 없다. 도메인 끝부분으로 비교한다.
SECONDARY_DOMAINS = {
    # 밈 백과·위키·아카이브
    "namu.wiki", "knowyourmeme.com", "meme.com", "catchmeme.com", "memenews.kr",
    # 트렌드 뉴스레터·정리 매체
    "careet.net", "letter.wepick.kr", "maily.so", "gogumafarm.kr", "moamoang.co.kr",
    # 순위·트렌드 집계 사이트
    "virlo.ai", "sosial.app", "napoleoncat.com", "socialbee.com", "growthcurve.co", "on4t.com",
    "oakgen.ai", "routenote.com", "trends.bbnpost.com",
    # 정리 블로그·밈 모음
    "thunderdungeon.com", "cheezburger.com", "brobible.com",
    "filmora.wondershare.kr", "filmora.wondershare.com", "edimakor.hitpaw.kr",
    # 블로그 플랫폼
    "tistory.com", "blog.naver.com", "brunch.co.kr", "medium.com", "substack.com", "note.com", "github.io",
}


def report_key(path):
    m = NAME_RE.match(path.name)
    return (m.group(1), int(m.group(2) or 1))


def cell(text):
    """표 칸에 넣을 수 있게 줄바꿈과 | 를 정리한다."""
    return str(text or "").replace("\n", " ").replace("|", "\\|").strip()


def urls(sources):
    """출처를 전체 주소 그대로, 한 줄에 하나씩 적는다."""
    return [f"<{u}>" for u in sources or [] if str(u).startswith(("http://", "https://"))]


def is_url(u):
    return isinstance(u, str) and urlparse(u).scheme in ("http", "https") and bool(urlparse(u).netloc)


def is_secondary(u):
    host = urlparse(u).netloc.lower().split(":")[0]
    return any(host == d or host.endswith("." + d) for d in SECONDARY_DOMAINS)


def parse_date(text):
    try:
        return date.fromisoformat(str(text))
    except ValueError:
        return None


def validate(stem, d):
    """README 규칙대로 보고서 하나를 검사하고 오류 문장 목록을 돌려준다."""
    errors = []
    report_date = parse_date(d.get("date"))
    if not report_date:
        return [f"date 값이 YYYY-MM-DD 형식이 아님: {d.get('date')!r}"]
    oldest = report_date - timedelta(days=WINDOW_DAYS)

    for m in d.get("memes", []):
        name = m.get("name") or "(이름 없음)"
        sources = m.get("sources") or []
        if not sources:
            errors.append(f"[밈] {name}: 출처 URL이 없음")
        bad = [u for u in sources if not is_url(u)]
        if bad:
            errors.append(f"[밈] {name}: http(s) 주소가 아닌 출처 {bad}")
        elif sources and is_secondary(sources[0]):
            errors.append(f"[밈] {name}: 첫 번째 출처가 보조 출처임 ({sources[0]}). 날짜가 보이는 1차 출처를 맨 앞에 두거나 후보로 옮길 것")
        pd = m.get("published_date")
        pdate = parse_date(pd) if pd else None
        if not pd:
            errors.append(f"[밈] {name}: published_date가 비어 있음 → 후보로 옮길 것")
        elif not pdate:
            errors.append(f"[밈] {name}: published_date 형식이 틀림 ({pd!r}, YYYY-MM-DD)")
        elif pdate > report_date:
            errors.append(f"[밈] {name}: published_date {pd}가 조사일 {report_date}보다 미래")
        elif pdate < oldest:
            errors.append(f"[밈] {name}: published_date {pd}가 최근 {WINDOW_DAYS}일({oldest}~{report_date}) 밖 → 후보로 옮길 것")

    for c in d.get("candidates", []):
        name = c.get("name") or "(이름 없음)"
        sources = c.get("sources") or []
        if not sources or not all(is_url(u) for u in sources):
            errors.append(f"[후보] {name}: 출처 URL이 없거나 http(s) 주소가 아님")
        if c.get("published_date") and not parse_date(c["published_date"]):
            errors.append(f"[후보] {name}: published_date 형식이 틀림 ({c['published_date']!r})")

    for u in d.get("unreachable", []):
        if not u.get("site") or not u.get("reason"):
            errors.append(f"[확인 못 함] 사이트 이름(site)이나 이유(reason)가 빠짐: {u}")
    return errors


def main():
    check_only = "--check" in sys.argv[1:]
    files = sorted((p for p in DATA.glob("*.json") if NAME_RE.match(p.name)), key=report_key)
    if not files:
        raise SystemExit("data/ 에 조사 결과 JSON이 없습니다.")
    reports = [(p, json.loads(p.read_text(encoding="utf-8"))) for p in files]
    latest_path, latest = reports[-1]

    # 검증은 최신 보고서에만 한다. 지난 보고서는 이미 기록된 것이라 고치지 않는다.
    if latest_path.stem in LEGACY_REPORTS:
        print(f"경고: {latest_path.stem}은(는) 게시일 규칙 이전 보고서라 검증하지 않습니다.")
    else:
        errors = validate(latest_path.stem, latest)
        if errors:
            print(f"검증 실패: data/{latest_path.name} ({len(errors)}건). outputs.md를 만들지 않았습니다.")
            for e in errors:
                print("  - " + e)
            sys.exit(1)
        print(f"검증 통과: data/{latest_path.name}")
    if check_only:
        return
    stem = latest_path.stem
    memes = latest.get("memes", [])
    kr = [m for m in memes if m.get("region") == "한국"]
    gl = [m for m in memes if m.get("region") != "한국"]
    cands = latest.get("candidates", [])

    L = []
    L.append("# 밈 조사 결과 모아보기")
    L.append("")
    L.append("> `scripts/build_outputs.py`가 `data/`의 조사 결과로 자동 생성하는 파일입니다. 직접 고치지 마세요.")
    L.append("")
    L.append(f"**최신 조사: {stem}** · 기록 {len(memes)}건 (한국 {len(kr)} · 글로벌 {len(gl)}) · 후보 {len(cands)}건 · "
             f"[상세 보고서](../data/{stem}.md)")
    L.append("")

    L.append("## 한눈에 보기")
    L.append("")
    L.append("| 이름 | 지역 | 유형 | 상태 | 게시일 | 플랫폼 |")
    L.append("|---|---|---|---|---|---|")
    for m in kr + gl:
        L.append(f"| {cell(m.get('name'))} | {cell(m.get('region'))} | {cell(m.get('type'))} | "
                 f"{cell(m.get('status'))} | {cell(m.get('published_date') or '-')} | "
                 f"{cell(', '.join(m.get('platforms', [])))} |")
    L.append("")

    for title, group in (("한국 밈", kr), ("글로벌 밈", gl)):
        L.append(f"## {title} ({len(group)}건)")
        L.append("")
        if not group:
            L.append("이번 조사에서 기록한 항목이 없습니다.")
            L.append("")
        for m in group:
            L.append(f"### {m.get('name')}")
            L.append(f"- **상태**: {m.get('status')} · **유형**: {m.get('type')} · **플랫폼**: {', '.join(m.get('platforms', []))}")
            L.append(f"- **설명**: {m.get('description')}")
            L.append(f"- **기원**: {m.get('origin') or '확인 안 됨'}")
            if m.get("published_date"):
                L.append(f"- **게시일**: {m['published_date']} (첫 번째 출처 기준)")
            L.append("- **출처**:")
            L.extend(f"  - {u}" for u in urls(m.get("sources")))
            L.append("")

    L.append(f"## 후보 ({len(cands)}건, 기록 기준 미충족)")
    L.append("")
    if not cands:
        L.append("후보가 없습니다.")
        L.append("")
    for c in cands:
        L.append(f"### {c.get('name')} ({c.get('region', '')})")
        L.append(f"- **보류 이유**: {c.get('reason')}")
        L.append("- **출처**:")
        src = urls(c.get("sources"))
        if src:
            L.extend(f"  - {u}" for u in src)
        else:
            L.append("  - (출처 없음: 규칙 위반, 다음 조사에서 보완)")
        L.append("")

    excluded = latest.get("excluded", [])
    if excluded:
        L.append("## 제외한 항목")
        L.append("")
        L.extend(f"- **{e.get('name')}**: {e.get('reason')}" for e in excluded)
        L.append("")

    unreachable = latest.get("unreachable", [])
    if unreachable:
        L.append("## 확인 못 한 사이트")
        L.append("")
        L.append("| 사이트 | 이유 | 대체 출처 | 주소 |")
        L.append("|---|---|---|---|")
        for u in unreachable:
            L.append(f"| {cell(u.get('site'))} | {cell(u.get('reason'))} | {cell(u.get('alternative') or '없음')} | "
                     f"{cell(u.get('url'))} |")
        L.append("")

    if latest.get("notes"):
        L.append(f"> 조사 메모: {cell(latest['notes'])}")
        L.append("")

    # 지금까지 기록된 모든 밈: 처음 기록된 조사와 가장 최근 상태
    history = {}
    for p, d in reports:
        for m in d.get("memes", []):
            h = history.setdefault(m.get("name"), {"region": m.get("region"), "first": p.stem})
            h["last"], h["status"] = p.stem, m.get("status")
    L.append(f"## 지금까지 기록된 밈 ({len(history)}건)")
    L.append("")
    L.append("| 이름 | 지역 | 처음 기록 | 마지막 기록 | 마지막 상태 |")
    L.append("|---|---|---|---|---|")
    for name, h in sorted(history.items(), key=lambda kv: kv[1]["last"], reverse=True):
        L.append(f"| {cell(name)} | {cell(h['region'])} | {h['first']} | {h['last']} | {cell(h['status'])} |")
    L.append("")

    L.append("## 지난 조사 보고서")
    L.append("")
    for p, d in reversed(reports):
        L.append(f"- [{p.stem}](../data/{p.stem}.md) · 기록 {len(d.get('memes', []))}건 · 후보 {len(d.get('candidates', []))}건")
    L.append("")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} from {len(reports)} reports (latest {stem})")


if __name__ == "__main__":
    main()
