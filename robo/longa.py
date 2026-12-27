"""Monta um VÍDEO LONGO (Parte 1 ou 2) de um caso: voz do Julián por seção, imagens realistas com efeito 3D e vídeos de banco
escuros, efeitos sonoros do Freesound no ponto exato das marcas [SFX:...], ambiente de fundo por cena e trilha de suspense que
acompanha a intensidade. Também faz a capa. Uso pelo main.py: render(caso, parte, pasta_caso, tmp) -> (video, capa)"""
import json, os, random, re, subprocess, urllib.parse, urllib.request
from pathlib import Path
from comum import FONTES, dur, run
import sfx as SFX

W, H, FPS = 1920, 1080, 24
GAP = 0.9
PROIBIDO = re.compile(r"christmas|xmas|santa|halloween|pumpkin|costume|toy|cartoon|anime|text|logo|wedding|party|smile|happy|beach|"
                      r"sunny|flower|baby|money|flag|politic|zombie|blood|gore|skull|aerial|drone|skyline|traffic|airplane|contrail|"
                      r"office|computer|laptop|business|summer|tourism|travel|vacation|fashion|model|sport|fitness|food|"
                      r"ufo|alien|space|planet|galaxy|cosmos|universe|nebula|astronom|starry|milky|satellite|"
                      r"cell|biology|microscop|virus|bacteri|dna|science|medical|abstract|particle|digital|technolog|futur|neon|"
                      r"hologram|cgi|render|3d|animation|motion graphic|tent|camping|boat|sail|kayak|lake|guitar|music|dance|"
                      r"dancer|yoga|woman body|silhouette of woman|model|smartphone|phone|car |cars|highway|road trip|skyscraper|tall building|downtown|urban|"
                      r"shanghai|tokyo|new york|dubai|singapore|hong kong|las vegas|times square|"
                      r"test pattern|color bars|colour bars|\btv\b|television|screen|monitor|heart|love|valentine|romantic|"
                      r"deer|stag|elk|reindeer|wildlife", re.I)   # 27/12/2026: tela de teste de TV, copo de coração e cervo apareceram nos Shorts
ESCURO = re.compile(r"night|dark|candle|fog|mist|storm|rain|shadow|lamp|fire|moon|thunder|smoke|ghost|old|abandoned|creepy|horror", re.I)


def escuro_ok(url_thumb):
    """Recusa vídeo claro demais (dia de sol, céu azul): o canal é noturno e sombrio."""
    try:
        import io
        from PIL import Image, ImageStat
        dados = subprocess.run(["curl", "-sL", "--max-time", "30", url_thumb], capture_output=True).stdout
        im = Image.open(io.BytesIO(dados)).convert("L").resize((64, 36))
        return 30 < ImageStat.Stat(im).mean[0] < 105   # nem dia de sol, nem quase preto (o público veria tela preta)
    except Exception:
        return True
IMPACTO = {"puerta_golpe", "golpe_seco", "grito", "vidrio_roto", "trueno", "golpes_puerta"}
VOL = {"grito": 0.55, "grito_lejano": 0.45, "susurros": 0.5, "latido": 0.7, "respiracion": 0.5, "reloj": 0.45, "estatica": 0.4}


def baixar(url, saida):
    subprocess.run(["curl", "-sL", "-A", "Mozilla/5.0", "--max-time", "180", "-o", str(saida), url], check=True)
    return saida


def videos_banco(q, rnd, usados):
    url = (f"https://pixabay.com/api/videos/?key={os.environ['PIXABAY_KEY']}&q={urllib.parse.quote(q)}&per_page=40&safesearch=true")
    try:
        hits = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60)).get("hits", [])
    except Exception:
        hits = []
    ok = [h for h in hits if h["id"] not in usados and not PROIBIDO.search(h.get("tags", "")) and h.get("duration", 0) >= 6
          and (h["videos"].get("large") or {}).get("width", 0) >= 1280]
    rnd.shuffle(ok)
    return ok


SEGUROS = ["candle flame dark", "fog forest night", "rain on window night", "fireplace fire dark", "moon clouds night", "dark old wooden door"]


