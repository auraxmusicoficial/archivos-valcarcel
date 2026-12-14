"""REVISOR INTERNO (controle de qualidade). Confere e corrige sozinho, em 3 momentos:
1) TEXTO, antes da voz: tira tudo que não é para ser falado (rubricas entre parênteses, "Julián:", "Narrador:", instruções,
   restos de marca [SFX sem fechar, inglês, frases repetidas). Depois uma IA revisora aponta trechos suspeitos e eles são CORTADOS
   (nunca reescritos), para o texto continuar igual ao roteiro.
2) VOZ, depois de gerar cada seção: transcreve o áudio (Whisper) e compara com o texto. Se a voz leu instrução, pulou pedaço,
   inventou ou saiu em outra língua, gera de novo (e, no limite, usa a voz reserva, que lê exatamente o texto).
3) VÍDEO, antes de subir: duração, imagem, som (não pode estar mudo nem estourado), tela preta longa, título no formato.
   Se reprovar, NÃO sobe: o robô refaz na próxima rodada.
Tudo vai para o log e para estado/qa.json."""
import json, os, re, subprocess, unicodedata
from difflib import SequenceMatcher
from pathlib import Path

EST = Path(__file__).resolve().parent.parent / "estado"
ROTULOS = r"(juli[aá]n|narrador|narraci[oó]n|voz(?: en off)?|locutor|personaje|sfx|efecto|m[uú]sica|sonido|nota|acotaci[oó]n)"
INSTRUCAO = re.compile(r"\b(cold open|cliffhanger|storyboard|escaleta|acotaci[oó]n|voz en off|modo (historia|conversa|cierre)|"
                       r"secci[oó]n \d|parte \d de|intensidad \d|\d+ palabras|fin de la secci[oó]n|efecto de sonido|"
                       r"say this|read this|in spanish|whisper|narrator|antagonista|protagonista|personaje secundario|funci[oó]n en la trama)\b", re.I)
INGLES = re.compile(r"\b(the|and|with|you|this|that|from|into|while|she|he|they|is|are|was)\b", re.I)


def _log(tipo, msg):
    print(f"[REVISOR {tipo}] {msg}")
    try:
        f = EST / "qa.json"; d = json.loads(f.read_text()) if f.exists() else []
        from datetime import datetime
        d = (d + [{"quando": datetime.now().isoformat(timespec="minutes"), "tipo": tipo, "msg": str(msg)[:300]}])[-300:]
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1))
    except Exception:
        pass


def _norm(t):
    t = unicodedata.normalize("NFD", re.sub(r"\[[^\]]*\]", " ", t.lower()))
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9ñ]+", t)


