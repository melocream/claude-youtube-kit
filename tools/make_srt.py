"""단어 타임스탬프 → 문장 단위 자막(.srt).

- 문장 끝(. ? !)에서 끊고, 한 줄이 너무 길면 쉼표·쉼에서 나눕니다
- 한두 단어짜리 꼬리는 앞 줄에 붙입니다
- 고유명사 표기 사전(--fix)으로 받아쓰기 오타를 고칩니다. 예: {"기톱": "깃허브", "클로드코드": "클로드 코드"}

사용:
  python tools/make_srt.py narration.words.json --out narration.srt --fix fix.json --max 22
※ 편집(cut_audio.py)한 음성을 다시 받아쓴 words.json을 넣어야 시간이 맞습니다.
"""
import argparse, json, pathlib, re


def fmt(t):
    h, r = divmod(max(0.0, t), 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def chunks(words, max_chars):
    out, cur = [], []
    length = lambda ws: len(" ".join(w["w"] for w in ws))
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        end_sent = bool(re.search(r"[.?!]$", w["w"]))
        soft = bool(re.search(r",$", w["w"])) or (nxt is not None and nxt["s"] - w["e"] > 0.35)
        if nxt is None or end_sent or (length(cur) >= max_chars * 0.6 and soft) or length(cur) >= max_chars:
            out.append(cur)
            cur = []
    merged = []
    for c in out:  # 짧은 꼬리는 앞 줄에
        if merged and len(" ".join(w["w"] for w in c)) <= 4 and not re.search(r"[.?!]$", merged[-1][-1]["w"]):
            merged[-1] += c
        else:
            merged.append(c)
    return merged


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("words")
    ap.add_argument("--out")
    ap.add_argument("--fix", help="표기 사전 JSON")
    ap.add_argument("--max", type=int, default=22, help="한 줄 최대 글자 수")
    a = ap.parse_args()
    words = json.loads(pathlib.Path(a.words).read_text(encoding="utf-8"))["words"]
    fix = json.loads(pathlib.Path(a.fix).read_text(encoding="utf-8")) if a.fix else {}
    lines = []
    for n, c in enumerate(chunks(words, a.max), 1):
        text = " ".join(w["w"] for w in c)
        for k, v in fix.items():
            text = text.replace(k, v)
        lines.append(f"{n}\n{fmt(c[0]['s'])} --> {fmt(c[-1]['e'])}\n{text}\n")
    out = pathlib.Path(a.out or pathlib.Path(a.words).with_suffix("").with_suffix(".srt"))
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"자막 {len(lines)}줄 → {out}")


if __name__ == "__main__":
    main()