def escolher_video(q, trecho, epoca, rnd, usados):
    """Procura um vídeo de banco para o trecho e só devolve se a visão CONFIRMAR que combina (senão None: vira imagem)."""
    import visao
    if not ESCURO.search(q or ""):
        q = f"{q} night"
    cand = [x for x in videos_banco(q, rnd, usados)[:9]
            if escuro_ok((x["videos"].get("medium") or x["videos"].get("large") or {}).get("thumbnail", ""))][:3]
    if not cand:
        return None
    b = visao.melhor([(x["videos"].get("medium") or x["videos"].get("large"))["thumbnail"] for x in cand], f"{trecho} (looking for: {q})", epoca)
    if b is None or b < 0:
        return None
    hit = cand[b]; usados.add(hit["id"])
    v = hit["videos"].get("large") or hit["videos"].get("medium")
    return {"id": hit["id"], "url": v["url"]}


def _luz(arq):
    """Brilho médio (0-255) e fração de quadros quase pretos do clipe."""
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(arq), "-vf", "fps=2,signalstats,metadata=print", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    v = [float(x) for x in re.findall(r"signalstats.YAVG=([\d.]+)", r)]
    alto = [float(x) for x in re.findall(r"signalstats.YHIGH=([\d.]+)", r)]
    baixo = [float(x) for x in re.findall(r"signalstats.YLOW=([\d.]+)", r)]
    contraste = sum(a - b for a, b in zip(alto, baixo)) / len(alto) if alto else 100
    if not v:
        return 100, 0, 100
    return sum(v) / len(v), sum(1 for x in v if x < 28) / len(v), contraste


def conferir_luz(saida):
    """Clipe escuro demais vira tela preta para quem assiste: clareia uma vez; se continuar preto, recusa."""
    media, pretos, contraste = _luz(saida)
    if media >= 34 and pretos < 0.3:
        return saida
    if contraste < 35:   # quadro chapado (só preto): clarear viraria cinza liso
        Path(saida).unlink(missing_ok=True); raise ValueError(f"clipe quase preto (brilho {media:.0f})")
    tmp = Path(saida).with_suffix(".luz.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", saida, "-vf", "eq=brightness=0.06:gamma=1.45:contrast=1.04", "-c:v", "libx264",
         "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", tmp])
    media2, pretos2, _ = _luz(tmp)
    if media2 < 34 or pretos2 >= 0.3:
        tmp.unlink(missing_ok=True); Path(saida).unlink(missing_ok=True)
        raise ValueError(f"clipe quase preto (brilho {media:.0f})")
    tmp.replace(saida); print(f"clipe escuro clareado ({media:.0f} -> {media2:.0f})")
    return saida


def _baixar_preparar(url, seg, saida, w, h):
    bruto = Path(saida).with_suffix(".src.mp4")
    baixar(url, bruto)
    run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", bruto, "-t", f"{seg:.2f}", "-an", "-vf",
         f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={FPS},setsar=1,"
         "eq=brightness=-0.03:saturation=0.62:contrast=1.06:gamma=0.97,colorbalance=bs=0.05:bm=0.03:rh=-0.03,vignette=PI/5",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", saida])
    bruto.unlink(missing_ok=True)
    return conferir_luz(saida)


def clipe_video(q, seg, saida, rnd, usados, w=W, h=H, trecho="", epoca="", escolhido=None):
    """Vídeo de banco que COMBINA com o trecho narrado: filtra temas e brilho, e a visão escolhe entre os candidatos."""
    import visao
    if escolhido:   # já confirmado pela visão no planejamento
        try:
            return _baixar_preparar(escolhido["url"], seg, saida, w, h)
        except Exception as e:
            print("vídeo escolhido falhou, procuro outro:", e)
    if not ESCURO.search(q or ""):
        q = f"{q} night"
    for k, qq in enumerate([q] + rnd.sample(SEGUROS, 3)):
        cand = [x for x in videos_banco(qq, rnd, usados)[:9]
                if escuro_ok((x["videos"].get("medium") or x["videos"].get("large") or {}).get("thumbnail", ""))][:3]
        if not cand:
            continue
        if k == 0 and trecho:
            b = visao.melhor([(x["videos"].get("medium") or x["videos"].get("large"))["thumbnail"] for x in cand], f"{trecho} (looking for: {q})", epoca)
            if b is None or b == -1:   # nenhum combina, ou a visão está fora do ar: não arrisca, vai para um clima seguro
                print("vídeo não confirmado para:", q); continue
            ordem = [cand[b]]
        else:
            ordem = cand
        for hit in ordem:
            v = hit["videos"].get("large") or hit["videos"].get("medium")
            bruto = Path(saida).with_suffix(".src.mp4")
            try:
                baixar(v["url"], bruto)
                run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", bruto, "-t", f"{seg:.2f}", "-an", "-vf",
                     f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={FPS},setsar=1,"
                     "eq=brightness=-0.03:saturation=0.62:contrast=1.06:gamma=0.97,colorbalance=bs=0.05:bm=0.03:rh=-0.03,vignette=PI/5",
                     "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", saida])
                usados.add(hit["id"]); bruto.unlink(missing_ok=True)
                return conferir_luz(saida)
            except Exception as e:
                print("vídeo de banco falhou:", e)
    raise RuntimeError("sem vídeo de banco para " + q)


