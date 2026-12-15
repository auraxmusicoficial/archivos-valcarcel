"""Teste da mixagem final na versão do ffmpeg da máquina do GitHub (áudios sintéticos, limite de 2 min por teste)."""
import subprocess, time
from pathlib import Path

T = Path("/tmp/tm"); T.mkdir(exist_ok=True)


def sh(cmd, lim=120):
    t = time.time()
    try:
        subprocess.run(cmd, check=True, timeout=lim, stdin=subprocess.DEVNULL, capture_output=True)
        return f"OK em {time.time() - t:.1f}s"
    except subprocess.TimeoutExpired:
        return f"TRAVOU (passou de {lim}s)"
    except subprocess.CalledProcessError as e:
        return "ERRO: " + e.stderr.decode()[-300:]


def main():
    print(subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.splitlines()[0])
    total, ini = 30.0, 1.5
    g = lambda *a: subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)
    g("-f", "lavfi", "-i", f"color=gray:s=720x1280:d={total}:r=30", "-c:v", "libx264", "-preset", "ultrafast", T / "visual.mp4")
    g("-f", "lavfi", "-i", f"sine=f=110:d={total}", T / "trilha.wav")
    g("-f", "lavfi", "-i", "sine=f=440:d=20", T / "voz.wav")
    g("-f", "lavfi", "-i", "anoisesrc=d=7:a=0.05", T / "drone.wav")
    g("-f", "lavfi", "-i", "sine=f=900:d=2", T / "sfx.wav")
    base = ["-i", T / "visual.mp4", "-i", T / "trilha.wav", "-i", T / "voz.wav", "-stream_loop", "-1", "-t", f"{total}", "-i", T / "drone.wav",
            "-i", T / "sfx.wav"]
    atual = (f"[2:a]adelay={int(ini*1000)}|{int(ini*1000)},pan=stereo|c0=c0|c1=c0,asplit=2[vz][key];"
             f"[1:a]aresample=44100,volume=0.85,pan=stereo|c0=c0|c1=c0[tr];"
             f"[3:a]aresample=44100,aformat=channel_layouts=stereo,volume=0.55,atrim=0:{total}[dr];[tr][dr]amix=inputs=2:normalize=0[mu0];"
             f"[key]apad=whole_dur={total}[keyp];[mu0][keyp]sidechaincompress=threshold=0.04:ratio=3:attack=30:release=500:makeup=1[mu];"
             f"[4:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:5,adelay=5000|5000[s4];"
             f"[mu][vz][s4]amix=inputs=3:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:{total}[a];[0:v]trim=0:{total}[v]")
    fim = ["-map", "[v]", "-map", "[a]", "-t", f"{total}", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac"]
    print("MIX ATUAL:", sh(["ffmpeg", "-y", "-v", "error", *map(str, base), "-filter_complex", atual, *fim, str(T / "a.mp4")]))
    sem_sc = atual.replace(",asplit=2[vz][key]", "[vz]").replace(f"[key]apad=whole_dur={total}[keyp];[mu0][keyp]sidechaincompress=threshold=0.04:ratio=3:attack=30:release=500:makeup=1[mu];", "[mu0]anull[mu];")
    print("SEM ABAIXAR A MÚSICA:", sh(["ffmpeg", "-y", "-v", "error", *map(str, base), "-filter_complex", sem_sc, *fim, str(T / "b.mp4")]))
    sem_loop = atual
    base2 = [x for x in base]; i = base2.index("-stream_loop"); del base2[i:i + 4]; base2[i:i] = ["-i", T / "drone.wav"]
    print("SEM LOOP:", sh(["ffmpeg", "-y", "-v", "error", *map(str, base2), "-filter_complex", sem_loop, *fim, str(T / "c.mp4")]))
    # em etapas: cada etapa com entradas finitas e grafo simples
    r1 = sh(["ffmpeg", "-y", "-v", "error", "-i", str(T / "voz.wav"), "-af",
             f"adelay={int(ini*1000)}|{int(ini*1000)},pan=stereo|c0=c0|c1=c0,apad=whole_dur={total},atrim=0:{total}", "-ar", "44100", str(T / "vozfull.wav")])
    r2 = sh(["ffmpeg", "-y", "-v", "error", "-i", str(T / "trilha.wav"), "-stream_loop", "-1", "-t", f"{total}", "-i", str(T / "drone.wav"),
             "-i", str(T / "vozfull.wav"), "-filter_complex",
             f"[0:a]aresample=44100,volume=0.85,pan=stereo|c0=c0|c1=c0[tr];[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=0.55[dr];"
             f"[tr][dr]amix=inputs=2:duration=first:normalize=0,apad=whole_dur={total},atrim=0:{total}[mu0];"
             f"[mu0][2:a]sidechaincompress=threshold=0.04:ratio=3:attack=30:release=500:makeup=1,atrim=0:{total}[m]",
             "-map", "[m]", "-ar", "44100", str(T / "musica.wav")])
    r3 = sh(["ffmpeg", "-y", "-v", "error", "-i", str(T / "visual.mp4"), "-i", str(T / "musica.wav"), "-i", str(T / "vozfull.wav"), "-i", str(T / "sfx.wav"),
             "-filter_complex", f"[3:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:5,adelay=5000|5000,apad=whole_dur={total}[s];"
             f"[1:a][2:a][s]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95,atrim=0:{total}[a];[0:v]trim=0:{total}[v]",
             *fim, str(T / "d.mp4")])
    print("EM ETAPAS:", r1, "|", r2, "|", r3)


if __name__ == "__main__":
    main()
