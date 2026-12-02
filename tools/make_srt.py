"""단어 타임스탬프 → 문장 단위 자막(.srt).

- 문장 하나 = 자막 하나. 긴 문장만 비슷한 길이로 나누고(쉼표·쉼 뒤 우선), 짧은 꼬리를 만들지 않습니다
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
    """문장 단위로 묶고, 긴 문장만 비슷한 길이로 나눔 (쉼표·쉼 뒤를 우선). 짧은 꼬리 없음"""
    text = lambda ws: " ".join(w["w"] for w in ws)
    sents, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if nxt is None or re.search(r"[.?!]$", w["w"]) or nxt["s"] - w["e"] > 0.8:
            sents.append(cur)
            cur = []
    out = []
    for s in sents:
        n = len(text(s))
        if n <= max_chars * 1.3 or len(s) < 4:
            out.append(s)
            continue
        parts = -(-n // max_chars)  # 올림
        target = n / parts
        start = 0
        for p in range(parts - 1):
            best, best_score = None, None
            for j in range(start + 1, len(s) - 1):  # j 단어 뒤에서 자르기
                left = len(text(s[start:j + 1]))
                score = abs(left - target)
                if re.search(r",$", s[j]["w"]) or s[j + 1]["s"] - s[j]["e"] > 0.25:
                    score -= target * 0.35
                if best_score is None or score < best_score:
                    best, best_score = j, score
            if best is None:
                break
            out.append(s[start:best + 1])
            start = best + 1
        out.append(s[start:])
    return out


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
