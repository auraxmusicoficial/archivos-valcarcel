"""Imagens realistas do Valcárcel (Cloudflare Workers AI, FLUX.2 klein, grátis por dia).
Cada personagem ganha um RETRATO de referência (512x512) uma vez; toda cena com ele manda esse retrato como imagem de referência,
então o rosto fica igual em todas as cenas e nas duas partes do caso. Conta o uso do dia e para sozinho quando a cota acaba."""
import base64, json, os, subprocess, time, zlib
from datetime import datetime, timedelta
from pathlib import Path
from comum import BRT, EST, ler, salvar

MODELO = "@cf/black-forest-labs/flux-2-klein-4b"
ESTILO = ("ultra realistic photograph, 35mm film still from a dark mystery horror movie, low-key moody lighting, deep shadows, muted desaturated "
          "colors, subtle film grain, real skin texture, period accurate details. Composition with breathing room: every head and face fully inside "
          "the frame with clear space above the head, main subject away from the edges. Era: {epoca}. Place: {lugar}. ")
NAO = (" Absolutely no written text, no letters, no words, no signs, no inscriptions, no watermark, no blood, no gore, no wounds, no nudity, not a painting, not a drawing, not 3D render.")


class CotaEsgotada(Exception):
    pass


def _uso():
    hoje = datetime.now(BRT).strftime("%Y-%m-%d")
    u = ler(EST / "cf_uso.json", {})
    return hoje, u if u.get("dia") == hoje else {"dia": hoje, "n": 0, "esgotou": False}


def _registrar(esgotou=False):
    hoje, u = _uso(); u["n"] += 0 if esgotou else 1
    if esgotou:
        u["esgotou"] = True; u["esgotou_em"] = datetime.now(BRT).isoformat()
    salvar(EST / "cf_uso.json", u)


def cota_ok():
    """A cota da Cloudflare não renova num horário fixo que dê para confiar: depois de esgotar, tenta de novo a cada 2 horas."""
    u = _uso()[1]
    if not u.get("esgotou"):
        return True
    try:
        return datetime.now(BRT) - datetime.fromisoformat(u["esgotou_em"]) > timedelta(hours=2)
    except Exception:
        return True


def gerar(prompt, saida, w, h, refs=(), seed=None):
    if not cota_ok():
        raise CotaEsgotada()
    url = f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CF_ACCOUNT_ID']}/ai/run/{MODELO}"
    cmd = ["curl", "-sS", "--max-time", "170", url, "-H", f"Authorization: Bearer {os.environ['CF_API_TOKEN']}",
           "--form-string", f"prompt={prompt[:2000]}", "-F", f"width={w}", "-F", f"height={h}"]
    if seed is not None:
        cmd += ["-F", f"seed={seed}"]
    for i, r in enumerate(list(refs)[:4]):
        cmd += ["-F", f"input_image_{i}=@{r};type=image/jpeg"]
    ultimo = ""
    for t in range(4):
        out = subprocess.run(cmd, capture_output=True, text=True).stdout
        try:
            j = json.loads(out)
        except Exception:
            ultimo = out[:200]; time.sleep(8); continue
        img = (j.get("result") or {}).get("image")
        if img:
            Path(saida).write_bytes(base64.b64decode(img)); _registrar(); return saida
        ultimo = json.dumps(j.get("errors"))[:300]
        print("AVISO imagem:", ultimo)
        # só a cota DIÁRIA (neurons) para o dia; excesso de pedidos por minuto (429/rate) só espera e tenta de novo
        if any(k in ultimo.lower() for k in ("neuron", "daily free allocation", "4006")):
            _registrar(esgotou=True); raise CotaEsgotada(ultimo)
        time.sleep(30 if ("rate" in ultimo.lower() or "429" in ultimo or "too many" in ultimo.lower()) else 10)
    raise RuntimeError("imagem falhou: " + ultimo)


def retrato(p, epoca, lugar, saida):
    """Retrato de referência: rosto bem visível, fundo neutro escuro."""
    prompt = (ESTILO.format(epoca=epoca, lugar=lugar) + f"Head and shoulders portrait of {p.get('aspecto_en')}, wearing {p.get('ropa_en')}. "
              "Facing the camera, neutral serious expression, face clearly lit by a soft side light, plain dark background." + NAO)
    gerar(prompt, saida, 512, 512, seed=zlib.crc32(p.get("nombre", "x").encode()) % 99999)
    from PIL import Image
    Image.open(saida).convert("RGB").resize((512, 512)).save(saida, quality=92)
    return saida


