"""다시 말한 곳(재녹음·더듬음) 후보 찾기.

받아쓰기(Whisper)는 같은 말을 두 번 하면 한 번으로 합쳐 적는 일이 많습니다.
그래서 두 가지로 확인합니다.
  1) 글자 비교: 짧은 쉼으로 나눈 구절끼리 비교해, 앞 구절이 뒤 구절의 앞부분과 같으면 '다시 말함'
  2) 구간 재받아쓰기(--deep): 쉼으로 나눈 구간을 하나씩 따로 받아써서, 전체 받아쓰기보다 글자가 많거나
     같은 말이 반복되면 후보로 표시 (1번이 놓치는 경우를 잡습니다)

사용:
  python tools/find_retakes.py 녹음.mp3 녹음.words.json            # → 녹음.cuts.json (제안) + 화면 출력
  python tools/find_retakes.py 녹음.mp3 녹음.words.json --deep     # 구간 재받아쓰기까지

결과는 '제안'입니다. 사람이(또는 클로드 코드가 소리 크기를 보며) 확인한 뒤 cuts.json을 확정하세요.
원칙: 같은 말을 두 번 했으면 **뒤에 말한 것**을 남깁니다.
"""
import argparse, difflib, json, pathlib, re, subprocess

norm = lambda s: re.sub(r"[^0-9a-zA-Z가-힣]", "", s)


def phrases(words, gap=0.3):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if nxt is None or nxt["s"] - w["e"] >= gap or re.search(r"[.?!]$", w["w"]):
            out.append({"s": cur[0]["s"], "e": cur[-1]["e"], "t": " ".join(x["w"] for x in cur)})
            cur = []
    return out


def word_repeats(words):
    """연달아 같은 말(1~8단어)을 두 번 한 곳: '어떤 순서로 보면 / 어떤 순서로 보면 되는지'"""
    found, i = [], 0
    while i < len(words):
        hit = None
        for k in range(8, 0, -1):
            if i + 2 * k > len(words):
                continue
            a = norm("".join(w["w"] for w in words[i:i + k]))
            b = norm("".join(w["w"] for w in words[i + k:i + 2 * k]))
            if len(a) >= 2 and difflib.SequenceMatcher(None, a, b[:len(a)]).ratio() >= 0.8:
                hit = k
                break
        if hit:
            first, again = words[i], words[i + hit]
            said = " ".join(w["w"] for w in words[i:i + hit])
            found.append({"cut": [round(first["s"] - 0.05, 2), round(again["s"] - 0.05, 2)],
                          "why": f"'{said}' 를 연달아 두 번 말함 → 뒤의 것을 남김"})
            i += hit
        else:
            i += 1
    return found


def text_repeats(ph):
    found = []
    for i, a in enumerate(ph):
        na = norm(a["t"])
        if len(na) < 3:
            continue
        for b in ph[i + 1:i + 4]:
            if b["s"] - a["e"] > 8:
                break
            nb = norm(b["t"])
            head = nb[:len(na)]
            if difflib.SequenceMatcher(None, na, head).ratio() >= 0.75:
                found.append({"cut": [round(a["s"] - 0.05, 2), round(b["s"] - 0.05, 2)],
                              "why": f"'{a['t']}' 를 뒤에서 다시 말함 → 뒤의 것을 남김"})
                break
    return found


def silences(audio, db=-38, d=0.2):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", audio, "-af", f"silencedetect=noise={db}dB:d={d}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(v) for v in re.findall(r"silence_start: ([0-9.]+)", err)]
    en = [float(v) for v in re.findall(r"silence_end: ([0-9.]+)", err)]
    return list(zip(st, en))


def deep_check(audio, words):
    import numpy as np
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", audio, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"])
    x = np.frombuffer(raw, dtype=np.float32)
    try:
        import mlx_whisper
        tr = lambda clip: mlx_whisper.transcribe(clip, path_or_hf_repo="mlx-community/whisper-large-v3-turbo",
                                                 language="ko", condition_on_previous_text=False)["text"]
    except ImportError:
        from faster_whisper import WhisperModel
        m = WhisperModel("large-v3-turbo", compute_type="int8")
        tr = lambda clip: " ".join(seg.text for seg in m.transcribe(clip, language="ko", condition_on_previous_text=False)[0])
    spans, t = [], 0.0
    for a, b in silences(audio):
        if a > t:
            spans.append((t, a))
        t = b
    spans.append((t, len(x) / 16000))
    found = []
    for a, b in spans:
        if b - a < 0.3:
            continue
        got = norm(tr(x[int(max(0, a - 0.08) * 16000):int((b + 0.08) * 16000)]))
        ref = norm(" ".join(w["w"] for w in words if w["s"] < b and w["e"] > a + 0.05))
        rep = re.search(r"(.{2,})\1", got)
        if len(got) > len(ref) + 1 or (rep and not re.search(r"(.{2,})\1", ref)):
            found.append({"check": [round(a, 2), round(b, 2)], "heard": got, "transcript": ref,
                          "why": "따로 받아쓰니 글자가 더 많거나 반복이 들림 → 이 구간을 들어 보고 앞의 것을 자르기"})
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("words")
    ap.add_argument("--deep", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    words = json.loads(pathlib.Path(a.words).read_text(encoding="utf-8"))["words"]
    cuts = word_repeats(words)
    for c in text_repeats(phrases(words)):  # 쉼을 두고 다시 말한 경우
        if not any(abs(c["cut"][0] - x["cut"][0]) < 0.5 for x in cuts):
            cuts.append(c)
    sil = silences(a.audio, d=0.1)
    for c in cuts:  # 받아쓰기 시간은 대략적이라, 실제 쉼(무음) 경계에 맞춘다
        s0, s1 = c["cut"]
        st = [x for x, _ in sil if abs(x - s0) <= 0.5]
        en = [y for _, y in sil if s1 - 0.3 <= y <= s1 + 1.6]
        if st:
            c["cut"][0] = round(min(st, key=lambda x: abs(x - s0)), 2)
        if en:
            c["cut"][1] = round(max(en) - 0.03, 2)
    res = {"cuts": sorted(cuts, key=lambda c: c["cut"][0])}
    if a.deep:
        res["check"] = deep_check(a.audio, words)
    out = pathlib.Path(a.out or pathlib.Path(a.audio).with_suffix(".cuts.json"))
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for c in res["cuts"]:
        print(f"자르기 제안 {c['cut'][0]:7.2f}–{c['cut'][1]:7.2f}  {c['why']}")
    for c in res.get("check", []):
        print(f"확인 필요   {c['check'][0]:7.2f}–{c['check'][1]:7.2f}  들림: {c['heard']} | 받아쓰기: {c['transcript']}")
    print(f"→ {out}  (제안 {len(res['cuts'])}개, 확인 필요 {len(res.get('check', []))}개)")


if __name__ == "__main__":
    main()
