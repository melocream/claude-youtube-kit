"""녹음 편집: 자를 구간 삭제 + 긴 쉼 줄이기 + 컷마다 짧은 크로스페이드 + 유튜브 음량(-14 LUFS).

사용:
  python tools/cut_audio.py 녹음.mp3 녹음.words.json --cuts 녹음.cuts.json --out narration.wav

cuts.json 형식: {"cuts": [{"cut": [시작초, 끝초]}, ...]}  또는  [[시작, 끝], ...]
출력:
  narration.wav       편집된 음성
  narration.edit.json 원본 시간 → 편집 시간 매핑 (영상도 같은 구간으로 자를 때 사용)
"""
import argparse, json, pathlib, subprocess, wave
import numpy as np

SR = 48000


def load_cuts(p):
    if not p:
        return []
    d = json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    items = d["cuts"] if isinstance(d, dict) else d
    return [tuple(c["cut"] if isinstance(c, dict) else c[:2]) for c in items]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("words")
    ap.add_argument("--cuts")
    ap.add_argument("--max-gap", type=float, default=0.3, help="이보다 긴 쉼은 이 길이로 줄임(초)")
    ap.add_argument("--fade", type=float, default=0.012)
    ap.add_argument("--out", default="narration.wav")
    a = ap.parse_args()

    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", a.audio, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"])
    x = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
    dur = len(x) / SR
    words = json.loads(pathlib.Path(a.words).read_text(encoding="utf-8"))["words"]

    remove = list(load_cuts(a.cuts))
    remove.append((0, max(0, words[0]["s"] - 0.2)))                 # 앞 공백(박수 포함)
    remove.append((min(dur, words[-1]["e"] + 0.5), dur))             # 끝 공백
    for w, n in zip(words, words[1:]):                               # 단어 사이 긴 쉼
        if n["s"] - w["e"] > a.max_gap:
            half = a.max_gap / 2
            remove.append((w["e"] + half, n["s"] - half))
    remove.sort()
    merged = []
    for s, e in remove:
        if e <= s:
            continue
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    keep, t = [], 0.0
    for s, e in merged:
        if s > t:
            keep.append((t, s))
        t = max(t, e)
    if t < dur:
        keep.append((t, dur))

    nf = int(a.fade * SR)
    ramp = np.linspace(0, 1, nf, dtype=np.float32)[:, None]
    out, mapping = np.zeros((0, 2), dtype=np.float32), []
    for s, e in keep:
        seg = x[int(s * SR):int(e * SR)].copy()
        if len(seg) < 2 * nf:
            continue
        if len(out) >= nf:
            start = (len(out) - nf) / SR
            out[-nf:] = out[-nf:] * (1 - ramp) + seg[:nf] * ramp
            out = np.concatenate([out, seg[nf:]])
        else:
            start = len(out) / SR
            out = np.concatenate([out, seg])
        mapping.append([round(s, 4), round(e, 4), round(start, 4)])

    dst = pathlib.Path(a.out)
    tmp = dst.with_suffix(".tmp.wav")
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(tmp), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", str(SR), str(dst)], check=True)
    tmp.unlink()
    dst.with_suffix(".edit.json").write_text(json.dumps({"keep": mapping, "duration": len(out) / SR}), encoding="utf-8")
    print(f"원본 {dur:.1f}초 → 편집 {len(out)/SR:.1f}초 (자른 구간 {len(load_cuts(a.cuts))}개) → {dst}")


if __name__ == "__main__":
    main()