def conferir(arquivo, contexto):
    """Gemini olha a imagem gerada: algo fora da época/lugar, ou personagem posando de frente como foto de estúdio? (True = aprovada)"""
    k = os.environ.get("GEMINI_KEY")
    if not k:
        return True
    import urllib.request
    pergunta = (f"This image is a scene for a story set in: {contexto}. Answer JSON only: "
                '{"anachronism": true/false (any object, clothing, vehicle, building or technology that did NOT exist in that era/place, e.g. jeans, '
                'zippers, sneakers, plastic, modern cars, electric street lights in a rural 1800s village, modern buildings), '
                '"posed": true/false (a person standing or sitting stiffly facing the camera like a studio portrait, instead of acting in the scene), '
                '"text": true/false (readable printed words or letters in the image), '
                '"cut": true/false (the head or face of a main person is cut off by the top or side edge of the image)}')
    corpo = {"contents": [{"parts": [{"text": pergunta}, {"inline_data": {"mime_type": "image/jpeg",
             "data": base64.b64encode(Path(arquivo).read_bytes()).decode()}}]}],
             "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    try:
        r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={k}",
                                   json.dumps(corpo).encode(), {"Content-Type": "application/json"})
        j = json.loads(json.load(urllib.request.urlopen(r, timeout=90))["candidates"][0]["content"]["parts"][0]["text"])
        ruim = [x for x in ("anachronism", "posed", "text", "cut") if j.get(x)]
        if ruim:
            print("imagem reprovada:", Path(arquivo).name, ruim)
        return not ruim
    except Exception as e:
        print("conferência da imagem falhou (segue):", str(e)[:80]); return True


def _txt(x):
    return "; ".join(map(str, x)) if isinstance(x, list) else str(x or "")


def referencia_cenario(e, epoca, lugar, guia, saida):
    """Uma imagem de referência fixa para cada cenário do caso (sem pessoas): as cenas nesse lugar usam essa referência."""
    prompt = (ESTILO.format(epoca=epoca, lugar=lugar) + f"Establishing shot of {e.get('descripcion_en')}. Empty, no people. "
              + NAO + f" Must NOT contain: {_txt(guia.get('prohibido'))[:260]}. Period details: {_txt(guia.get('permitido'))[:320]}.")
    return gerar(prompt, saida, 1024, 576)


def cena(plano, pers, retratos, epoca, lugar, saida, w=1280, h=720, d=None, cenarios=None):
    """pers = dict id->personagem; retratos = dict id->arquivo; d = dossiê (cenários, objetos e guia da época fixos); cenarios = id->arquivo."""
    d = d or {}; cenarios = cenarios or {}
    ids = [i for i in (plano.get("personajes") or []) if i in retratos][:2]
    refs = [retratos[i] for i in ids]
    quem = ""
    for k, i in enumerate(ids):
        p = pers[i]
        quem += (f" The person from reference image {k + 1} ({p.get('nombre')}, {p.get('aspecto_en')}, wearing {p.get('ropa_en')}) appears in "
                 f"the scene with exactly the same face and the same clothes, acting naturally in the scene (not posing, not looking at the camera).")
    cena_txt = plano.get("prompt_en") or "an old dark house at night"
    if "elias" in ids:   # o tio Elías morreu: só aparece em FOTOGRAFIAS antigas (porta-retratos, álbuns)
        cena_txt = ("an old framed photograph (black and white or faded color) seen on a wall or in an open photo album, showing: " + cena_txt)
    if "rodrigo" in ids:   # o patriarca só aparece no retrato a óleo
        cena_txt = "an antique 17th-century oil painting portrait in a heavy frame hanging in a dark stone staircase, showing: " + cena_txt
    lugar_txt = ""
    esc = {e["id"]: e for e in d.get("escenarios", [])}.get(plano.get("escenario"))
    if esc:
        lugar_txt += f" Location (always the same place): {esc.get('descripcion_en')}."
        if cenarios.get(esc["id"]) and len(refs) < 3:
            refs.append(cenarios[esc["id"]]); lugar_txt += f" The place looks exactly like reference image {len(refs)}."
    objs = {o["id"]: o for o in d.get("objetos", [])}
    for oid in (plano.get("objetos") or [])[:3]:
        if oid in objs:
            lugar_txt += f" The {objs[oid].get('nombre')} looks exactly like this: {objs[oid].get('descripcion_en')}."
    arte = d.get("direccion_arte") or {}
    if arte.get("paleta_en") or arte.get("luz_en"):
        lugar_txt += f" Color palette: {_txt(arte.get('paleta_en'))[:110]}. Lighting: {_txt(arte.get('luz_en'))[:90]}."
    guia = d.get("guia_epoca_en") or {}
    if guia:
        lugar_txt += f" Must NOT contain: {_txt(guia.get('prohibido'))[:260]}. Period-accurate: {_txt(guia.get('permitido'))[:320]}."
    prompt = ESTILO.format(epoca=epoca, lugar=lugar) + cena_txt + "." + quem + NAO + lugar_txt   # se cortar, corta só o fim do guia
    gerar(prompt, saida, w, h, refs=refs)
    if not conferir(saida, f"{epoca}, {lugar}"):   # fora da época / posando / texto: tenta mais uma vez
        gerar(prompt + " Candid cinematic moment, characters in action, seen from the side or from behind, varied camera angle.", saida, w, h, refs=refs)
    return saida
