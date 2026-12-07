import inspect
import logging
import os
import re
import shutil
import subprocess
import tempfile
import threading
import traceback
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import soundfile as sf


class _HealthAccessFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        return "/health" not in record.getMessage()


logging.getLogger("uvicorn.access").addFilter(_HealthAccessFilter())


def _ensure_ffmpeg_on_path() -> Optional[str]:
    existing = shutil.which("ffmpeg")
    if existing:
        return existing
    try:
        import imageio_ffmpeg
        src_exe = imageio_ffmpeg.get_ffmpeg_exe()
        if src_exe and os.path.isfile(src_exe):
            shim_dir = Path(__file__).resolve().parent / ".venv" / "ffmpeg_bin"
            shim_dir.mkdir(parents=True, exist_ok=True)
            dst_exe = shim_dir / "ffmpeg.exe"
            if not dst_exe.exists() or dst_exe.stat().st_size != Path(src_exe).stat().st_size:
                shutil.copy2(src_exe, dst_exe)
            os.environ["PATH"] = str(shim_dir) + os.pathsep + os.environ.get("PATH", "")
            return str(dst_exe)
    except Exception as exc:
        print(f"[Oscil AI Sync] Warning: could not configure imageio-ffmpeg: {exc}")
    return None


FFMPEG_PATH = _ensure_ffmpeg_on_path()

import torch
import torchaudio
import whisper
import stable_whisper
from demucs.apply import apply_model
from demucs.pretrained import get_model as get_demucs_model
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

MODEL_NAME = (os.environ.get("OSCIL_WHISPER_MODEL") or "small").strip() or "small"
PORT = int(os.environ.get("OSCIL_SYNC_PORT") or "8787")

HAS_CUDA = torch.cuda.is_available()
DEVICE = "cuda" if HAS_CUDA else "cpu"
GPU_NAME = torch.cuda.get_device_name(0) if HAS_CUDA else "CPU"
# Only use fp16=True on RTX GPUs; GTX 16-series (e.g. GTX 1660) and CPU use fp16=False
USE_FP16 = bool(HAS_CUDA and ("RTX" in GPU_NAME.upper()))

