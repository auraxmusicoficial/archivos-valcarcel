"""Monta um SHORT vertical (1080x1920) de um mini-caso: voz do Julián, 7 imagens realistas com efeito 3D, legenda palavra
a palavra, efeitos sonoros e trilha. Termina com cartela ("PARTE 2 ➜" ou "CASO COMPLETO EN EL CANAL")."""
import random, re
from pathlib import Path
from comum import FONTES, dur, run
import sfx as SFX

W, H, FPS = 1080, 1920, 30


def legendas(texto, ini, d, total, fim_txt, saida, cartela=None):
    def ts(s):
        return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
    limpo = re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", texto)).strip()
    pal = limpo.split(); pesos = [len(p) + 2 for p in pal]; soma = sum(pesos) or 1
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "", "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
         "Style: L,Montserrat ExtraBold,116,&H00FFFFFF,&H00000000,&H96000000,0,0,1,6,2,5,70,70,0",
         "Style: F,Cinzel ExtraBold,96,&H005CAAD6,&H00000000,&H96000000,0,0,1,5,3,5,70,70,0",
         "Style: A,Special Elite,64,&H00E4ECF0,&H00000000,&H96000000,0,0,1,4,2,8,70,70,260", "", "[Events]",
         "Format: Layer, Start, End, Style, Text"]
    t, grupo, gi = ini, [], ini
    for k, (p, w) in enumerate(zip(pal, pesos)):
        dd = d * w / soma; grupo.append((p, t, t + dd)); t += dd
        if len(grupo) == 3 or k == len(pal) - 1 or p.endswith((".", "?", "!", ",", "…")):
            for j, (_, a, b) in enumerate(grupo):   # a palavra falada fica amarela
                txt = " ".join((r"{\c&H3CD2FF&}" + q.upper() + r"{\c&HFFFFFF&}") if jj == j else q.upper() for jj, (q, _, _) in enumerate(grupo))
                L.append(f"Dialogue: 0,{ts(a)},{ts(b)},L,{{\\pos({W // 2},{int(H * 0.70)})}}{txt}")
            grupo = []
    if cartela and cartela.get("numero"):
        n = int(cartela["numero"])
        txt = f"ARCHIVO Nº {n:03d}\\N{cartela.get('nome', '').upper()}" + (f"\\N{cartela['ano']}" if cartela.get("ano") else "")
        L.append(f"Dialogue: 1,{ts(0.2)},{ts(4.8)},A,{{\\fad(300,500)}}{txt}")
    L.append(f"Dialogue: 0,{ts(total - 3.2)},{ts(total)},F,{{\\fad(300,0)\\pos({W // 2},{H // 2})}}{fim_txt}")
    Path(saida).write_text("\n".join(L), encoding="utf-8")


