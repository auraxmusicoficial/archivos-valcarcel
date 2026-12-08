"""REVISOR AUTOMÁTICO antes de publicar: tira um quadro a cada 3 s, o Gemini procura o que não pertence à história ou à época
(OVNI, espaço, células, cidade moderna, barraca, barco, instrumento, silhueta dançando, texto escrito...). Cada trecho reprovado é
trocado por um vídeo de clima seguro (vela, neblina, chuva na janela, lareira, lua), o ÁUDIO fica intacto e os textos da tela
(legendas, cartelas) são redesenhados por cima dos trechos trocados. Se o revisor falhar, o vídeo segue como estava."""
import base64, glob, json, os, random, re, shutil, subprocess, time, urllib.request
from pathlib import Path
from comum import run

REGRA = ("Mark a frame as BAD only if it clearly does NOT belong: UFO/flying saucer, outer space, planets, starfields, galaxies, cells or "
         "microscope images, abstract/CGI/neon graphics, modern city or modern buildings (unless the era is modern), skyscrapers, "
         "tents/camping, boats/lakes/beaches, sunny cheerful daytime scenes, sunsets with sailboats, musical instruments being played, "
         "dancing or white silhouette figures, readable written words painted on walls or papers, modern people/cars/phones in an old era, "
         "blood or gore. Burned-in subtitles/captions and title cards are GOOD. Mountains, fog, forests, old houses, old portraits, "
         "attics, boxes, candles, moon and dark night skies are GOOD.")


def _gemini_lote(fotos, contexto):
    k = os.environ.get("GEMINI_KEY")
    partes = [{"text": f"Context of the video: {contexto}\n{REGRA}\nThere are {len(fotos)} frames numbered 0..{len(fotos) - 1} in order. "
                       'Answer JSON only: {"bad": [numbers]}'}]
    for f in fotos:
        partes.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(Path(f).read_bytes()).decode()}})
    corpo = {"contents": [{"parts": partes}], "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    for m in ("gemini-3.5-flash-lite", "gemini-3-flash"):
        for t in range(2):
            try:
                r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k}",
                                           json.dumps(corpo).encode(), {"Content-Type": "application/json"})
                txt = json.load(urllib.request.urlopen(r, timeout=120))["candidates"][0]["content"]["parts"][0]["text"]
                return [int(x) for x in json.loads(txt).get("bad", []) if 0 <= int(x) < len(fotos)]
            except Exception as e:
                print("revisor (Gemini) falhou:", m, str(e)[:100]); time.sleep(8)
    return None


def _clip_ass(ass, janelas, saida):
    """Mantém só as falas da tela que caem nos trechos trocados, recortadas para dentro deles (o resto já está gravado no vídeo)."""
    def seg(s):
        h, m, x = s.split(":"); return int(h) * 3600 + int(m) * 60 + float(x)

    def ts(s):
        return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
    out = []
    for l in Path(ass).read_text(encoding="utf-8").splitlines():
        if not l.startswith("Dialogue:"):
            out.append(l); continue
        p = l.split(",", 9)
        a, b = seg(p[1]), seg(p[2])
        for ja, jb in janelas:
            ia, ib = max(a, ja), min(b, jb)
            if ib - ia > 0.05:
                txt = re.sub(r"\\fad\([^)]*\)", "", p[9]) if (ia > a or ib < b) else p[9]
                out.append(",".join(p[:1] + [ts(ia), ts(ib)] + p[3:9] + [txt]))
    Path(saida).write_text("\n".join(out), encoding="utf-8")


def revisar(video, contexto, epoca, ass=None, w=1920, h=1080, fps=24, fontes=None):
    if not os.environ.get("GEMINI_KEY"):
        return video
    import longa
    video = Path(video); tmp = video.parent / "revisor"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
    try:
        run(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf", "fps=1/3,scale=320:-2", str(tmp / "f%05d.jpg")])
        run(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf", "fps=2,scale=64:36,format=gray", str(tmp / "g%05d.png")])
        fs = sorted(glob.glob(str(tmp / "f*.jpg")))
        ruins = []
        for b in range(0, len(fs), 12):
            r = _gemini_lote(fs[b:b + 12], f"{contexto}. Era: {epoca}.")
            if r is None:
                print("revisor indisponível; o vídeo segue sem revisão"); return video
            ruins += [(b + n) * 3 for n in r if (b + n) * 3 >= 9]   # ignora a cartela de abertura
            time.sleep(3)
        if not ruins:
            print("revisor: nenhum trecho fora da história"); return video
        import numpy as np
        from PIL import Image
        G = [np.asarray(Image.open(f), dtype=np.float32) for f in sorted(glob.glob(str(tmp / "g*.png")))]
        total = len(G) / 2; ix = lambda t: min(len(G) - 1, int(t * 2))
        grupos = []
        for t in sorted(ruins):
            if grupos and t - grupos[-1][1] <= 6:
                grupos[-1][1] = t
            else:
                grupos.append([t, t])
        jan = []
        for a, b in grupos:   # estende até o corte de cena (quadros parecidos com o reprovado)
            i, j = ix(a), ix(b)
            while i > 0 and np.abs(G[i - 1] - G[ix(a)]).mean() < 18:
                i -= 1
            while j < len(G) - 1 and np.abs(G[j + 1] - G[ix(b)]).mean() < 18:
                j += 1
            ja, jb = max(0.0, i / 2 - 0.6), min(total, (j + 1) / 2 + 0.6)
            if jb > total - 25:
                jb = total
            if jan and ja <= jan[-1][1] + 1:
                jan[-1][1] = max(jan[-1][1], jb)
            else:
                jan.append([ja, jb])
        print("revisor: trocando", len(jan), "trechos:", [(round(a), round(b)) for a, b in jan])
        rnd = random.Random(len(ruins)); usados = set(); ent = ["-i", str(video)]; fc = ""; base = "0:v"
        for k, (a, b) in enumerate(jan):
            c = tmp / f"rep{k:02d}.mp4"
            q = "candle flame dark" if b >= total - 0.5 else rnd.choice(longa.SEGUROS)
            longa.clipe_video(q, b - a + 0.3, c, rnd, usados, w=w, h=h, trecho="dark mysterious atmosphere of an old colonial house at night", epoca=epoca)
            ent += ["-i", str(c)]
            fc += (f"[{k + 1}:v]fps={fps},scale={w}:{h},setsar=1,format=yuv420p,setpts=PTS-STARTPTS+{a:.2f}/TB[r{k}];"
                   f"[{base}][r{k}]overlay=enable='between(t,{a:.2f},{b:.2f})':eof_action=pass[b{k}];"); base = f"b{k}"
        if ass and Path(ass).exists():
            _clip_ass(ass, jan, tmp / "redesenho.ass")
            fc += f"[{base}]ass='{tmp / 'redesenho.ass'}'" + (f":fontsdir={fontes}" if fontes else "") + "[v]"
        else:
            fc += f"[{base}]null[v]"
        (tmp / "fc.txt").write_text(fc)
        saida = video.with_name(video.stem + "_revisado.mp4")
        run(["ffmpeg", "-y", "-v", "error", *ent, "-filter_complex_script", tmp / "fc.txt", "-map", "[v]", "-map", "0:a", "-c:v", "libx264",
             "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M", "-g", "48", "-pix_fmt", "yuv420p", "-r", str(fps),
             "-c:a", "copy", "-movflags", "+faststart", saida])
        return saida
    except Exception as e:
        print("revisor falhou; o vídeo segue como estava:", e)
        return video