def posicoes_sfx(texto):
    """[(fração do trecho falado onde o efeito entra, nome)]"""
    limpo_total = len(re.sub(r"\[[^\]]*\]", "", texto)) or 1
    res, pos = [], 0
    for m in re.finditer(r"\[SFX:([a-z_ñ]+)\]|[^\[]+|\[", texto):
        if m.group(1):
            res.append((pos / limpo_total, m.group(1)))
        else:
            pos += len(m.group(0))
    return res


def emendar(clipes, seg_list, saida, tmp, xf=0.8, fps=FPS):
    """Junta com fade curto, em lotes (memória), respeitando a duração de cada clipe."""
    lotes, LOTE = [], 8
    for b in range(0, len(clipes), LOTE):
        grupo = clipes[b:b + LOTE]; durs = seg_list[b:b + LOTE]
        if len(grupo) == 1:
            lotes.append(grupo[0]); continue
        ent, fc, ant, off = [], "", "n0", 0.0
        for i, c in enumerate(grupo):
            ent += ["-i", str(c)]
            fc += f"[{i}:v]fps={fps},settb=AVTB,setpts=PTS-STARTPTS,format=yuv420p[n{i}];"
        for i in range(1, len(grupo)):
            off += durs[i - 1]
            fc += f"[{ant}][n{i}]xfade=transition=fade:duration={xf}:offset={off:.2f}[x{i}];"; ant = f"x{i}"
        fc += f"[{ant}]trim=0:{sum(durs):.2f},setpts=PTS-STARTPTS[v]"
        sl = Path(tmp) / f"lote{b // LOTE:03d}.mp4"
        run(["ffmpeg", "-y", "-v", "error", *ent, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(fps), sl])
        lotes.append(sl)
    lista = Path(tmp) / "lotes.txt"; lista.write_text("".join(f"file '{l}'\n" for l in lotes))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", saida])


def srt(legendas):
    def ts(x):
        return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int((x % 1) * 1000):03d}"
    return "\n".join(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{t}\n" for i, (a, b, t) in enumerate(legendas))


def ass_titulo(d, parte, t_ini, saida, total=None, proximo=None):
    """Cartela com o nome do caso quando a história começa (estilo documentário)."""
    def ts(s):
        return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
    tit = d.get("titulo", "").split(":")[0].upper(); sub = f"{d.get('epoca', '')} · {d.get('lugar', '')}".upper()
    if d.get("piloto"):
        tit, sub = "LOS ARCHIVOS VALCÁRCEL", "REAL DE ÁNIMAS · SAN LUIS POTOSÍ · MÉXICO"
    linhas = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "", "[V4+ Styles]",
              "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
              "Style: T,Cinzel ExtraBold,96,&H005CAAD6,&H00000000,&H96000000,0,0,1,2,3,5,80,80,0",
              "Style: S,Special Elite,42,&H00D0D8DC,&H00000000,&H96000000,0,0,1,1,2,5,80,80,0",
              "Style: P,Special Elite,40,&H002020C8,&H00000000,&H00000000,0,0,1,0,0,9,60,60,50", "", "[Events]",
              "Format: Layer, Start, End, Style, Text"]
    linhas.append(f"Dialogue: 0,{ts(t_ini)},{ts(t_ini + 6)},T,{{\\fad(900,900)\\pos({W // 2},{H // 2 - 40})}}{tit}")
    linhas.append(f"Dialogue: 0,{ts(t_ini + 0.6)},{ts(t_ini + 6)},S,{{\\fad(900,900)\\pos({W // 2},{H // 2 + 60})}}{sub}" + ("" if d.get("piloto") else f"  —  PARTE {parte}"))
    num = f"ARCHIVO Nº {int(d['numero']):03d} · PARTE {parte}" if d.get("numero") else ("EPISODIO PILOTO" if d.get("piloto") else f"EXPEDIENTE · PARTE {parte}")
    linhas.append(f"Dialogue: 0,{ts(1)},{ts(9)},P,{{\\fad(600,900)}}{num}")
    if total and proximo:   # cartela final: a história sempre continua
        a = total - 21   # aparece logo depois da última fala, na parte de cima (a tela final do YouTube ocupa o meio/baixo)
        linhas.append(f"Dialogue: 0,{ts(a)},{ts(total)},T,{{\\fad(800,600)\\pos({W // 2},{int(H * 0.16)})}}CONTINUARÁ...")
        linhas.append(f"Dialogue: 0,{ts(a + 0.6)},{ts(total)},S,{{\\fad(800,600)\\pos({W // 2},{int(H * 0.16) + 95})}}{proximo.upper()}")
    Path(saida).write_text("\n".join(linhas), encoding="utf-8")


