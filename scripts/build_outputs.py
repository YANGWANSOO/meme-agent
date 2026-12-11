"""data/*.json 조사 결과를 모아 outputs/outputs.md를 만든다.

사용법 (저장소 루트에서): python scripts/build_outputs.py
outputs/outputs.md는 이 스크립트가 매번 새로 쓰므로 손으로 고치지 않는다.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "outputs" / "outputs.md"
NAME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:-(\d+))?\.json$")


def report_key(path):
    m = NAME_RE.match(path.name)
    return (m.group(1), int(m.group(2) or 1))


def cell(text):
    """표 칸에 넣을 수 있게 줄바꿈과 | 를 정리한다."""
    return str(text or "").replace("\n", " ").replace("|", "\\|").strip()


def urls(sources):
    """출처를 전체 주소 그대로, 한 줄에 하나씩 적는다."""
    return [f"<{u}>" for u in sources or [] if str(u).startswith(("http://", "https://"))]


def main():
    files = sorted((p for p in DATA.glob("*.json") if NAME_RE.match(p.name)), key=report_key)
    if not files:
        raise SystemExit("data/ 에 조사 결과 JSON이 없습니다.")
    reports = [(p, json.loads(p.read_text(encoding="utf-8"))) for p in files]
    latest_path, latest = reports[-1]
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
    L.append("| 이름 | 지역 | 유형 | 상태 | 플랫폼 |")
    L.append("|---|---|---|---|---|")
    for m in kr + gl:
        L.append(f"| {cell(m.get('name'))} | {cell(m.get('region'))} | {cell(m.get('type'))} | "
                 f"{cell(m.get('status'))} | {cell(', '.join(m.get('platforms', [])))} |")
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
