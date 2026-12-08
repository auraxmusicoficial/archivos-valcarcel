"""Imagens realistas do Valcárcel (Cloudflare Workers AI, FLUX.2 klein, grátis por dia).
Cada personagem ganha um RETRATO de referência (512x512) uma vez; toda cena com ele manda esse retrato como imagem de referência,
então o rosto fica igual em todas as cenas e nas duas partes do caso. Conta o uso do dia e para sozinho quando a cota acaba."""
import base64, json, os, subprocess, time, zlib
from datetime import datetime
from pathlib import Path
from comum import BRT, EST, ler, salvar

MODELO = "@cf/black-forest-labs/flux-2-klein-4b"
ESTILO = ("ultra realistic photograph, 35mm film still from a dark mystery horror movie, low-key moody lighting, deep shadows, muted desaturated "
          "colors, subtle film grain, real skin texture, period accurate details. Era: {epoca}. Place: {lugar}. ")
NAO = (" Absolutely no written text, no letters, no words, no signs, no inscriptions, no watermark, no blood, no gore, no wounds, no nudity, not a painting, not a drawing, not 3D render.")


class CotaEsgotada(Exception):
    pass


def _uso():
    hoje = datetime.now(BRT).strftime("%Y-%m-%d")
    u = ler(EST / "cf_uso.json", {})
    return hoje, u if u.get("dia") == hoje else {"dia": hoje, "n": 0, "esgotou": False}


def _registrar(esgotou=False):
    hoje, u = _uso(); u["n"] += 0 if esgotou else 1; u["esgotou"] = u.get("esgotou") or esgotou
    salvar(EST / "cf_uso.json", u)


def cota_ok():
    return not _uso()[1].get("esgotou")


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


def cena(plano, pers, retratos, epoca, lugar, saida, w=1280, h=720):
    """pers = dict id->personagem; retratos = dict id->arquivo."""
    ids = [i for i in (plano.get("personajes") or []) if i in retratos][:2]
    quem = ""
    for k, i in enumerate(ids):
        p = pers[i]
        quem += (f" The person from reference image {k + 1} ({p.get('nombre')}, {p.get('aspecto_en')}, wearing {p.get('ropa_en')}) appears in "
                 f"the scene with exactly the same face.")
    cena_txt = plano.get("prompt_en") or "an old dark house at night"
    if "elias" in ids:   # o tio Elías morreu: só aparece em FOTOGRAFIAS antigas (porta-retratos, álbuns)
        cena_txt = ("an old framed photograph (black and white or faded color) seen on a wall or in an open photo album, showing: " + cena_txt)
    if "rodrigo" in ids:   # o patriarca só aparece no retrato a óleo
        cena_txt = "an antique 17th-century oil painting portrait in a heavy frame hanging in a dark stone staircase, showing: " + cena_txt
    prompt = ESTILO.format(epoca=epoca, lugar=lugar) + cena_txt + "." + quem + NAO
    return gerar(prompt, saida, w, h, refs=[retratos[i] for i in ids])