def capa(d, m, parte, imagem, saida):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    CW, CH = 1280, 720
    im = Image.open(imagem).convert("RGB")
    esc = max(CW / im.width, CH / im.height); im = im.resize((int(im.width * esc) + 1, int(im.height * esc) + 1))
    im = im.crop(((im.width - CW) // 2, (im.height - CH) // 2, (im.width - CW) // 2 + CW, (im.height - CH) // 2 + CH))
    from PIL import ImageEnhance
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.8)).enhance(1.15).convert("RGBA")
    sombra = Image.new("RGBA", (CW, CH)); ds = ImageDraw.Draw(sombra)
    for x in range(CW):
        ds.line([(x, 0), (x, CH)], fill=(0, 0, 0, int(225 * max(0, 1 - x / (CW * 0.62)) ** 1.2)))
    im = Image.alpha_composite(im, sombra).convert("RGB"); d_ = ImageDraw.Draw(im)
    fC = str(FONTES / "Cinzel-ExtraBold.ttf"); fE = str(FONTES / "SpecialElite.ttf")
    sobren = (d.get("apellido_caso") or d.get("titulo", "").split(":")[0].replace("El Caso", "")).strip().upper()
    gancho = (m.get("texto_capa") or "").upper()
    y = 150
    f1 = ImageFont.truetype(fC, 62); d_.text((60, y), "LOS ARCHIVOS" if d.get("piloto") else "EL CASO", font=f1, fill=(240, 236, 228), stroke_width=3, stroke_fill=(0, 0, 0)); y += 74
    tam = 150; f2 = ImageFont.truetype(fC, tam)
    while d_.textlength(sobren, font=f2) > CW * 0.58 and tam > 80:
        tam -= 8; f2 = ImageFont.truetype(fC, tam)
    d_.text((56, y), sobren, font=f2, fill=(214, 170, 92), stroke_width=5, stroke_fill=(0, 0, 0)); y += tam + 18
    if gancho:
        f3 = ImageFont.truetype(fC, 48); linha = ""
        for w in gancho.split():
            if d_.textlength((linha + " " + w).strip(), font=f3) > CW * 0.55 and linha:
                d_.text((60, y), linha, font=f3, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0)); y += 58; linha = w
            else:
                linha = (linha + " " + w).strip()
        d_.text((60, y), linha, font=f3, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0)); y += 58
    fp = ImageFont.truetype(fE, 46); tag = "EL COMIENZO" if d.get("piloto") else f"PARTE {parte}"
    wtag = d_.textlength(tag, font=fp)
    d_.rectangle((60, y + 14, 60 + wtag + 36, y + 80), fill=(150, 20, 20)); d_.text((78, y + 20), tag, font=fp, fill=(255, 255, 255))
    fr = ImageFont.truetype(fE, 30); d_.text((60, CH - 60), "LOS ARCHIVOS VALCÁRCEL", font=fr, fill=(200, 190, 170))
    im.save(saida, quality=92)


