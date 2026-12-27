"""Capas no estilo aprovado por Felipe em 27/12/2026: rosto grande de um personagem do caso, poucas palavras enormes
(pergunta ou aviso) com a parte final em vermelho, sem o nome do caso em destaque, "PARTE N" pequeno embaixo.
Vídeo longo: 1280x720 (enviada como capa). Short: 1080x1920 (aparece no primeiro instante do vídeo)."""
import json, random, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from comum import FONTES

ANTON = str(FONTES / "Anton-Regular.ttf")
SE = str(FONTES / "SpecialElite.ttf")
VERMELHO, BRANCO = (235, 30, 30), (255, 255, 255)


def _cobrir(im, W, H):
    e = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * e) + 1, int(im.height * e) + 1))
    return im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))


def _fundo(fundo, W, H):
    bg = _cobrir(Image.open(fundo).convert("RGB"), W, H)
    bg = ImageEnhance.Brightness(ImageEnhance.Contrast(bg).enhance(1.25)).enhance(0.75)
    a = np.array(bg).astype(np.float32); a[..., 0] *= 0.85; a[..., 2] = np.minimum(255, a[..., 2] * 1.12)   # tom frio
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def _rosto(p):
    """Cabeça e ombros (parte de cima do retrato de estúdio)."""
    im = Image.open(p).convert("RGB"); w, h = im.size
    ch = int(h * 0.62); cw = min(w, int(ch * 0.85)); x0 = max(0, (w - cw) // 2)
    r = im.crop((x0, int(h * 0.02), x0 + cw, int(h * 0.02) + ch))
    return ImageEnhance.Sharpness(ImageEnhance.Contrast(r).enhance(1.35)).enhance(1.4)


def _mascara(sz, esq=True, baixo=True):
    w, h = sz; md = np.full((h, w), 255, np.float32)
    if esq:
        md *= np.clip(np.linspace(0, 1, w)[None, :] * 2.2, 0, 1)
    if baixo:
        md *= np.clip((1 - np.linspace(0, 1, h)[:, None]) * 4, 0, 1)
    return Image.fromarray(md.astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))


def _vinheta(im, forca=160):
    W, H = im.size; yy, xx = np.mgrid[0:H, 0:W]
    v = ((xx - W / 2) / (W / 1.3)) ** 2 + ((yy - H / 2) / (H / 1.2)) ** 2
    m = Image.fromarray((np.clip(v, 0, 1) * forca).astype(np.uint8))
    return Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, m)