app = FastAPI(title="Oscil Local AI Lyric Sync Helper", version="2.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_private_network_access_header(request: Request, call_next):
    response = await call_next(request)
    if request.headers.get("access-control-request-private-network", "").lower() == "true":
        response.headers["Access-Control-Allow-Private-Network"] = "true"
    return response


_model_lock = threading.Lock()
_demucs_model = None
_align_model = None
_loaded_align_name = MODEL_NAME


def get_models():
    global _demucs_model, _align_model, _loaded_align_name
    if _demucs_model is None or _align_model is None:
        with _model_lock:
            if _demucs_model is None or _align_model is None:
                print(
                    f"[Oscil AI Sync] Loading Demucs (htdemucs) + stable-ts ('{MODEL_NAME}') "
                    f"on device='{DEVICE}' ({GPU_NAME}) fp16={USE_FP16}..."
                )
                if _demucs_model is None:
                    demucs_m = get_demucs_model("htdemucs")
                    demucs_m.to(DEVICE).eval()
                    _demucs_model = demucs_m

                if _align_model is None:
                    try:
                        st_m = stable_whisper.load_model(MODEL_NAME, device=DEVICE)
                        _loaded_align_name = MODEL_NAME
                    except Exception as exc:
                        print(f"[Oscil AI Sync] Could not load '{MODEL_NAME}' ({exc}); falling back to 'base'...")
                        st_m = stable_whisper.load_model("base", device=DEVICE)
                        _loaded_align_name = "base"

                    if USE_FP16:
                        st_m = st_m.half()
                    else:
                        st_m = st_m.float()
                    _align_model = st_m

                print(f"[Oscil AI Sync] Models loaded and ready (htdemucs + {_loaded_align_name}).")
    return _demucs_model, _align_model


def strip_bracketed_tags(raw_text: str) -> str:
    """Remove bracketed section tags like [Verse 1] / [Chorus] while keeping stanza breaks."""
    out_lines: List[str] = []
    prev_blank = True
    for line in str(raw_text or "").splitlines():
        had_text = bool(line.strip())
        cleaned = re.sub(r"\[[^\]]*\]", "", line).strip()
        if not cleaned:
            if not had_text and not prev_blank:
                out_lines.append("")
                prev_blank = True
            continue
        out_lines.append(cleaned)
        prev_blank = False
    return "\n".join(out_lines).strip()


def chunk_lyrics(raw_text: str, chunk_mode: str = "1line") -> List[str]:
    cleaned = strip_bracketed_tags(raw_text)
    if not cleaned:
        return []

    mode = (chunk_mode or "1line").strip().lower()
    if mode == "sections":
        blocks = re.split(r"\r?\n\s*\r?\n+", cleaned)
        chunks = []
        for blk in blocks:
            lines = [re.sub(r"\s*/\s*", "\n", l.strip()) for l in blk.splitlines() if l.strip()]
            joined = "\n".join(lines).strip()
            if joined:
                chunks.append(joined)
        return chunks

    lines = [l.strip() for l in cleaned.splitlines() if l.strip()]
    if mode == "2lines":
        chunks = []
        for i in range(0, len(lines), 2):
            pair = "\n".join(re.sub(r"\s*/\s*", "\n", l) for l in lines[i : i + 2]).strip()
            if pair:
                chunks.append(pair)
        return chunks

    return [re.sub(r"\s*/\s*", "\n", l).strip() for l in lines if l.strip()]


def tokenize_words(text: str) -> List[str]:
    return re.findall(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ']+", text.lower())


def load_audio_44k_stereo(audio_path: str) -> Tuple[torch.Tensor, float]:
    """
    Load audio as 44100 Hz stereo float32 tensor [2, N] via torchaudio/soundfile
    with ffmpeg subprocess fallback.
    """
    target_sr = 44100
    wav = None
    sr = target_sr

    try:
        wav_t, sr_t = torchaudio.load(audio_path)
        wav = wav_t.float()
        sr = int(sr_t)
    except Exception:
        wav = None

    if wav is None:
        try:
            data, sr_sf = sf.read(audio_path, dtype="float32", always_2d=True)
            wav = torch.from_numpy(data.T.copy())
            sr = int(sr_sf)
        except Exception:
            wav = None

    if wav is None:
        ffmpeg_bin = FFMPEG_PATH or shutil.which("ffmpeg")
        if not ffmpeg_bin:
            raise RuntimeError("Could not decode audio: ffmpeg not found.")
        cmd = [
            ffmpeg_bin,
            "-nostdin",
            "-threads",
            "0",
            "-i",
            audio_path,
            "-vn",
            "-ac",
            "2",
            "-ar",
            str(target_sr),
            "-f",
            "f32le",
            "pipe:1",
        ]
        proc = subprocess.run(cmd, capture_output=True, check=False)
        if proc.returncode != 0 or not proc.stdout:
            err_msg = proc.stderr.decode("utf-8", errors="ignore").strip()
            raise RuntimeError(f"ffmpeg decode failed: {err_msg or proc.returncode}")
        arr = np.frombuffer(proc.stdout, dtype=np.float32)
        n_frames = len(arr) // 2
        arr = arr[: n_frames * 2].reshape(n_frames, 2).T.copy()
        wav = torch.from_numpy(arr)
        sr = target_sr

    if wav.dim() == 1:
        wav = wav.unsqueeze(0)
    if wav.size(0) == 1:
        wav = wav.repeat(2, 1)
    elif wav.size(0) > 2:
        wav = wav[:2, :]

    if sr != target_sr:
        wav = torchaudio.functional.resample(wav, sr, target_sr)

    total_dur = max(0.5, float(wav.size(1)) / float(target_sr))
    return wav, total_dur


def separate_vocals_16k(demucs_model, wav_44k: torch.Tensor) -> np.ndarray:
    """Isolate vocals stem with Demucs (htdemucs) and resample to 16000 Hz mono float32."""
    with torch.no_grad():
        mix = wav_44k.unsqueeze(0).to(DEVICE)
        ref = mix.mean(0)
        mix_norm = (mix - ref.mean()) / (ref.std() + 1e-8)
        sources = apply_model(
            demucs_model,
            mix_norm,
            shifts=1,
            split=True,
            overlap=0.25,
            progress=False,
        )
        sources = sources * (ref.std() + 1e-8) + ref.mean()

    source_names = list(getattr(demucs_model, "sources", ["drums", "bass", "other", "vocals"]))
    v_idx = source_names.index("vocals") if "vocals" in source_names else (len(source_names) - 1)
    vocal_44k = sources[0, v_idx].mean(dim=0, keepdim=True).cpu()
    vocal_16k = torchaudio.functional.resample(vocal_44k, 44100, 16000)
    return vocal_16k.squeeze(0).numpy().astype(np.float32)


def mute_harmonizing_stem(vocal_16k: np.ndarray, sr: int = 16000) -> np.ndarray:
    """
    Step 2: Analyze isolated 16 kHz vocal stem in 20 ms frames (hop=320, win=640)
    for high-frequency consonant energy (2200-7500 Hz) and short-term syllable
    envelope modulation (300-4000 Hz temporal flux over +/-0.16s).
    Mute (* 0.001) contiguous >= 1.10s silent or wordless harmonizing intervals
    with 0.25s cosine edge fade pads.
    """
    wav = np.asarray(vocal_16k, dtype=np.float32)
    n_samples = len(wav)
    if n_samples < sr // 2:
        return wav

    hop = 320   # 20 ms
    win = 640   # 40 ms
    if n_samples < win:
        return wav
    n_frames = 1 + (n_samples - win) // hop

    hann = np.hanning(win).astype(np.float32)
    freqs = np.fft.rfftfreq(win, d=1.0 / sr)
    cons_band = (freqs >= 2200.0) & (freqs <= 7500.0)
    syll_band = (freqs >= 300.0) & (freqs <= 4000.0)

    rms = np.zeros(n_frames, dtype=np.float32)
    cons_e = np.zeros(n_frames, dtype=np.float32)
    syll_e = np.zeros(n_frames, dtype=np.float32)

    for f_idx in range(n_frames):
        s0 = f_idx * hop
        frame = wav[s0 : s0 + win] * hann
        rms[f_idx] = float(np.sqrt(np.mean(frame * frame) + 1e-12))
        mag2 = np.abs(np.fft.rfft(frame)) ** 2
        cons_e[f_idx] = float(np.sqrt(np.sum(mag2[cons_band]) + 1e-12))
        syll_e[f_idx] = float(np.sqrt(np.sum(mag2[syll_band]) + 1e-12))

    # Short-term 300-4000 Hz temporal flux over +/-0.16s (+/-8 frames at 20 ms)
    flux_half = 8
    flux = np.zeros(n_frames, dtype=np.float32)
    for f_idx in range(n_frames):
        a = max(0, f_idx - flux_half)
        b = min(n_frames, f_idx + flux_half + 1)
        seg = syll_e[a:b]
        if len(seg) >= 2:
            flux[f_idx] = float(np.mean(np.abs(np.diff(seg))) / (np.mean(seg) + 1e-8))

    peak_rms = float(np.percentile(rms, 98)) if n_frames > 10 else float(np.max(rms))
    silence_thresh = max(1e-4, peak_rms * 0.045)
    active = rms >= silence_thresh

    cons_ref = float(np.percentile(cons_e[active], 70)) if np.any(active) else 1e-4
    cons_thresh = max(1e-4, cons_ref * 0.22)
    flux_thresh = 0.095

    is_non_lexical = (~active) | ((cons_e < cons_thresh) & (flux < flux_thresh))

    min_gate_frames = int(round(1.10 / 0.02))  # >= 1.10s
    pad_samples = int(0.25 * sr)
    gain = np.ones(n_samples, dtype=np.float32)

    idx = 0
    while idx < n_frames:
        if not is_non_lexical[idx]:
            idx += 1
            continue
        end_idx = idx
        while end_idx < n_frames and is_non_lexical[end_idx]:
            end_idx += 1
        if (end_idx - idx) >= min_gate_frames:
            s_samp = min(n_samples, idx * hop + pad_samples)
            e_samp = max(s_samp, min(n_samples, end_idx * hop - pad_samples))
            if e_samp > s_samp:
                gain[s_samp:e_samp] = 0.001
                fade_l_s = max(0, s_samp - pad_samples)
                if s_samp > fade_l_s:
                    t = np.linspace(0.0, np.pi, s_samp - fade_l_s, dtype=np.float32)
                    gain[fade_l_s:s_samp] = np.minimum(gain[fade_l_s:s_samp], 0.5005 + 0.4995 * np.cos(t))
                fade_r_e = min(n_samples, e_samp + pad_samples)
                if fade_r_e > e_samp:
                    t = np.linspace(0.0, np.pi, fade_r_e - e_samp, dtype=np.float32)
                    gain[e_samp:fade_r_e] = np.minimum(gain[e_samp:fade_r_e], 0.5005 - 0.4995 * np.cos(t))
        idx = end_idx

    return (wav * gain).astype(np.float32)


def detect_audio_language_16k(model, vocal_16k: np.ndarray) -> str:
    try:
        if vocal_16k.size == 0:
            return "en"
        sr = 16000
        start_idx = 0
        if len(vocal_16k) > sr * 40:
            start_idx = min(len(vocal_16k) - sr * 30, int(len(vocal_16k) * 0.15))
        segment = whisper.pad_or_trim(vocal_16k[start_idx:])
        n_mels = getattr(model.dims, "n_mels", 80)
        model_dtype = next(model.parameters()).dtype
        mel = whisper.log_mel_spectrogram(segment, n_mels=n_mels).to(device=model.device, dtype=model_dtype)
        _, probs = model.detect_language(mel)
        if isinstance(probs, dict) and probs:
            best_lang, best_prob = max(probs.items(), key=lambda kv: kv[1])
            if best_lang and float(best_prob) >= 0.25:
                return str(best_lang)
    except Exception as exc:
        print(f"[Oscil AI Sync] Language detection fallback to 'en': {exc}")
    return "en"


def _clamp_line_timings(
    chunks: List[str],
    raw_spans: List[Tuple[Optional[float], Optional[float]]],
    total_dur: float,
) -> List[Dict[str, Any]]:
    """
    Enforce healthy minimum duration (>= 0.85s), maximum duration
    (<= max(4.2, word_count * 0.85)), and end <= next_start - 0.04.
    """
    n = len(chunks)
    if n == 0:
        return []

    word_counts = [max(1, len(tokenize_words(c))) for c in chunks]
    min_dur = 0.85
    max_durs = [max(4.2, wc * 0.85) for wc in word_counts]

    starts: List[float] = []
    ends: List[float] = []
    prev_end = 0.0

    for i in range(n):
        raw_st, raw_en = raw_spans[i]
        remaining_min = (n - i - 1) * (0.30 + 0.04)
        max_start = max(prev_end, total_dur - 0.30 - remaining_min)
        st = prev_end if raw_st is None else float(raw_st)
        st = max(prev_end, min(max_start, st))

        next_st = None
        for j in range(i + 1, n):
            if raw_spans[j][0] is not None:
                next_st = float(raw_spans[j][0])
                break

        est_dur = min(max_durs[i], max(min_dur, word_counts[i] * 0.48))
        en = (st + est_dur) if raw_en is None else float(raw_en)
        en = max(st + min_dur, min(st + max_durs[i], en))
        if next_st is not None:
            en = min(en, max(st + 0.30, next_st - 0.04))
        en = min(en, total_dur - remaining_min)
        en = max(st + 0.25, en)

        starts.append(st)
        ends.append(en)
        prev_end = en + 0.04

    return [
        {"text": chunks[i], "startTime": round(starts[i], 2), "endTime": round(ends[i], 2)}
        for i in range(n)
    ]


def align_with_stable_ts(
    align_model,
    gated_vocal_16k: np.ndarray,
    chunks: List[str],
    resolved_lang: str,
    total_dur: float,
) -> List[Dict[str, Any]]:
    align_text = "\n".join(re.sub(r"\s+", " ", c).strip() for c in chunks)

    candidate_kwargs: Dict[str, Any] = {
        "language": resolved_lang,
        "original_split": True,
        "vad": False,
        "fp16": USE_FP16,
    }
    align_kwargs: Dict[str, Any] = {}
    try:
        sig = inspect.signature(align_model.align)
        params = sig.parameters
        has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
        for k, v in candidate_kwargs.items():
            if k in params:
                align_kwargs[k] = v
            elif has_var_kw and k in ("language", "original_split", "vad"):
                align_kwargs[k] = v
    except Exception:
        align_kwargs = {"language": resolved_lang, "vad": False}

    with _model_lock:
        result = align_model.align(gated_vocal_16k, align_text, **align_kwargs)

    segs = list(getattr(result, "segments", []) or [])
    if len(segs) == len(chunks):
        raw_spans: List[Tuple[Optional[float], Optional[float]]] = []
        for seg in segs:
            rs = getattr(seg, "start", None)
            re_ = getattr(seg, "end", None)
            raw_spans.append((float(rs) if rs is not None else None, float(re_) if re_ is not None else None))
        return _clamp_line_timings(chunks, raw_spans, total_dur)

    # Fallback: map aligned words proportionally onto chunks
    words = result.all_words() if hasattr(result, "all_words") else []
    word_times: List[Tuple[float, float]] = []
    for w in words:
        ws = getattr(w, "start", None)
        we = getattr(w, "end", None)
        if ws is not None and we is not None:
            word_times.append((float(ws), float(we)))

    word_counts = [max(1, len(tokenize_words(c))) for c in chunks]
    total_expected = sum(word_counts)
    raw_spans = []
    if len(word_times) >= len(chunks) and total_expected > 0:
        cursor = 0
        n_words = len(word_times)
        for idx, count in enumerate(word_counts):
            if idx == len(word_counts) - 1:
                end_cursor = n_words
            else:
                rem = len(word_counts) - idx - 1
                take = max(1, round((count / max(1, total_expected)) * n_words))
                end_cursor = min(n_words - rem, cursor + take)
            sl = word_times[cursor:end_cursor]
            cursor = end_cursor
            raw_spans.append((sl[0][0], sl[-1][1]) if sl else (None, None))
    else:
        raw_spans = [(None, None)] * len(chunks)

    return _clamp_line_timings(chunks, raw_spans, total_dur)


@app.on_event("startup")
def _startup_preload():
    logging.getLogger("uvicorn.access").addFilter(_HealthAccessFilter())
    threading.Thread(target=get_models, daemon=True).start()


@app.get("/health")
def health():
    return {
        "status": "ok",
        "device": DEVICE,
        "gpu": GPU_NAME,
        "fp16": USE_FP16,
        "model": f"htdemucs+{_loaded_align_name}",
        "ready": (_demucs_model is not None and _align_model is not None),
        "ffmpeg": bool(FFMPEG_PATH or shutil.which("ffmpeg")),
    }


@app.post("/align")
async def align_lyrics(
    audio: UploadFile = File(...),
    lyrics: str = Form(...),
    chunk_mode: str = Form("1line"),
    language: str = Form("auto"),
):
    chunks = chunk_lyrics(lyrics, chunk_mode)
    if not chunks:
        raise HTTPException(status_code=400, detail="No alignable lyrics found after removing tags.")

    suffix = Path(audio.filename or "audio.mp3").suffix or ".mp3"
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp_path = tmp.name
            content = await audio.read()
            if not content:
                raise HTTPException(status_code=400, detail="Uploaded audio file is empty.")
            tmp.write(content)

        demucs_model, align_model = get_models()
        wav_44k, total_dur = load_audio_44k_stereo(tmp_path)

        # Step 1: Demucs vocal stem isolation -> 16 kHz mono float32
        vocal_16k = separate_vocals_16k(demucs_model, wav_44k)

        # Step 2: Mute sustained wordless harmonizing & silence on clean vocal stem
        gated_vocal_16k = mute_harmonizing_stem(vocal_16k, sr=16000)

        lang_req = (language or "auto").strip().lower()
        resolved_lang = detect_audio_language_16k(align_model, vocal_16k) if lang_req == "auto" else lang_req

        # Step 3: Original stable-ts forced alignment (model.align, vad=False)
        clips = align_with_stable_ts(align_model, gated_vocal_16k, chunks, resolved_lang, total_dur)
        return {
            "clips": clips,
            "language": resolved_lang,
            "device": DEVICE,
            "model": f"htdemucs+{_loaded_align_name}",
            "duration": round(total_dur, 2),
        }
    except HTTPException:
        raise
    except Exception as exc:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Alignment failed: {exc}") from exc
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="info")
