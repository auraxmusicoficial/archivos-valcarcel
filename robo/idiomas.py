"""Legendas (CC) e título/descrição traduzidos em 5 línguas para cada vídeo já publicado/agendado.
A narração continua em espanhol; quem tem o YouTube em outra língua vê o título traduzido e pode ligar a legenda na própria língua.
Roda na Comunidade: pega a legenda em espanhol que já está no vídeo, traduz por blocos (mantendo os tempos) e sobe as 5.
Cada vídeo é feito uma vez só (estado/idiomas.json). Se a cota do YouTube acabar, para e continua na próxima rodada."""
import json, os, re, time, urllib.request, urllib.error
from pathlib import Path
from ia import gerar
from youtube import token, _api, legenda

EST = Path(__file__).resolve().parent.parent / "estado"
LINGUAS = {"en": ("English", "inglés"), "pt": ("Português", "portugués de Brasil"), "fr": ("Français", "francés"),
           "it": ("Italiano", "italiano"), "de": ("Deutsch", "alemán")}


class CotaAcabou(Exception):
    pass


def _ler(nome, padrao):
    f = EST / nome
    return json.loads(f.read_text()) if f.exists() else padrao


def _salvar(nome, dados):
    (EST / nome).write_text(json.dumps(dados, ensure_ascii=False, indent=1))


def _get(url):
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + token()})
    return urllib.request.urlopen(req, timeout=60).read()


def _chamar(f, *a):
    try:
        return f(*a)
    except urllib.error.HTTPError as e:
        corpo = e.read()[:400].decode("utf-8", "ignore")
        if e.code == 403 and "quota" in corpo.lower():
            raise CotaAcabou()
        raise RuntimeError(f"HTTP {e.code} {corpo}")


def srt_espanhol(vid):
    lst = json.loads(_get(f"https://www.googleapis.com/youtube/v3/captions?part=snippet&videoId={vid}"))
    trilhas = lst.get("items", [])
    es = [t for t in trilhas if t["snippet"]["language"].startswith("es") and t["snippet"].get("trackKind") != "asr"]
    ja = {t["snippet"]["language"][:2] for t in trilhas}
    if not es:
        return None, ja
    return _get(f"https://www.googleapis.com/youtube/v3/captions/{es[0]['id']}?tfmt=srt").decode("utf-8"), ja


def _blocos(srt):
    return [b for b in re.split(r"\n\s*\n", srt.replace("\r", "").strip()) if b.strip()]


def traduzir_srt(srt, cod):
    """Traduz só o texto de cada bloco; números e tempos ficam iguais."""
    nome = LINGUAS[cod][1]
    blocos = _blocos(srt)
    cab, txt = [], []
    for b in blocos:
        ls = b.split("\n")
        i = next((k for k, l in enumerate(ls) if "-->" in l), 1)
        cab.append("\n".join(ls[:i + 1])); txt.append(" ".join(ls[i + 1:]).strip())
    out = list(txt)
    for ini in range(0, len(txt), 40):
        lote = {str(k): txt[k] for k in range(ini, min(ini + 40, len(txt)))}
        p = (f"Traduce al {nome} estas líneas de subtítulos de una serie de misterio y terror de FICCIÓN narrada por Julián. Traducción "
             "natural y fiel, con el mismo tono de suspenso, frases cortas de subtítulo. Nombres propios, 'Valcárcel', 'Real de Ánimas' y "
             "nombres de lugares quedan iguales. Devuelve SOLO JSON con las mismas claves: " + json.dumps(lote, ensure_ascii=False))
        for t in range(3):
            try:
                r = json.loads(gerar(p, sistema="Eres traductor profesional de subtítulos para series.", max_tokens=6000, json_saida=True))
                for k, v in r.items():
                    if k in lote and isinstance(v, str) and v.strip():
                        out[int(k)] = v.strip()
                break
            except Exception as e:
                print("tradução falhou, tento de novo:", str(e)[:120]); time.sleep(5)
    return "\n\n".join(f"{c}\n{t}" for c, t in zip(cab, out)) + "\n"