# ---------------------------------------------------------------- 1) TEXTO
def _mecanico(t):
    """Correções certas, sem IA."""
    feitas = []
    def sub(rx, rep, nome, flags=re.I | re.M):
        nonlocal t
        novo = re.sub(rx, rep, t, flags=flags)
        if novo != t:
            feitas.append(nome); t = novo
    sub(r"(?<!\[)\bSFX\s*:\s*([a-z_]+)\]?", r"[SFX:\1]", "SFX sem colchete")       # "SFX: trueno" -> marca
    sub(r"\[SFX:\s*([a-z_]+)(?=[\s.,;!?]|$)(?!\])", r"[SFX:\1]", "marca SFX sem fechar")
    sub(r"\[(?!SFX:)[^\]\n]*\]", " ", "marca entre colchetes")
    sub(r"\[(?![^\[]*\])[^\n]{0,40}", " ", "colchete sem fechar")
    sub(r"\((?:\s*[^()\s]+){1,6}\s*\)", " ", "rubrica entre parênteses")        # "(pausa)", "(susurrando)"
    sub(r"\([^()]*\b(c[aá]mara|m[uú]sica|plano|pausa|voz|sonido|susurr|efecto|escena|corte|toma|encuadre|tono|camera|music|sound)[^()]*\)",
        " ", "direção de cena entre parênteses")
    sub(r"\(([^()]*)\)", r", \1,", "parênteses longos (mantive o texto)")
    sub(rf"^\s*{ROTULOS}\s*(\([^)]*\))?\s*:\s*", "", "rótulo de quem fala")
    sub(r"^\s*(—|-)?\s*(fin|pausa|silencio|m[uú]sica|corte|transici[oó]n)\s*[.:—-]*\s*$", "", "linha de direção")
    sub(r"[*#`>]+|__+", "", "markdown")
    # linhas/frases curtas que são instrução de produção ("Escena 2 — modo historia", "Say this in a calm voice.")
    linhas = []
    for l in t.split("\n"):
        if len(l.split()) <= 10 and (INSTRUCAO.search(l) or re.match(r"\s*(escena|secci[oó]n|cap[ií]tulo|acto)\s+\d", l, re.I)):
            feitas.append(f"linha de instrução: {l.strip()[:40]}"); continue
        linhas.append(l)
    t = "\n".join(linhas)
    novas = []
    for l in t.split("\n"):   # frase a frase, linha a linha (mantém parágrafos e as marcas de som)
        fr = []
        for f in re.split(r"(?<=[.!?…])\s+", l):
            if len(f.split()) <= 15 and re.search(r"\b(say this|read this|in spanish|whisper|narrator|voz en off|modo (historia|conversa|cierre))\b", f, re.I):
                feitas.append(f"frase de instrução: {f.strip()[:40]}")
                fr += re.findall(r"\[SFX:[^\]]+\]", f); continue
            fr.append(f)
        novas.append(" ".join(fr))
    t = "\n".join(novas)
    # frases repetidas em sequência (IA em loop)
    novas, ant = [], None
    for l in t.split("\n"):
        fr = []
        for f in re.split(r"(?<=[.!?…])\s+", l):
            if ant and _norm(f) and _norm(f) == ant:
                feitas.append("frase repetida"); continue
            fr.append(f)
            if _norm(f):
                ant = _norm(f)
        novas.append(" ".join(fr))
    t = "\n".join(novas)
    t = re.sub(r"([.!?…])\s*,\s*", r"\1 ", t); t = re.sub(r"(^|\n)\s*,\s*", r"\1", t); t = re.sub(r",\s*([.!?…])", r"\1", t)
    t = re.sub(r",\s*(?=\n|$)", ".", t)
    t = re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", t))
    t = "\n".join(l.strip() for l in t.split("\n")).strip()
    return t, feitas


def _suspeitas(t):
    sem = re.sub(r"\[SFX:[^\]]*\]", " ", t)
    s = [m.group(0) for m in INSTRUCAO.finditer(sem)]
    for f in re.split(r"(?<=[.!?…])\s+", sem):
        w = f.split()
        if len(w) >= 5 and len(INGLES.findall(f)) / len(w) > 0.25:
            s.append(f.strip()[:120])
    return s


def texto(t, modo="historia", nomes=()):
    """Devolve o texto pronto para ser falado (e legendado)."""
    t, feitas = _mecanico(t)
    base = t
    suspeitas = _suspeitas(t)
    try:   # IA revisora: só aponta trechos para CORTAR, não reescreve
        from ia import gerar
        p = ("Eres el revisor final de un guion que una voz artificial va a leer TAL CUAL en YouTube. Encuentra SOLO fragmentos que NO deben "
             "decirse en voz alta: instrucciones o comentarios para la producción, acotaciones, nombres de quien habla antes del diálogo, "
             "notas tipo 'aquí va música', texto en inglés, títulos de sección, metacomentarios de la IA ('aquí tienes', 'claro'), "
             "listas de palabras sueltas, un párrafo repetido, o etiquetas de la ficha técnica que un narrador nunca diría "
             "(ej.: 'visible como antagonista', 'el protagonista', 'personaje secundario', 'sospechoso principal', 'función en la trama')."
             + (" En esta parte de la historia el narrador NO saluda ni se presenta: un saludo también es un fragmento a cortar." if modo == "historia" else "")
             + " NO marques diálogos de los personajes, descripciones, marcas [SFX:...], ni la invitación final del narrador al público "
             "(suscribirse, ver la parte dos, comentar): esa invitación es parte del guion. Copia cada fragmento EXACTAMENTE como está. "
             'Responde SOLO JSON: {"cortar": ["fragmento exacto", ...]} (lista vacía si todo está bien).\n\nGUION:\n' + t)
        r = json.loads(gerar(p, sistema="Eres un revisor de guiones meticuloso.", max_tokens=1500, json_saida=True))
        total = len(t)
        for frag in r.get("cortar", [])[:10]:
            frag = str(frag).strip()
            if (3 <= len(frag) <= total * 0.15 and frag in t and not re.fullmatch(r"\[SFX:[^\]]*\]", frag)
                    and not re.search(r"suscr[ií]b|parte dos|segunda parte|coment|descubr|misterio", frag, re.I)):
                t = t.replace(frag, " ", 1); feitas.append(f"IA cortou: {frag[:60]}")
        t = re.sub(r"[ \t]+", " ", t).strip()
    except Exception as e:
        print("revisor de texto (IA) indisponível, sigo só com as correções automáticas:", str(e)[:80])
    resto = [s for s in _suspeitas(t)]
    if feitas:
        _log("texto", f"corrigido ({modo}): " + "; ".join(feitas))
    if resto:
        _log("texto", "ainda suspeito (avisado, não cortado): " + " | ".join(resto[:4]))
    if len(_norm(t)) < len(_norm(base)) * 0.8:   # a IA cortou demais: algo deu errado, fico só com as correções automáticas
        _log("texto", "a IA cortaria demais; uso só as correções automáticas"); t = base
    return t


