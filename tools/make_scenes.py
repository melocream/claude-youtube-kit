"""대본.md(🎬 화면 지시 + 🎙 대사) + 단어 타임스탬프(words.json) → 장면 표(scenes.json).

- 🎬 줄 하나 = 장면 하나. 그 아래 🎙 문장들이 장면의 시간이 됩니다
- 장면 시작 = 첫 🎙 문장의 첫 단어가 들리는 순간, 끝 = 다음 장면 시작
- 대본과 받아쓰기가 조금 달라도(오타·조사) 글자 정렬로 맞춥니다
- 🎬 문구로 장면 종류를 고릅니다
    숫자 카드: "숫자" 또는 따옴표 안이 숫자로 시작  예) 🎬 숫자 카드: "11배" 가장 싼 곳 vs 비싼 곳
    막대 차트: "막대"/"차트" + '이름 값 · 이름 값' 2개 이상  예) 🎬 막대 차트: 비용 A 1.7 · B 7.6 · C 19.1 (달러)
    이미지: "캡처"/"화면"/"이미지"/"사진" + 파일 이름  예) 🎬 화면 캡처: pricing.png "요금표" (스크롤)
            이미지 파일은 대본과 같은 폴더에 두세요(렌더 전에 my-video/public/ 으로 복사). 없으면 텍스트 카드로 바꾸고 경고합니다
            "스크롤"이 있으면 위→아래로 훑기, 없으면 천천히 확대
    그 외: 텍스트 카드 (따옴표 안 문구, 없으면 🎬 문구 그대로)
- 🎬 없이 🎙만 있는 대본이면 문장마다 텍스트 카드를 만듭니다

사용:
  python tools/make_scenes.py 대본.md narration.words.json --out scenes.json
※ 편집(cut_audio.py)한 음성을 다시 받아쓴 words.json을 넣어야 시간이 맞습니다.
"""
import argparse, difflib, json, pathlib, re

LEGEND = re.compile(r"[🎙🎬]\s*[=:]")
IMG_FILE = re.compile(r"([\w\-./가-힣]+\.(?:png|jpe?g|webp|gif))", re.I)
IMG_WORD = re.compile(r"캡처|캡쳐|화면|이미지|사진|screenshot|image", re.I)
QUOTE = re.compile(r"[\"“”'‘’「」『』]([^\"“”'‘’「」『』]+)[\"“”'‘’「」『』]")


def norm(s):
    return re.sub(r"[^0-9A-Za-z가-힣]", "", s).lower()


def parse_script(path):
    """→ [{"note": 🎬문구 또는 None, "lines": [🎙문장, ...]}]"""
    blocks = []
    for raw in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        l = raw.strip()
        if LEGEND.search(l):  # "🎙 = 읽는 문장 · 🎬 = 화면 지시" 같은 범례 줄
            continue
        if "🎬" in l:
            blocks.append({"note": l.split("🎬", 1)[1].strip(), "lines": []})
        elif "🎙" in l:
            text = re.sub(r"^\s*\d+\s*", "", l.split("🎙", 1)[1]).strip()
            if not text:
                continue
            if not blocks:
                blocks.append({"note": None, "lines": []})
            blocks[-1]["lines"].append(text)
    blocks = [b for b in blocks if b["lines"]]
    if blocks and all(b["note"] is None for b in blocks):  # 🎬 없는 대본 → 문장마다 장면
        blocks = [{"note": None, "lines": [t]} for b in blocks for t in b["lines"]]
    return blocks


def char_map(words):
    """받아쓰기 글자열과, 글자 위치 → 단어 번호"""
    chars, owner = [], []
    for i, w in enumerate(words):
        for c in norm(w["w"]):
            chars.append(c)
            owner.append(i)
    return "".join(chars), owner


def align_starts(blocks, words):
    """각 장면 첫 문장의 시작 시간(초). 정렬 실패한 장면은 None"""
    heard, owner = char_map(words)
    script, starts_at = "", []
    for b in blocks:
        starts_at.append(len(script))
        script += norm(" ".join(b["lines"]))
    sm = difflib.SequenceMatcher(None, script, heard, autojunk=False)
    pos = {}
    for a, b2, n in sm.get_matching_blocks():
        for k in range(n):
            pos[a + k] = b2 + k
    out = []
    for i, st in enumerate(starts_at):
        end = starts_at[i + 1] if i + 1 < len(starts_at) else len(script)
        hit = next((pos[j] for j in range(st, min(end, st + 40)) if j in pos), None)
        out.append(words[owner[hit]]["s"] if hit is not None else None)
    return out


WARN = []