def traduzir_meta(titulo, descricao):
    p = ("Traduce el título y la descripción de este video de YouTube (serie de misterio y terror de FICCIÓN 'Los Archivos Valcárcel') a "
         "inglés (en), portugués de Brasil (pt), francés (fr), italiano (it) y alemán (de). Mantén igual: el nombre del canal, nombres propios, "
         "números de archivo, enlaces, @menciones, marcas de tiempo de capítulos y hashtags. Título de máximo 95 caracteres, atractivo y con "
         "el mismo formato ('Archivo Nº 038 · El Caso X: ... | Parte 1' → 'File No. 038 · The X Case: ... | Part 1'). "
         'Responde SOLO JSON: {"en": {"title": "...", "description": "..."}, "pt": {...}, "fr": {...}, "it": {...}, "de": {...}}\n\n'
         f"TÍTULO: {titulo}\n\nDESCRIPCIÓN:\n{descricao[:4000]}")
    r = json.loads(gerar(p, sistema="Eres traductor profesional de contenido para YouTube.", max_tokens=8000, json_saida=True))
    out = {}
    for cod in LINGUAS:
        x = r.get(cod) or {}
        if x.get("title"):
            out[cod] = {"title": x["title"][:100], "description": (x.get("description") or "")[:4900]}
    return out


def localizar(vid):
    """Título e descrição SÓ em espanhol (sem traduções): título traduzido atraía quem não entende o áudio em espanhol
    (ex.: brasileiro via o título em português, clicava, ouvia espanhol e saía sem se inscrever). As legendas continuam."""
    v = json.loads(_get(f"https://www.googleapis.com/youtube/v3/videos?part=snippet,localizations&id={vid}"))["items"][0]
    sn = v["snippet"]
    if not v.get("localizations") and sn.get("defaultLanguage") == "es":
        return False
    corpo = {"id": vid, "snippet": {"title": sn["title"], "description": sn.get("description", ""), "categoryId": sn.get("categoryId", "24"),
                                    "tags": sn.get("tags", []), "defaultLanguage": "es", "defaultAudioLanguage": "es"},
             "localizations": {}}
    _api("https://www.googleapis.com/youtube/v3/videos?part=snippet,localizations", corpo, "PUT")
    return True


def fazer(vid, com_legenda=True):
    """Devolve True quando o vídeo ficou completo nas 5 línguas."""
    feito = True
    if com_legenda:
        srt, ja = _chamar(srt_espanhol, vid)
        if srt is None:
            print("ainda sem legenda em espanhol:", vid); feito = False
        else:
            for cod, (nome, _) in LINGUAS.items():
                if cod in ja:
                    continue
                trad = traduzir_srt(srt, cod)
                _chamar(legenda, vid, trad, cod, nome); print(f"legenda {cod} enviada ({vid})")
    if _chamar(localizar, vid):
        print("título e descrição deixados só em espanhol:", vid)
    return feito


def rodar(forcar=False):
    """Uma rodada: até 2 vídeos pendentes. Fora da janela (fim do dia do YouTube) só roda se forçado, para não roubar cota dos uploads."""
    from datetime import datetime, timezone
    h = datetime.now(timezone.utc).hour
    if not forcar and not (3 <= h < 8):
        return
    feitos = _ler("idiomas.json", {})
    so_es = _ler("idiomas_so_es.json", {})
    videos = []
    pil = _ler("piloto/caso.json", {}).get("status", {}).get("1", {})
    if pil.get("video_id"):
        videos.append((pil["video_id"], True))
    for x in _ler("publicados.json", []):
        if x.get("video_id"):
            videos.append((x["video_id"], x.get("tipo") in ("longo", "piloto")))
    vistos = set(); videos = [v for v in videos if not (v[0] in vistos or vistos.add(v[0]))]
    for vid, _ in videos:   # tira títulos/descrições traduzidos de tudo que já foi publicado (uma vez por vídeo, barato)
        if not so_es.get(vid):
            try:
                _chamar(localizar, vid); so_es[vid] = True
            except CotaAcabou:
                break
            except Exception as e:
                print("AVISO tirar traduções", vid, str(e)[:150])
    _salvar("idiomas_so_es.json", so_es)
    n = 0
    for vid, longo in videos:
        if feitos.get(vid) or n >= 2:
            continue
        try:
            if fazer(vid, com_legenda=longo):
                feitos[vid] = True
            n += 1
        except CotaAcabou:
            print("cota do YouTube acabou; continuo na próxima rodada"); break
        except Exception as e:
            print("AVISO idiomas", vid, str(e)[:200]); n += 1
        _salvar("idiomas.json", feitos)
    _salvar("idiomas.json", feitos)


if __name__ == "__main__":
    import sys
    rodar(forcar="forcar" in sys.argv)