def _texto(d, linhas, x, y, largura, tam0, tam_min):
    """Escreve as linhas grandes; a última em vermelho. Devolve o y final."""
    for i, ln in enumerate(linhas):
        tam = tam0; f = ImageFont.truetype(ANTON, tam)
        while d.textlength(ln, font=f) > largura and tam > tam_min:
            tam -= 6; f = ImageFont.truetype(ANTON, tam)
        d.text((x, y), ln, font=f, fill=VERMELHO if i == len(linhas) - 1 else BRANCO, stroke_width=max(5, tam // 20), stroke_fill=(0, 0, 0))
        y += int(tam * 1.05)
    return y


def _selo(d, x, y, tag, tam=40):
    fp = ImageFont.truetype(SE, tam); wt = d.textlength(tag, font=fp)
    d.rectangle((x, y, x + wt + 30, y + int(tam * 1.4)), fill=(170, 15, 15)); d.text((x + 15, y + 4), tag, font=fp, fill=BRANCO)
    return x + wt + 30


def longa(fundo, retrato, linhas, parte, saida):
    W, H = 1280, 720
    bg = _fundo(fundo, W, H)
    if retrato and Path(retrato).exists():
        r = _rosto(retrato); rh = H + 40; r = r.resize((int(r.width * rh / r.height), rh))
        bg.paste(r, (W - r.width + 30, -10), _mascara(r.size))
    ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
    for x in range(W):
        od.line([(x, 0), (x, H)], fill=(0, 0, 0, int(200 * max(0, 1 - x / (W * 0.6)) ** 1.4)))
    im = _vinheta(Image.alpha_composite(bg.convert("RGBA"), ov)); d = ImageDraw.Draw(im)
    _texto(d, linhas, 56, 90 if len(linhas) > 2 else 120, W * 0.56, 150, 90 if len(linhas) < 3 else 80)
    x = _selo(d, 56, H - 118, f"PARTE {parte}")
    d.text((x + 20, H - 108), "LOS ARCHIVOS VALCÁRCEL", font=ImageFont.truetype(SE, 30), fill=(220, 210, 190))
    im.convert("RGB").save(saida, quality=92)
    return saida


def short(fundo, retrato, linhas, tag, saida):
    """Quadro vertical que abre o Short (o YouTube costuma usar como capa)."""
    W, H = 1080, 1920
    bg = _fundo(fundo, W, H)
    if retrato and Path(retrato).exists():
        r = _rosto(retrato); rw = int(W * 1.05); r = r.resize((rw, int(r.height * rw / r.width)))
        bg.paste(r, ((W - rw) // 2, 120), _mascara(r.size, esq=False))
    ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
    for y in range(H):   # escurece embaixo, onde fica o texto
        od.line([(0, y), (W, y)], fill=(0, 0, 0, int(230 * max(0, (y / H - 0.45) / 0.55) ** 1.1)))
    im = _vinheta(Image.alpha_composite(bg.convert("RGBA"), ov), 120); d = ImageDraw.Draw(im)
    y = _texto(d, linhas, 70, int(H * 0.56), W - 140, 210, 110)
    x = _selo(d, 70, min(y + 55, H - 230), tag, 52)
    d.text((70, H - 150), "LOS ARCHIVOS VALCÁRCEL", font=ImageFont.truetype(SE, 40), fill=(220, 210, 190))
    im.convert("RGB").save(saida, quality=92)
    return saida


def linhas_de(frase, n_max=3):
    """Quebra a frase em 2-3 linhas equilibradas, em maiúsculas."""
    p = re.sub(r"\s+", " ", (frase or "").upper()).strip().split()
    if len(p) <= 2:
        return [" ".join(p)] if p else []
    n = 2 if len(p) <= 5 else n_max
    tam = -(-len(p) // n)
    return [" ".join(p[i:i + tam]) for i in range(0, len(p), tam)]


def frase_longa(d, parte, titulo="", recentes=()):
    """A IA escolhe a frase (2 a 5 palavras, sem spoiler) e o personagem que olha da capa. Varia o tipo de frase."""
    import caso as CASO
    recentes = list(recentes)[-8:]
    estilos = ["una ADVERTENCIA en imperativo (ej.: 'NUNCA ABRAS LA VENTANA', 'NO MIRES EL ESPEJO')",
               "una AFIRMACIÓN inquietante (ej.: 'NO ESTABA SOLO EN EL POZO', 'ALGO VIVÍA EN LA MINA')",
               "una PREGUNTA que no empiece con '¿Quién' (ej.: '¿POR QUÉ NADIE VOLVIÓ?', '¿QUÉ HABÍA EN LA CAJA?')",
               "un DETALLE IMPOSIBLE (ej.: 'LA SOMBRA SE MOVIÓ SOLA', 'SU REFLEJO NO PARPADEÓ')"]
    estilo = estilos[(len(recentes) + parte) % len(estilos)]
    pers = [{"id": p.get("id"), "nombre": p.get("nombre"), "rol": p.get("rol") or p.get("papel")} for p in d.get("personajes", [])]
    reserva = ("", None)
    for _ in range(4):
        r = CASO._json(f"Caso:\n{json.dumps(d, ensure_ascii=False)[:6000]}\nTítulo del video (Parte {parte}): {titulo}\n\n"
                       f"Escribe el TEXTO DE LA MINIATURA de YouTube de esta parte: de 2 a 5 palabras en español, en forma de {estilo}, "
                       "que dé ganas de hacer clic, con un detalle concreto de ESTE caso. Sin spoilers del final, sin el nombre del caso, "
                       f"sin 'parte'. Muy distinta de estas miniaturas recientes del canal: {recentes}. Elige también el "
                       f"personaje cuyo rostro debe mirar desde la miniatura (de esta lista): {json.dumps(pers, ensure_ascii=False)}. "
                       'Responde SOLO JSON: {"frase": "...", "personaje": "id"}', max_tokens=300)
        f = re.sub(r"[\"“”#*|]", "", str(r.get("frase", ""))).strip()
        if 2 <= len(f.split()) <= 6 and len(f) <= 40 and not reserva[0]:
            reserva = (f.upper(), r.get("personaje"))
        if 2 <= len(f.split()) <= 6 and len(f) <= 40 and f.upper() not in [x.upper() for x in recentes] \
                and not any(f.upper().split()[0] == x.upper().split()[0] for x in recentes[-2:] if x):
            return f.upper(), r.get("personaje")
    return reserva   # nenhuma bem diferente das recentes: usa a melhor que saiu


def retrato_de(pasta_caso, pid=None, semente=0):
    rts = sorted(Path(pasta_caso, "retratos").glob("*.jpg"))
    if pid and Path(pasta_caso, "retratos", f"{pid}.jpg").exists():
        return Path(pasta_caso, "retratos", f"{pid}.jpg")
    return random.Random(semente).choice(rts) if rts else None


def fundo_de(pasta_caso, semente=0, preferido=None):
    if preferido and Path(preferido).exists():
        return Path(preferido)
    cs = sorted(Path(pasta_caso, "cenarios").glob("*.jpg"))
    return random.Random(semente).choice(cs) if cs else None