def variante(arq, k, saida):
    """Outro enquadramento da mesma imagem quando ela se repete (20/12/2026): 2ª vez mais perto pela esquerda; 3ª espelhada e mais
    perto pela direita. O corte fica perto do alto (onde ficam os rostos) para não cortar cabeças."""
    import cv2
    im = cv2.imread(str(arq))
    if im is None:
        return arq
    h, w = im.shape[:2]
    f = 0.74 if k == 1 else 0.70
    cw, ch = int(w * f), int(h * f)
    x0 = 0 if k == 1 else w - cw
    y0 = int((h - ch) * 0.2)
    rec = im[y0:y0 + ch, x0:x0 + cw]
    if k >= 2:
        rec = cv2.flip(rec, 1)
    cv2.imwrite(str(saida), cv2.resize(rec, (w, h), interpolation=cv2.INTER_CUBIC), [cv2.IMWRITE_JPEG_QUALITY, 92])
    return saida


def render(caso, parte, pasta, tmp, rnd=None):
    import voz, trilha, profundidade, qa
    rnd = rnd or random.Random(f"{caso['id']}-{parte}")
    d = caso["dossie"]; P = caso["partes"][str(parte)]; tmp = Path(tmp); tmp.mkdir(parents=True, exist_ok=True)
    falas, t, curva, sfx_ev, golpes, secs_t = [], 0.6, [], [], [], []
    motores = set()
    for i, s in enumerate(P["secoes"]):
        a = tmp / f"voz{i}.wav"
        s["texto"] = qa.texto(s["texto"], s.get("modo", "historia"))   # revisor: nada de rubrica/instrução na fala nem na legenda
        _, motor = voz.falar(s["texto"], s.get("modo", "historia"), a); motores.add(motor)
        dd = dur(a); falas.append((t, a)); secs_t.append((t, dd))
        inten = int(s.get("intensidade") or 3)
        curva.append((t, t + dd + GAP, 1 if s.get("modo") == "conversa" else inten))
        for frac, tag in posicoes_sfx(s["texto"]):
            when = t + frac * dd
            sfx_ev.append((when, tag))
            if tag in IMPACTO and inten >= 4:
                golpes.append(when)
        t += dd + GAP
    total = t + 22.0   # 20 s finais livres para a tela final do YouTube
    print(f"voz pronta: {total / 60:.1f} min ({', '.join(motores)})")
    # ---------- legenda (CC) com o texto exato do roteiro ----------
    legendas = []
    import caso as _C
    for (ini_s, dd_s), s_ in zip(secs_t, P["secoes"]):
        trs = [re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", x)).strip() for x in _C.trechos(s_["texto"], 14)]
        trs = [x for x in trs if x]; tot = sum(len(x) for x in trs) or 1; tt0 = ini_s
        for x in trs:
            dur_x = dd_s * len(x) / tot; legendas.append((tt0, tt0 + dur_x, x)); tt0 += dur_x
    # ---------- visual ----------
    clipes, segs, usados, n = [], [], set(), 0
    from concurrent.futures import ThreadPoolExecutor
    pool, futs = ThreadPoolExecutor(2), {}   # fotos animadas em paralelo (2 processadores); vídeos de banco seguem em sequência
    vezes = {}   # quantas vezes cada imagem já apareceu nesta parte: a repetição mostra outro pedaço dela (20/12/2026)
    for i, s in enumerate(P["secoes"]):
        ini, dd = secs_t[i]
        fim = (secs_t[i + 1][0] if i + 1 < len(secs_t) else total)
        planos = s.get("planos") or [{"tipo": "vid", "busca_en": "dark old house"}]
        span = (fim if i + 1 < len(secs_t) else total) - (ini if i else 0)
        # cada plano dura o tempo do trecho que ele ilustra (storyboard sincronizado com a fala)
        pesos = [max(20, len(re.sub(r"\[[^\]]*\]", "", pl.get("trecho") or "x" * 150))) for pl in planos]
        for j, pl in enumerate(planos):
            cada = span * pesos[j] / sum(pesos)
            c = tmp / f"c{n:03d}.mp4"; seg = cada + 0.8
            try:
                img = pl.get("_arquivo")
                if pl.get("tipo") == "img" and img and Path(pasta / img).exists():
                    k = vezes.get(img, 0); vezes[img] = k + 1
                    fonte = variante(pasta / img, k, tmp / f"var{n:03d}.jpg") if k else pasta / img
                    futs[len(clipes)] = pool.submit(profundidade.clipe, fonte, c, seg, "terror", n + 7 * k, W, H)
                else:
                    ultimo = (i == len(P["secoes"]) - 1 and j == len(planos) - 1)
                    clipe_video("candle flame dark" if ultimo else (pl.get("busca_en") or "dark forest night"), seg, c, rnd, usados,
                                trecho="" if ultimo else re.sub(r"\[[^\]]*\]", "", pl.get("trecho") or ""), epoca=str(d.get("epoca", "")),
                                escolhido=None if ultimo else pl.get("_video"))
                if len(clipes) not in futs and dur(c) < seg - 0.1:
                    c2 = c.with_suffix(".pad.mp4")
                    run(["ffmpeg", "-y", "-v", "error", "-i", c, "-vf", f"tpad=stop_mode=clone:stop_duration={seg:.2f}", "-t", f"{seg:.2f}",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", c2]); c2.replace(c)
            except Exception as e:
                print("plano falhou, repito o anterior:", e)
                if not clipes:
                    raise
                import shutil; shutil.copy(clipes[-1], c)
            clipes.append(c); segs.append(cada); n += 1
    pool.shutdown(wait=True)
    for idx, fu in sorted(futs.items()):
        try:
            fu.result()
        except Exception as e:
            print("plano falhou, repito o anterior:", e)
            if idx == 0:
                raise
            import shutil; shutil.copy(clipes[idx - 1], clipes[idx])
    emendar(clipes, segs, tmp / "visual.mp4", tmp)
    # ---------- áudio ----------
    lista = tmp / "vozes.txt"
    trilha.gerar(tmp / "trilha.wav", total, curva, golpes, semente=rnd.randint(0, 10 ** 6))
    from comum import mixar_audio, juntar
    # 1) só as vozes, num WAV (sem asplit); 2) mixagem só de áudio; 3) junta com o vídeo — o grafo único travava no ffmpeg 8
    ev, fv = [], ""
    for i, (st, a) in enumerate(falas):
        ev += ["-i", str(a)]; ms = int(st * 1000)
        fv += f"[{i}:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=mono,pan=stereo|c0=c0|c1=c0,adelay={ms}|{ms}[v{i}];"
    fv += f"{''.join(f'[v{i}]' for i in range(len(falas)))}amix=inputs={len(falas)}:normalize=0,apad=whole_dur={total:.2f}[a]"
    mixar_audio(ev, fv, tmp / "vozes.wav", total, tmp)
    ent = ["-i", str(tmp / "trilha.wav"), "-i", str(tmp / "vozes.wav"), "-i", str(tmp / "vozes.wav")]
    fc = (f"[0:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=mono,volume=0.75,pan=stereo|c0=c0|c1=c0[tr];"
          f"[1:a]aformat=sample_fmts=fltp:channel_layouts=stereo[vz];[2:a]aformat=sample_fmts=fltp:channel_layouts=stereo[keyp];")
    k = 3
    drone = SFX.um("amb_drone", rnd)
    if drone:
        from comum import laco
        ent += ["-i", str(laco(drone, total, tmp / "drone.wav"))]   # zumbido já repetido num WAV (sem loop na mixagem)
        fc += f"[{k}:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=0.45,atrim=0:{total:.2f}[dr];[tr][dr]amix=inputs=2:normalize=0[mu0];"; k += 1
    else:
        fc += "[tr]anull[mu0];"
    fc += "[mu0][keyp]sidechaincompress=threshold=0.04:ratio=3:attack=30:release=600:makeup=1[mu];"
    mix = ["[mu]", "[vz]"]
    for i, s in enumerate(P["secoes"]):   # ambiente da seção, baixinho, em loop
        amb = s.get("ambiente") or "ninguno"
        f = SFX.um("amb_" + amb, rnd) if amb != "ninguno" else None
        if not f:
            continue
        ini, dd = secs_t[i]
        from comum import laco
        ent += ["-i", str(laco(f, dd + GAP, tmp / f"amb{i}.wav"))]; ms = int(ini * 1000)
        fc += (f"[{k}:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:{dd + GAP:.2f},afade=t=in:d=2,afade=t=out:st={max(0, dd - 1.5):.2f}:d=2.5,"
               f"volume=0.35,adelay={ms}|{ms}[a{k}];"); mix.append(f"[a{k}]"); k += 1
    for when, tag in sfx_ev:
        f = SFX.um(tag, rnd)
        if not f:
            continue
        ent += ["-i", str(f)]; ms = int(when * 1000); pan = rnd.uniform(-0.6, 0.6)
        l, r = round(min(1, 1 - pan), 2), round(min(1, 1 + pan), 2)
        fc += (f"[{k}:a]asetpts=PTS-STARTPTS,aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:6,asetpts=PTS-STARTPTS,afade=t=out:st=4.5:d=1.5,"
               f"pan=stereo|c0={l}*c0|c1={r}*c1,volume={VOL.get(tag, 0.65) * 1.4:.2f},adelay={ms}|{ms}[s{k}];"); mix.append(f"[s{k}]"); k += 1
    ass = tmp / "tit.ass"
    ini_hist = secs_t[1][0] if len(secs_t) > 1 else 3
    ass_titulo(d, parte, ini_hist, ass, total, P.get("proximo"))
    fc += f"{''.join(mix)}amix=inputs={len(mix)}:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:{total:.2f}[a]"
    mixar_audio(ent, fc, tmp / "mix.wav", total, tmp)
    video = Path(tmp).parent / f"parte{parte}.mp4"
    juntar(tmp / "visual.mp4", tmp / "mix.wav", ass, total, video, FONTES,
           ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M", "-g", "48", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"])
    # revisor automático: troca trechos fora da história/época antes de publicar (áudio intacto)
    import revisor
    ctx = f"{d.get('titulo', '')}. {d.get('premisa', '') or ''} {d.get('ambientacion', '') or ''} Lugar: {d.get('lugar', '')}"
    rev = revisor.revisar(video, ctx, str(d.get("epoca", "")), ass=ass, fontes=FONTES)
    if Path(rev) != Path(video):
        Path(rev).replace(video)
    # capa: a imagem com personagem mais "forte" da parte (primeira cena com gente na seção de maior intensidade)
    melhor = None
    for s in sorted(P["secoes"], key=lambda x: -int(x.get("intensidade") or 0)):
        for pl in s.get("planos", []):
            if pl.get("_arquivo") and pl.get("personajes") and Path(pasta / pl["_arquivo"]).exists():
                melhor = pasta / pl["_arquivo"]; break
        if melhor:
            break
    melhor = melhor or next((pasta / pl["_arquivo"] for s in P["secoes"] for pl in s.get("planos", []) if pl.get("_arquivo")), None)
    cp = Path(tmp).parent / f"capa{parte}.jpg"
    if melhor:
        feita = False
        if not d.get("piloto"):   # estilo novo (27/12/2026): rosto + 2 a 5 palavras grandes
            try:
                import capas
                import glob as _g
                rec = [json.load(open(f)).get("partes", {}).get(k, {}).get("meta", {}).get("frase_capa", "")
                       for f in sorted(_g.glob(str(Path(pasta).parent / "*" / "caso.json")))[-6:] for k in ("1", "2")]
                frase, pid = capas.frase_longa(d, parte, P["meta"].get("titulo", ""), [r for r in rec if r])
                if frase:
                    capas.longa(capas.fundo_de(pasta, parte, melhor) or melhor,
                                capas.retrato_de(pasta, pid, parte), capas.linhas_de(frase), parte, cp)
                    P["meta"]["frase_capa"] = frase; feita = True
            except Exception as e:
                print("AVISO capa nova falhou, uso a antiga:", e)
        if not feita:
            capa(d, P["meta"], parte, melhor, cp)
    capitulos = []
    for (a, _), s in zip(secs_t, P["secoes"]):
        a = 0 if not capitulos else a
        capitulos.append(f"{int(a // 60)}:{int(a % 60):02d} {s.get('titulo', '')}")
    P["_legendas"] = legendas
    return video, (cp if cp.exists() else None), capitulos, motores
