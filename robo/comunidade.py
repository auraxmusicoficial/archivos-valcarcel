"""COMUNIDADE de Los Archivos Valcárcel (roda a cada 3 horas):
1) Primeiro comentário em cada vídeo novo, quando ele vai ao ar: uma pergunta do Julián que puxa teorias.
2) Respostas aos comentários no tom do Julián: caloroso, curioso, sem spoilers (nunca diz se a teoria acertou).
   Comentário com sinal de risco à vida: NÃO responde; anota em comunidade/ATENCAO.md para o Felipe ver.
3) Post semanal para a aba Comunidade (o YouTube não deixa robô postar lá): texto + enquete salvos em comunidade/,
   prontos para o Felipe copiar e colar (sábado).
(Fixar comentário e curtir comentário não existem na API do YouTube.)"""
import json, os, re, time, urllib.request
from datetime import datetime, timedelta, timezone
from comum import BRT, EST, RAIZ, ler, salvar
from ia import gerar
from youtube import token
import lore

RISCO = re.compile(r"quiero morir|matarme|quitarme la vida|no quiero vivir|acabar con mi vida|suicid|hacerme da[ñn]o|cortarme|"
                   r"me quiero matar|no aguanto m[aá]s vivir|quero morrer|me matar|tirar minha vida", re.I)
SISTEMA = f"""Eres Julián Valcárcel respondiendo comentarios en tu canal de YouTube "Los Archivos Valcárcel" (historias de misterio y terror
de FICCIÓN: heredaste la casona de tu tío Elías y en el ático hay cientos de cajas con archivos de casos).
{lore.ESENCIA[:1500]}
Reglas para responder comentarios:
- Responde A LO QUE LA PERSONA ESCRIBIÓ, cálido, curioso y con humor tranquilo, como un amigo. 1 o 2 frases (máx. 220 caracteres).
- Si propone una teoría: agradécela, comenta algún detalle con intriga, y NUNCA digas si acertó ni reveles nada del final ("eso... lo veremos").
- Invita a seguir comentando o a ver la próxima parte, sin pedir suscripción en cada respuesta.
- Si alguien pregunta en serio si los casos son reales: responde con cariño que es una serie de ficción, pero manteniendo el misterio
  (ej.: "Es ficción... aunque las cajas siguen llegando 👀").
- Nunca reveles quién es el remitente ni qué era realmente el tío.
- El "nombre de quien comentó" úsalo solo si parece nombre real de persona; nunca escribas @ ni apodos con números.
- Sin enlaces, sin política, sin discusiones. Puedes usar 1 emoji (👀 🕯️ 📦 🔍).
- Si el comentario está en otro idioma, responde en ese idioma.
- Si es spam, publicidad, ofensa o nada que ver: responde exactamente PULAR.
- Si hay cualquier señal de que la persona piensa en quitarse la vida o hacerse daño: responde exactamente ALERTA."""
POR_DIA = 60
PASTA = RAIZ / "comunidade"


