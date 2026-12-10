#!/usr/bin/env python3
"""Transcripción local con faster-whisper (skill analisis-visual).

Se ejecuta con el Python del entorno del proyecto (.venv), no con el del sistema:
  .venv\\Scripts\\python transcribir_audio.py <audio.wav> --models <herramientas/modelos/whisper> [--model small]

Usa solo modelos ya descargados (local_files_only): no descarga nada.
Imprime un JSON {status, language, model, segments[{start,end,text}], note}.
"""
import argparse
import json
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--models", required=True)
    ap.add_argument("--model", default="small")
    ap.add_argument("--language")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        from faster_whisper import WhisperModel
    except ImportError as e:
        print(json.dumps({"status": "NOT_AVAILABLE", "language": None, "model": None, "segments": [],
                          "note": f"faster-whisper no importa: {e}"}, ensure_ascii=False))
        return
    model = WhisperModel(a.model, device="cpu", compute_type="int8",
                         download_root=a.models, local_files_only=True)
    segments, info = model.transcribe(a.audio, language=a.language, vad_filter=True, beam_size=5)
    segs = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
            for s in segments if s.text.strip()]
    print(json.dumps({
        "status": "TRANSCRIBED" if segs else "NO_SPEECH",
        "language": info.language if segs else None,
        "model": f"faster-whisper {a.model}",
        "segments": segs,
        "note": f"Idioma detectado con probabilidad {info.language_probability:.2f}. Transcripción automática: revisar letras antes de citarlas." if segs
                else "No se detectó voz (filtro VAD).",
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