# ---------------------------------------------------------------- 2) VOZ
def transcrever(wav):
    k = os.environ.get("GROQ_KEY")
    if not k:
        return None
    mp3 = str(wav) + ".chk.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-b:a", "32k", mp3], check=True)
    try:
        out = subprocess.run(["curl", "-sS", "--max-time", "180", "https://api.groq.com/openai/v1/audio/transcriptions",
                              "-H", f"Authorization: Bearer {k}", "-F", "model=whisper-large-v3-turbo", "-F", f"file=@{mp3}",
                              "-F", "language=es"], capture_output=True, text=True).stdout
        return json.loads(out).get("text")
    finally:
        try:
            os.remove(mp3)
        except OSError:
            pass


def _segmentos(wav):
    """Transcrição com tempos: [(início, fim, texto)]."""
    k = os.environ.get("GROQ_KEY")
    mp3 = str(wav) + ".seg.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-b:a", "32k", mp3], check=True)
    try:
        out = subprocess.run(["curl", "-sS", "--max-time", "180", "https://api.groq.com/openai/v1/audio/transcriptions",
                              "-H", f"Authorization: Bearer {k}", "-F", "model=whisper-large-v3-turbo", "-F", f"file=@{mp3}",
                              "-F", "language=es", "-F", "response_format=verbose_json"], capture_output=True, text=True).stdout
        return [(float(x["start"]), float(x["end"]), x["text"]) for x in json.loads(out).get("segments", [])]
    finally:
        try:
            os.remove(mp3)
        except OSError:
            pass


def aparar(wav, esperado):
    """Conserto: a voz leu a instrução antes (ou depois) do texto. Corta só esse pedaço do áudio, mantendo a mesma voz.
    Devolve True se cortou algo."""
    try:
        segs = _segmentos(wav)
    except Exception as e:
        print("não consegui os tempos da fala:", str(e)[:80]); return False
    if len(segs) < 2:
        return False
    a = _norm(esperado)
    ini_a, fim_a = a[:10], a[-10:]
    def palavras(lista):
        return [w for x in lista for w in _norm(x[2])]
    i0 = None
    for i in range(min(5, len(segs))):
        if SequenceMatcher(None, palavras(segs[i:])[:len(ini_a)], ini_a, autojunk=False).ratio() >= 0.6:
            i0 = i; break
    j0 = None
    for j in range(len(segs) - 1, max(-1, len(segs) - 6), -1):
        if SequenceMatcher(None, palavras(segs[:j + 1])[-len(fim_a):], fim_a, autojunk=False).ratio() >= 0.6:
            j0 = j; break
    if i0 is None or j0 is None or j0 < i0 or (i0 == 0 and j0 == len(segs) - 1):
        return False
    t0 = max(0.0, segs[i0][0] - 0.12); t1 = segs[j0][1] + 0.35
    tmp = str(wav) + ".cut.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-ss", f"{t0:.2f}", "-to", f"{t1:.2f}", "-af", "afade=t=in:d=0.08", tmp], check=True)
    os.replace(tmp, wav)
    _log("voz", f"conserto: cortei {t0:.1f}s do início" + (f" e o que vinha depois de {t1:.1f}s" if j0 < len(segs) - 1 else "") + " (instrução lida em voz alta)")
    return True


