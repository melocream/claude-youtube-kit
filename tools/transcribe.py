"""녹음 → 단어 타임스탬프(words.json).

맥(Apple Silicon)에 mlx-whisper가 있으면 그걸 쓰고, 없으면 faster-whisper를 씁니다.

사용:
  python tools/transcribe.py 녹음.mp3                          # → 녹음.words.json
  python tools/transcribe.py 녹음.mp3 --script 대본.md          # 대본의 🎙 줄을 힌트로 (고유명사 정확도↑)
  python tools/transcribe.py 녹음.mp3 --raw                     # 더듬음·반복을 지우지 않게 (다시 말한 곳 찾을 때)

출력 형식: {"words": [{"w": "단어", "s": 시작초, "e": 끝초}, ...], "segments": [...]}
"""
import argparse, json, pathlib, re

RAW_HINT = "음, 어, 그, 저기. 말을 더듬거나 같은 말을 반복한 부분도 들리는 그대로 적는다."


def script_hint(path: str) -> str:
    lines = []
    for l in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if "🎙" in l and not re.search(r"[🎙🎬]\s*[=:]", l):  # 범례 줄 제외
            lines.append(re.sub(r"^.*?🎙\s*", "", l).strip())
    return " ".join(lines)[:800]


def run_mlx(audio, lang, prompt, model):
    import mlx_whisper
    res = mlx_whisper.transcribe(audio, path_or_hf_repo=model or "mlx-community/whisper-large-v3-turbo", language=lang,
                                 word_timestamps=True, initial_prompt=prompt, condition_on_previous_text=False)
    segs = [{"s": s["start"], "e": s["end"], "t": s["text"].strip()} for s in res["segments"]]
    words = [{"w": w["word"].strip(), "s": round(w["start"], 3), "e": round(w["end"], 3)}
             for s in res["segments"] for w in s.get("words", [])]
    return segs, words


def run_faster(audio, lang, prompt, model):
    from faster_whisper import WhisperModel
    import subprocess, numpy as np
    # 오디오는 ffmpeg로 직접 디코드 (faster-whisper 내부 디코더의 버전 문제 회피)
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", audio, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"])
    pcm = np.frombuffer(raw, dtype=np.float32)
    m = WhisperModel(model or "large-v3-turbo", compute_type="int8")
    it, _ = m.transcribe(pcm, language=lang, word_timestamps=True, initial_prompt=prompt, condition_on_previous_text=False)
    segs, words = [], []
    for s in it:
        segs.append({"s": s.start, "e": s.end, "t": s.text.strip()})
        words += [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for w in (s.words or [])]
    return segs, words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--script", help="대본.md (🎙 줄을 힌트로 사용)")
    ap.add_argument("--raw", action="store_true", help="더듬음·반복을 그대로 받아쓰기")
    ap.add_argument("--lang", default="ko")
    ap.add_argument("--model", help="모델 이름 (기본: large-v3-turbo)")
    ap.add_argument("--out")
    a = ap.parse_args()
    prompt = RAW_HINT if a.raw else (script_hint(a.script) if a.script else None)
    try:
        import mlx_whisper  # noqa: F401
        segs, words = run_mlx(a.audio, a.lang, prompt, a.model)
        engine = "mlx-whisper"
    except ImportError:
        segs, words = run_faster(a.audio, a.lang, prompt, a.model)
        engine = "faster-whisper"
    out = pathlib.Path(a.out or pathlib.Path(a.audio).with_suffix(".words.json"))
    out.write_text(json.dumps({"segments": segs, "words": words}, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{engine}: 단어 {len(words)}개 → {out}")


if __name__ == "__main__":
    main()
