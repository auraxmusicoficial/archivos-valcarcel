"""Efeitos sonoros e ambientes do Freesound (só licença CC0 = livre, sem crédito obrigatório).
Baixa uma vez e guarda na pasta sfx/ do repositório (as próximas rodadas não precisam baixar de novo)."""
import json, os, random, subprocess, urllib.parse, urllib.request
from pathlib import Path
from comum import RAIZ

PASTA = RAIZ / "sfx"
BUSCAS = {
    "puerta_golpe": "door slam", "puerta_cruje": "door creak", "pasos": "footsteps wooden floor", "cadenas": "chains rattle",
    "cuervo": "crow caw", "lobo": "wolf howl", "grito": "woman scream", "grito_lejano": "distant scream", "gruñido": "monster growl",
    "silla_arrastre": "chair drag", "trueno": "thunder", "golpes_puerta": "knocking door", "susurros": "creepy whispers",
    "latido": "heartbeat", "campana": "church bell", "perro_lejos": "dog barking distant", "vidrio_roto": "glass break",
    "reloj": "clock ticking", "caballo": "horse carriage", "telefono_antiguo": "old telephone ring", "estatica": "radio static",
    "respiracion": "heavy breathing", "risa_nino": "creepy child laugh", "madera_cruje": "wood creak", "agua_gotea": "water drip",
    "llave_cerradura": "key lock", "fosforo": "match strike", "golpe_seco": "impact hit",
    # ambientes (longos, em loop por baixo da narração)
    "amb_lluvia": "rain ambience", "amb_viento": "wind howling", "amb_tormenta": "thunderstorm rain", "amb_bosque_noche": "night forest crickets",
    "amb_fuego": "fireplace crackling", "amb_interior_silencio": "room tone old house", "amb_mar": "ocean waves night",
    "amb_ciudad_noche": "city night ambience", "amb_iglesia": "church interior ambience", "amb_drone": "dark ambient drone",
}


def _buscar(q, ambiente):
    k = os.environ["FREESOUND_KEY"]
    dur = "[20 TO 120]" if ambiente else "[0.3 TO 12]"
    url = ("https://freesound.org/apiv2/search/text/?" + urllib.parse.urlencode({
        "query": q, "filter": f'license:"Creative Commons 0" duration:{dur}', "sort": "rating_desc",
        "fields": "id,name,duration,previews", "page_size": 8, "token": k}))
    out = subprocess.run(["curl", "-sS", "--max-time", "60", url], capture_output=True, text=True).stdout
    return json.loads(out).get("results", [])


def enxugar(f, ambiente):
    """Deixa o arquivo leve para guardar no repositório (ambiente: até 75 s, mono)."""
    tmp = f.with_suffix(".tmp.mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-t", "75" if ambiente else "8", "-ac", "1" if ambiente else "2",
                    "-af", "loudnorm=I=-20:TP=-2" if ambiente else "loudnorm=I=-14:TP=-1",   # todo efeito com volume parecido e forte
                    "-ar", "44100", "-b:a", "80k" if ambiente else "112k", str(tmp)], check=True)
    tmp.replace(f)


def arquivos(tag, n=3):
    """Devolve até n arquivos do efeito (baixa do Freesound se ainda não tem)."""
    pasta = PASTA / tag; pasta.mkdir(parents=True, exist_ok=True)
    tem = sorted(pasta.glob("*.mp3"))
    if len(tem) >= n or tag not in BUSCAS:
        return tem
    try:
        for r in _buscar(BUSCAS[tag], tag.startswith("amb_")):
            f = pasta / f"{r['id']}.mp3"
            if f.exists():
                continue
            subprocess.run(["curl", "-sL", "--max-time", "90", "-o", str(f), r["previews"]["preview-hq-mp3"]], check=True)
            if f.stat().st_size < 5000:
                f.unlink(); continue
            enxugar(f, tag.startswith("amb_"))
            tem.append(f)
            if len(tem) >= n:
                break
    except Exception as e:
        print("AVISO freesound", tag, e)
    return sorted(tem)


def um(tag, rnd=random):
    if tag not in BUSCAS:   # a IA às vezes erra o nome (ex.: "risas_nino"): usa o mais parecido
        import difflib
        perto = difflib.get_close_matches(tag, list(BUSCAS), n=1, cutoff=0.6)
        if not perto:
            return None
        tag = perto[0]
    a = arquivos(tag)
    return rnd.choice(a) if a else None
