"""Cosas comunes del robot de Los Archivos Valcárcel."""
import json, os, subprocess
from datetime import timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FONTES = RAIZ / "fontes"
EST = RAIZ / "estado"
BRT = timezone(timedelta(hours=-3))


def run(cmd, **kw):
    cmd = [str(c) for c in cmd]
    if cmd and cmd[0] == "ffmpeg":   # nenhum comando de vídeo pode ficar parado para sempre
        if "-nostdin" not in cmd:
            cmd.insert(1, "-nostdin")
        kw.setdefault("timeout", 90 * 60)
        if os.environ.get("FFDEBUG") and "-filter_complex" in " ".join(cmd) and "-map" in cmd:   # diagnóstico: mostra o progresso e as entradas
            cmd = [c for c in cmd if c not in ("-v", "error")] ; cmd.insert(1, "-stats")
            print("FFDEBUG comando:", " ".join(c if len(c) < 200 else c[:200] + "…" for c in cmd), flush=True)
            kw["timeout"] = 600
    return subprocess.run(cmd, check=True, **kw)


def laco(arquivo, segundos, saida):
    """Repete um áudio até `segundos` num WAV contínuo (sem loop dentro da mixagem: no ffmpeg 8, MP3 em loop trava a mistura)."""
    run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", arquivo, "-t", f"{segundos:.2f}",
         "-af", "aresample=44100,asetpts=N/SR/TB", "-ac", "2", "-ar", "44100", saida])
    return saida


def mixar_audio(ent, fc, saida, total, tmp):
    """Mixagem só de áudio, num ffmpeg separado do vídeo (vídeo + áudio no mesmo grafo travava no ffmpeg 8)."""
    script = Path(tmp) / (Path(saida).stem + "_fc.txt")
    script.write_text(fc)
    run(["ffmpeg", "-y", "-v", "error", *ent, "-filter_complex_script", script, "-map", "[a]", "-t", f"{total:.2f}",
         "-c:a", "pcm_s16le", "-ar", "44100", "-ac", "2", saida], timeout=15 * 60)
    return saida


def juntar(video, audio, ass, total, saida, fontes, extra, capa=None, capa_seg=1.0):
    """Vídeo + legendas + áudio já mixado (WAV) → MP4 final. capa: imagem que cobre o primeiro instante (capa do Short)."""
    ent = ["-i", video, "-i", audio]
    fc = f"[0:v]trim=0:{total:.2f},ass='{ass}':fontsdir={fontes}[v]"
    if capa and Path(capa).exists():
        ent += ["-loop", "1", "-t", f"{capa_seg + 0.5:.2f}", "-i", str(capa)]
        fc = (f"[0:v]trim=0:{total:.2f},ass='{ass}':fontsdir={fontes}[v0];[2:v]setpts=PTS-STARTPTS[cp];"
              f"[v0][cp]overlay=0:0:eof_action=pass:enable='lt(t,{capa_seg:.2f})'[v]")
    run(["ffmpeg", "-y", "-v", "error", *ent,
         "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
         "-t", f"{total:.2f}", *extra, saida])
    return saida


def dur(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def ler(p, padrao):
    p = Path(p)
    return json.loads(p.read_text()) if p.exists() else padrao


def salvar(p, dados):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(dados, ensure_ascii=False, indent=1))