def scene_of(note, lines, public=None):
    first = lines[0]
    if not note:
        return {"type": "text", "text": first}
    q = QUOTE.findall(note)
    f = IMG_FILE.search(note)
    if f and IMG_WORD.search(note):
        name = f.group(1)
        if public is None or (pathlib.Path(public) / name).exists():
            scene = {"type": "image", "src": name, "motion": "scroll" if re.search(r"스크롤|scroll", note, re.I) else "zoom"}
            if q:
                scene["caption"] = q[0]
            return scene
        WARN.append(f"이미지 없음: {pathlib.Path(public) / name} → 텍스트 카드로 대신함 (파일을 넣고 다시 실행하세요)")
        note = IMG_FILE.sub("", note)
        q = QUOTE.findall(note)
    body = re.sub(r"^[^:：]{0,12}[:：]\s*", "", note).strip()  # "숫자 카드:" 같은 머리말 제거
    if ("막대" in note or "차트" in note or "bar" in note.lower()) and "·" in body:
        parts = [p.strip() for p in body.split("·")]
        data, title = [], ""
        for i, p in enumerate(parts):
            m = list(re.finditer(r"(\S+)\s+(-?\d[\d,]*\.?\d*)", p))
            if not m:
                continue
            k, v = m[-1].group(1), float(m[-1].group(2).replace(",", ""))
            data.append([k, int(v) if v.is_integer() else v])
            if i == 0:
                title = p[: m[-1].start()].strip()
        unit = re.search(r"\(([^)]+)\)\s*$", body)
        if len(data) >= 2:
            if unit:
                title = f"{title} ({unit.group(1)})".strip()
            return {"type": "bar", "title": title or first[:20], "data": data}
    if ("숫자" in note) or (q and re.match(r"^[+\-−]?\d", q[0])):
        value = q[0] if q else (re.search(r"[+\-−]?\d[\d,.]*\s*[%배억만원달러개년]*", body) or [first[:8]])[0]
        label = QUOTE.sub("", body).strip(" ,·-") if q else ""
        return {"type": "number", "value": value.strip(), "label": label or first[:24]}
    if q:
        return {"type": "text", "text": q[0], **({"sub": q[1]} if len(q) > 1 else {})}
    return {"type": "text", "text": body or first}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script", help="대본.md")
    ap.add_argument("words", help="편집된 음성의 words.json")
    ap.add_argument("--out", default="scenes.json")
    ap.add_argument("--public", help="이미지 장면 파일이 있는 폴더 (기본: 대본과 같은 폴더)")
    ap.add_argument("--tail", type=float, default=0.6, help="마지막 단어 뒤 여유(초)")
    a = ap.parse_args()
    words = json.loads(pathlib.Path(a.words).read_text(encoding="utf-8"))["words"]
    if a.public is None:
        a.public = str(pathlib.Path(a.script).resolve().parent)
    blocks = parse_script(a.script)
    if not blocks:
        raise SystemExit("대본에서 🎙 줄을 찾지 못했습니다")
    starts = align_starts(blocks, words)
    # 정렬 실패한 장면은 앞뒤 사이를 고르게 나눔
    known = [(i, s) for i, s in enumerate(starts) if s is not None]
    if not known:
        raise SystemExit("대본과 받아쓰기를 맞추지 못했습니다 (언어·파일 확인)")
    for i, s in enumerate(starts):
        if s is None:
            prev = max([k for k in known if k[0] < i], default=(-1, 0.0), key=lambda k: k[0])
            nxt = min([k for k in known if k[0] > i], default=(len(starts), words[-1]["e"]), key=lambda k: k[0])
            starts[i] = prev[1] + (nxt[1] - prev[1]) * (i - prev[0]) / (nxt[0] - prev[0])
    starts[0] = 0.0
    total = round(words[-1]["e"] + a.tail, 2)
    scenes, missed = [], sum(1 for s in align_starts(blocks, words) if s is None)
    for i, b in enumerate(blocks):
        st = round(starts[i], 2)
        en = round(starts[i + 1], 2) if i + 1 < len(blocks) else total
        if en - st < 0.4:
            continue
        scenes.append({"start": st, "end": en, **scene_of(b["note"], b["lines"], a.public)})
    pathlib.Path(a.out).write_text(json.dumps(scenes, ensure_ascii=False, indent=2), encoding="utf-8")
    kinds = {}
    for s in scenes:
        kinds[s["type"]] = kinds.get(s["type"], 0) + 1
    print(f"장면 {len(scenes)}개 {kinds} · 길이 {total}초 → {a.out}" + (f" · 시간 추정 {missed}개(대본과 다르게 읽은 곳)" if missed else ""))
    for s in scenes:
        label = s.get("text") or s.get("value") or s.get("title") or s.get("src")
        print(f"  {s['start']:6.2f}–{s['end']:6.2f}  {s['type']:6s} {label}")
    for w in WARN:
        print("⚠️ ", w)


if __name__ == "__main__":
    main()