def render(short, planos, base, saida, tmp, parte, semente=0):
    """short = {"texto", ...}; planos = storyboard (img com _arquivo relativo a base, ou vid); parte = 1 ou 2."""
    import voz, trilha, profundidade
    from longa import emendar, clipe_video
    rnd = random.Random(semente); tmp = Path(tmp); tmp.mkdir(parents=True, exist_ok=True)
    import qa
    short["texto"] = qa.texto(short["texto"], "short")   # revisor: nada de rubrica/instrução na fala nem na legenda
    a = tmp / "voz.wav"; _, motor = voz.falar(short["texto"], "historia", a)
    dv = dur(a); ini = 0.3; total = ini + dv + 3.4
    pesos = [max(20, len(re.sub(r"\[[^\]]*\]", "", pl.get("trecho") or "x" * 150))) for pl in planos]
    segs = [dv * w / sum(pesos) for w in pesos]; segs[0] += ini; segs[-1] += 3.4
    clipes, usados = [], set()
    for i, (pl, seg) in enumerate(zip(planos, segs)):
        c = tmp / f"c{i:02d}.mp4"
        try:
            f = Path(base) / pl["_arquivo"] if pl.get("_arquivo") else None
            if pl.get("tipo") == "img" and f and f.exists():
                profundidade.clipe(f, c, seg + 0.6, "terror", semente=semente + i, W=W, H=H)
            else:
                clipe_video(pl.get("busca_en") or "candle dark", seg + 0.6, c, rnd, usados, w=W, h=H,
                            trecho=re.sub(r"\[[^\]]*\]", "", pl.get("trecho") or ""), epoca=short.get("epoca", ""),
                            escolhido=pl.get("_video"))
        except Exception as e:
            print("plano do Short falhou, repito o anterior:", e)
            if not clipes:
                raise
            import shutil; shutil.copy(clipes[-1], c)
        clipes.append(c)
    emendar(clipes, segs, tmp / "visual.mp4", tmp, xf=0.5, fps=FPS)
    from longa import posicoes_sfx, VOL
    evs = [(ini + fr * dv, tag) for fr, tag in posicoes_sfx(short["texto"])]
    trilha.gerar(tmp / "trilha.wav", total, [(0, total * 0.6, 3), (total * 0.6, total, 5)], [w for w, tg in evs if tg in ("puerta_golpe", "golpe_seco", "grito")],
                 semente=semente)
    fim_txt = short.get("fim") or {1: "PARTE 2 ➜", 2: "CASO COMPLETO\\NEN EL CANAL"}.get(parte, "UN ARCHIVO NUEVO\\NCADA SEMANA")
    ass = tmp / "leg.ass"; legendas(short["texto"], ini, dv, total, fim_txt, ass, short.get("cartela"))
    # áudio mixado à parte (só áudio), depois juntado ao vídeo — no ffmpeg 8 o grafo único vídeo+áudio travava
    d0 = int(ini * 1000)
    ent = ["-i", str(tmp / "trilha.wav"), "-i", str(a), "-i", str(a)]   # voz entra 2x: uma p/ a mixagem, outra p/ o "duck" (sem asplit)
    fc = (f"[1:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=mono,pan=stereo|c0=c0|c1=c0,adelay={d0}|{d0},apad=whole_dur={total:.2f}[vz];"
          f"[2:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=mono,pan=stereo|c0=c0|c1=c0,adelay={d0}|{d0},apad=whole_dur={total:.2f}[keyp];"
          f"[0:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=mono,volume=0.85,pan=stereo|c0=c0|c1=c0[tr];")
    k = 3
    drone = SFX.um("amb_drone", rnd)
    if drone:
        from comum import laco
        ent += ["-i", str(laco(drone, total, tmp / "drone.wav"))]   # zumbido já repetido num WAV (sem loop na mixagem)
        fc += f"[{k}:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=0.55,atrim=0:{total:.2f}[dr];[tr][dr]amix=inputs=2:normalize=0[mu0];"
        k += 1
    else:
        fc += "[tr]anull[mu0];"
    # a música abaixa um pouco quando a voz fala e volta nas pausas
    fc += "[mu0][keyp]sidechaincompress=threshold=0.04:ratio=3:attack=30:release=500:makeup=1[mu];"
    mix = ["[mu]", "[vz]"]
    for when, tag in evs:
        f = SFX.um(tag, rnd)
        if not f:
            continue
        ent += ["-i", str(f)]; ms = int(when * 1000)
        fc += (f"[{k}:a]asetpts=PTS-STARTPTS,aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:5,asetpts=PTS-STARTPTS,"
               f"afade=t=out:st=3.8:d=1.2,volume={VOL.get(tag, 0.65) * 1.5:.2f},adelay={ms}|{ms}[s{k}];")
        mix.append(f"[s{k}]"); k += 1
    fc += f"{''.join(mix)}amix=inputs={len(mix)}:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:{total:.2f}[a]"
    from comum import mixar_audio, juntar
    mixar_audio(ent, fc, tmp / "mix.wav", total, tmp)
    juntar(tmp / "visual.mp4", tmp / "mix.wav", ass, total, saida, FONTES,
           ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart"], capa=short.get("capa_png"))
    import revisor   # revisor automático antes de publicar
    rev = revisor.revisar(saida, "Short vertical de Los Archivos Valcárcel: " + re.sub(r"\[[^\]]*\]", "", short["texto"])[:300],
                          short.get("epoca", ""), ass=ass, w=W, h=H, fps=FPS, fontes=FONTES)
    if Path(rev) != Path(saida):
        Path(rev).replace(saida)
    return saida, motor