def fala(wav, esperado, vazou_rx=None):
    """(ok, motivo). Compara o que foi falado com o texto do roteiro."""
    try:
        ouvido = transcrever(wav)
    except Exception as e:
        print("revisor de voz indisponível (segue):", str(e)[:80]); return True, ""
    if ouvido is None:
        return True, ""
    for fantasma in (r"subt[ií]tulos? (realizados|hechos|por)[^.]*", r"amara\.org", r"gracias por ver( el (video|v[ií]deo))?",
                     r"no olvides suscribirte[^.]*"):   # frases que o Whisper inventa no silêncio
        if not re.search(fantasma, esperado, re.I):
            ouvido = re.sub(fantasma, " ", ouvido, flags=re.I)
    if vazou_rx and vazou_rx.search(ouvido):
        return False, "a voz leu a instrução de estilo"
    a, b = _norm(esperado), _norm(ouvido)
    if not a:
        return True, ""
    sim = SequenceMatcher(None, a, b, autojunk=False).ratio()
    extra = len(b) / len(a)
    ini = SequenceMatcher(None, a[:12], b[:12], autojunk=False).ratio()
    if sim < 0.72:
        return False, f"o áudio não bate com o texto (semelhança {sim:.0%})"
    if extra > 1.15:
        return False, f"a voz falou coisas a mais ({extra:.0%} do texto)"
    if extra < 0.85:
        return False, f"a voz pulou partes ({extra:.0%} do texto)"
    if ini < 0.5:
        return False, "o começo do áudio não é o começo do texto"
    return True, f"ok ({sim:.0%})"


# ---------------------------------------------------------------- 3) VÍDEO
def corrigir_som(arq):
    """Picos no limite (som estourado): passa um limitador só no áudio, sem mexer na imagem."""
    tmp = Path(arq).with_suffix(".lim.mp4")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(arq), "-c:v", "copy", "-af", "alimiter=limit=0.89:level=false",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(tmp)])
    if r.returncode == 0 and tmp.exists():
        tmp.replace(arq); _log("vídeo", "picos de som no limite: ajustados com limitador")
def _probe(arq):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", str(arq)],
                       capture_output=True, text=True)
    return json.loads(r.stdout or "{}")


def video(arq, esperado_s=None, vertical=False, titulo=None, longo=True):
    """Lista de problemas graves (vazia = aprovado)."""
    erros = []
    if not Path(arq).exists() or Path(arq).stat().st_size < 200_000:
        return ["arquivo do vídeo ausente ou vazio"]
    info = _probe(arq)
    tipos = {s.get("codec_type") for s in info.get("streams", [])}
    if "video" not in tipos:
        erros.append("sem imagem")
    if "audio" not in tipos:
        erros.append("sem som")
    d = float(info.get("format", {}).get("duration") or 0)
    if esperado_s and not (esperado_s * 0.8 <= d <= esperado_s * 1.25):
        erros.append(f"duração estranha: {d:.0f}s (esperado ~{esperado_s:.0f}s)")
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    if v and vertical and not (v.get("height", 0) > v.get("width", 0)):
        erros.append("Short não está na vertical")
    if v and not vertical and not (v.get("width", 0) > v.get("height", 0)):
        erros.append("vídeo longo não está na horizontal")
    if "audio" in tipos:
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(arq), "-map", "0:a", "-af", "volumedetect", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        m = re.search(r"mean_volume: (-?[\d.]+)", r); mx = re.search(r"max_volume: (-?[\d.]+)", r)
        if m and float(m.group(1)) < -38:
            erros.append(f"som baixo demais / mudo ({m.group(1)} dB)")
        if mx and float(mx.group(1)) >= -0.1:
            corrigir_som(arq)
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(arq), "-map", "0:a", "-af", "silencedetect=n=-45dB:d=8", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        for ini_s, dur_s in zip(re.findall(r"silence_start: ([\d.]+)", r), re.findall(r"silence_duration: ([\d.]+)", r)):
            if float(ini_s) < d - 25:   # o final (tela final) pode ser calmo
                erros.append(f"silêncio de {float(dur_s):.0f}s no meio (em {float(ini_s):.0f}s)"); break
    if "video" in tipos:
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(arq), "-map", "0:v", "-vf", "fps=2,blackdetect=d=6:pix_th=0.04", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        for b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r):
            erros.append(f"tela preta de {float(b[1]) - float(b[0]):.0f}s (em {float(b[0]):.0f}s)"); break
    if titulo is not None:
        if longo and not re.match(r"^Archivo Nº \d{3} · .+ \| Parte [12]$", titulo):
            erros.append("título fora do formato")
        if len(titulo) > 100 or re.search(r"[\[\]*{}]|##|\b(SFX|undefined|None|null|nan)\b", titulo):
            erros.append(f"título com erro: {titulo}")
    _log("vídeo", f"{Path(arq).name}: " + ("APROVADO" if not erros else "REPROVADO — " + "; ".join(erros)))
    return erros