def api(url, dados=None):
    req = urllib.request.Request(url, json.dumps(dados).encode() if dados else None,
                                 {"Authorization": "Bearer " + token(), "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=60))


def caso_info(item):
    if item.get("tipo") == "piloto":
        return None
    c = ler(EST / "casos" / item.get("caso", "x") / "caso.json", None)
    return c["dossie"] if c else None


def primeiros_comentarios():
    pub = ler(EST / "publicados.json", []); feitos = set(ler(EST / "primeiro_comentario.json", []))
    agora = datetime.now(timezone.utc); mudou = False
    for it in pub:
        vid = it.get("video_id")
        if not vid or vid in feitos or it.get("tipo") == "short":
            continue
        if datetime.fromisoformat(it["publica"].replace("Z", "+00:00")) > agora:
            continue   # ainda não foi ao ar
        d = caso_info(it)
        if it.get("tipo") == "piloto":
            ped = ("Escribe el primer comentario de Julián en el episodio piloto del canal: una pregunta que invite a comentar qué creen que "
                   "guardaba la familia Valcárcel durante siglos y qué piensan del retrato de Don Rodrigo. 1 o 2 frases, máx. 230 caracteres, 1 emoji.")
        else:
            pers = ", ".join(p["nombre"] for p in (d or {}).get("personajes", []))
            ped = (f"Escribe el primer comentario de Julián en la Parte {it.get('parte')} del caso '{(d or {}).get('titulo')}'. Personajes: {pers}. "
                   + ("Pregunta quién creen que es el culpable o qué pasó realmente, y di que leerás las teorías en la Parte 2. "
                      if it.get("parte") == 1 else "Pregunta qué les pareció el final y si alguien lo vio venir. ")
                   + "Sin spoilers. 1 o 2 frases, máx. 230 caracteres, 1 emoji.")
        try:
            txt = re.sub(r"https?://\S+|@\S+", "", gerar(ped, sistema=SISTEMA, max_tokens=300)).strip().strip('"')[:400]
            api("https://www.googleapis.com/youtube/v3/commentThreads?part=snippet",
                {"snippet": {"videoId": vid, "topLevelComment": {"snippet": {"textOriginal": txt}}}})
            feitos.add(vid); mudou = True; print("primeiro comentário:", vid, txt[:80])
        except Exception as e:
            print("primeiro comentário falhou:", vid, str(e)[:150])
    if mudou:
        salvar(EST / "primeiro_comentario.json", sorted(feitos))


def pendentes(feitos, limite=300):
    canal = api("https://www.googleapis.com/youtube/v3/channels?part=id&mine=true")["items"][0]["id"]
    out, pagina = [], ""
    while len(out) < limite:
        r = api("https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&maxResults=100&order=time"
                f"&allThreadsRelatedToChannelId={canal}" + (f"&pageToken={pagina}" if pagina else ""))
        for it in r.get("items", []):
            s = it["snippet"]; c = s["topLevelComment"]["snippet"]
            if s["totalReplyCount"] == 0 and it["id"] not in feitos and c.get("authorChannelId", {}).get("value") != canal:
                out.append({"id": it["id"], "video": s.get("videoId"), "autor": c.get("authorDisplayName", ""),
                            "texto": re.sub(r"<[^>]+>", " ", c.get("textOriginal") or c.get("textDisplay", "")).strip()})
        pagina = r.get("nextPageToken")
        if not pagina:
            break
    return out


def anotar_atencao(c):
    PASTA.mkdir(exist_ok=True); f = PASTA / "ATENCAO.md"
    antigo = f.read_text() if f.exists() else "# Comentários que precisam do Felipe (o robô NÃO respondeu)\n\n"
    f.write_text(antigo + f"- {datetime.now(BRT):%d/%m %H:%M} — \"{c['texto'][:300]}\" — https://www.youtube.com/watch?v={c['video']}&lc={c['id']}\n"
                 "  Sugestão: responder com acolhimento e indicar ajuda profissional ou a linha de crise do país da pessoa.\n")


def responder(maximo=15):
    feitos = ler(EST / "comentarios_respondidos.json", [])
    hoje = datetime.now(BRT).strftime("%Y-%m-%d"); cont = ler(EST / "comentarios_cota.json", {}); usados = cont.get(hoje, 0)
    if usados >= POR_DIA:
        return print("limite de respostas de hoje atingido")
    lista = pendentes(set(feitos))[:min(maximo, POR_DIA - usados)]
    print("comentários sem resposta:", len(lista))
    titulos = {}
    ids = list({c["video"] for c in lista if c["video"]})
    for k in range(0, len(ids), 50):
        for v in api("https://www.googleapis.com/youtube/v3/videos?part=snippet&id=" + ",".join(ids[k:k + 50])).get("items", []):
            titulos[v["id"]] = v["snippet"]["title"]
    n, recentes = 0, []
    for c in lista:
        if not c["texto"]:
            feitos.append(c["id"]); continue
        if RISCO.search(c["texto"]):
            anotar_atencao(c); feitos.append(c["id"]); continue
        bruto = c["autor"].lstrip("@")
        autor = bruto.split()[0] if (" " in bruto and bruto.split()[0].isalpha() and not c["autor"].startswith("@")) else "(sin nombre)"
        ped = (f"Video: \"{titulos.get(c['video'], '')}\"\nNombre de quien comentó: {autor}\nComentario: \"{c['texto'][:600]}\"\n"
               f"No empieces igual que estas respuestas recientes: {recentes[-4:]}\nEscribe solo la respuesta.")
        try:
            resp = gerar(ped, sistema=SISTEMA, max_tokens=300).strip().strip('"')
        except Exception as e:
            print("IA falhou:", e); break
        if resp.upper().startswith("ALERTA"):
            anotar_atencao(c); feitos.append(c["id"]); continue
        if resp.upper().startswith("PULAR") or len(resp) < 3:
            feitos.append(c["id"]); continue
        resp = re.sub(r"@\S+", "", re.sub(r"https?://\S+", "", resp)).replace("  ", " ").strip()[:400]
        try:
            api("https://www.googleapis.com/youtube/v3/comments?part=snippet", {"snippet": {"parentId": c["id"], "textOriginal": resp}})
            feitos.append(c["id"]); n += 1; recentes.append(resp[:40]); print(f"respondido: {c['texto'][:50]!r} -> {resp[:80]!r}")
        except Exception as e:
            print("YouTube recusou:", str(e)[:150])
        time.sleep(4)
    salvar(EST / "comentarios_respondidos.json", feitos[-5000:])
    cont[hoje] = usados + n; salvar(EST / "comentarios_cota.json", {k: v for k, v in cont.items() if k >= hoje})
    print(f"ok comentários: {n} respondidos")


def trailer_piloto():
    """Quando o piloto vai ao ar, vira o trailer do canal (vídeo que aparece para quem ainda não é inscrito)."""
    if ler(EST / "trailer.json", {}).get("ok"):
        return
    pil = ler(EST / "piloto" / "caso.json", {}).get("status", {}).get("1", {})
    if not pil.get("video_id") or datetime.fromisoformat(pil["publica"].replace("Z", "+00:00")) > datetime.now(timezone.utc):
        return
    ch = api("https://www.googleapis.com/youtube/v3/channels?part=brandingSettings&mine=true")["items"][0]
    b = ch["brandingSettings"]; b.setdefault("channel", {})["unsubscribedTrailer"] = pil["video_id"]
    req = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=brandingSettings",
                                 json.dumps({"id": ch["id"], "brandingSettings": b}).encode(),
                                 {"Authorization": "Bearer " + token(), "Content-Type": "application/json"}, method="PUT")
    urllib.request.urlopen(req, timeout=60)
    salvar(EST / "trailer.json", {"ok": True, "video_id": pil["video_id"]}); print("piloto virou o trailer do canal")


def post_semanal():
    """Sábado: texto + enquete para a aba Comunidade (Felipe copia e cola)."""
    agora = datetime.now(BRT)
    if agora.weekday() != 5:
        return
    f = PASTA / f"{agora:%Y-%m-%d}.md"
    if f.exists():
        return
    at = ler(EST / "atual.json", {}); c = ler(EST / "casos" / at.get("caso", "x") / "caso.json", None)
    d = (c or {}).get("dossie") or {}
    st = (c or {}).get("status", {})
    saiu1 = st.get("1") and datetime.fromisoformat(st["1"]["publica"].replace("Z", "+00:00")) <= agora
    if d and saiu1:
        foco = (f"el caso '{d.get('titulo')}' (Parte 1 ya publicada, Parte 2 todavía no): encuesta '¿Quién crees que es el culpable?' con 4 "
                f"opciones que sean personajes del caso ({', '.join(p['nombre'] for p in d.get('personajes', []))}), sin revelar la respuesta.")
    else:
        foco = "el misterio del ático: encuesta sobre qué creen que guardaba la familia Valcárcel o quién envía las cajas (4 opciones intrigantes)."
    try:
        m = json.loads(gerar(
            f"Escribe una publicación para la pestaña Comunidad de YouTube del canal, sobre {foco} Responde SOLO JSON: "
            '{"post": "texto de Julián, 2 a 4 frases, con 1 o 2 emojis", "pregunta": "pregunta de la encuesta, máx 100 caracteres", '
            '"opciones": ["4 opciones, cada una máx 60 caracteres"]}', sistema=SISTEMA, max_tokens=800, json_saida=True))
    except Exception as e:
        return print("post semanal falhou:", e)
    PASTA.mkdir(exist_ok=True)
    ops = "\n".join(f"{i + 1}. {o}" for i, o in enumerate(m.get("opciones", [])[:4]))
    f.write_text(f"# Post da semana — {agora:%d/%m/%Y}\n\n"
                 "**Como usar (Felipe):** no app do YouTube, toque em **+ → Criar post**, cole o TEXTO, toque em **Enquete** e cole a "
                 "pergunta e as 4 opções.\n\n## TEXTO\n\n" + m.get("post", "") + f"\n\n## ENQUETE\n\n**Pergunta:** {m.get('pregunta', '')}\n\n{ops}\n")
    print("post semanal salvo em", f)



def estatisticas():
    """Números do canal e de cada vídeo -> estado/estatisticas.json."""
    import urllib.request
    from youtube import token
    h = {"Authorization": "Bearer " + token()}
    def get(u):
        return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=60))
    ch = get("https://www.googleapis.com/youtube/v3/channels?part=statistics&mine=true")["items"][0]["statistics"]
    ids = [x["video_id"] for x in ler(EST / "publicados.json", []) if x.get("video_id")]
    lista = []
    for i in range(0, len(ids), 50):
        for v in get("https://www.googleapis.com/youtube/v3/videos?part=statistics,snippet,status&id=" + ",".join(ids[i:i + 50])).get("items", []):
            st = v.get("statistics", {})
            lista.append({"id": v["id"], "titulo": v["snippet"]["title"][:70], "publicado": v["snippet"].get("publishedAt"),
                          "status": v["status"].get("privacyStatus"), "views": int(st.get("viewCount", 0)),
                          "likes": int(st.get("likeCount", 0)), "coment": int(st.get("commentCount", 0))})
    salvar(EST / "estatisticas.json", {"inscritos": ch.get("subscriberCount"), "views_total": ch.get("viewCount"), "lista": lista})
    print(f"ESTATISTICAS: {ch.get('subscriberCount')} inscritos, {ch.get('viewCount')} views")


if __name__ == "__main__":
    for etapa in (trailer_piloto, primeiros_comentarios, responder, post_semanal):
        try:
            etapa()
        except Exception as e:
            print("etapa falhou:", etapa.__name__, e)
    try:
        estatisticas()
    except Exception as e:
        print("etapa falhou: estatísticas", e)
    try:   # legendas e títulos em 5 línguas (en, pt, fr, it, de)
        import idiomas
        idiomas.rodar(forcar=os.environ.get("FORCAR") == "1")
    except Exception as e:
        print("etapa falhou: idiomas", e)
