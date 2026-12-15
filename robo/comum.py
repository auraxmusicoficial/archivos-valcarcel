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
