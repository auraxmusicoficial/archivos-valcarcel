"""Robô de Los Archivos Valcárcel — roda várias vezes por dia no GitHub Actions e faz o que estiver pendente:
1) SHORT do dia (19h de Brasília = 16h no México): sempre do caso longo atual, em pares (Parte 1 e 2), um por dia;
2) CASO LONGO: cria o caso, gera retratos e cenas aos poucos (cota grátis diária), monta e agenda
   Parte 1 (terça 21h) e Parte 2 (sexta 21h). A Parte 2 comenta as teorias deixadas nos comentários da Parte 1.
Uso: python3 main.py [teste]   (teste = monta 1 Short e não publica)"""
import json, os, random, re, shutil, sys, traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path
from comum import BRT, EST, RAIZ, dur, ler, salvar
import caso as CASO, imagens as IMG, lore

HORA_SHORT = (19, 0)
# a partir de 14/12/2026 (combinado com Felipe em 09/12): 2 casos por semana = 4 vídeos longos (seg, qua, sex, dom às 21h) e 2 Shorts por dia
INICIO_RITMO = datetime(2026, 12, 14, 0, 0, tzinfo=BRT)
SLOTS_LONGO = {0: (21, 0), 2: (21, 0), 4: (21, 0), 6: (21, 0)}
HORAS_SHORT_RITMO = [(12, 0), (19, 0)]
HORIZONTE = timedelta(days=8)   # mantém a próxima semana inteira pronta e agendada
CASOS = EST / "casos"; LORE_RT = EST / "lore" / "retratos"; PILOTO = EST / "piloto"
# primeira semana (combinado com Felipe em 07/12/2026): piloto quarta, Arquivo 1 Parte 1 sexta, Parte 2 domingo — depois terça e sexta
PILOTO_SLOT = datetime(2026, 12, 9, 21, 0, tzinfo=BRT)
PRIMEIRO_P1 = datetime(2026, 12, 11, 21, 0, tzinfo=BRT)
PRIMEIRO_P2 = datetime(2026, 12, 13, 21, 0, tzinfo=BRT)
ROTACAO = ["familia", "pregunta", "casa", "curiosidad"]   # antigo (não usado desde 15/12/2026: repetia a premissa e a "caja sin remitente")
# Shorts agora são CAPÍTULOS de cada caso (minissérie em ordem que leva ao vídeo longo); só quando não há capítulo sobra um da família
FAMILIA_TEMAS = ["el valle donde no cantan los pájaros", "los albañiles que construyeron el ático", "la epidemia de 1737",
                 "el guardián de cada generación de la familia", "los revolucionarios que no se atrevieron a entrar a la casona",
                 "las fotos donde el tío Elías siempre mira a la cámara", "el retrato de Don Rodrigo con la caja a sus pies",
                 "el incendio de 1858 y la desaparición de Tomás"]
NUM_ES = {1: "uno", 2: "dos"}
DIAS_ES = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
AVISO = ("⚠️ Historia de FICCIÓN. Personajes, lugares y hechos son inventados; cualquier parecido con la realidad es coincidencia. "
         "Imágenes creadas con inteligencia artificial y videos de Pixabay; efectos de sonido de Freesound (CC0).")


def agora():
    return datetime.now(BRT)


def iso(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def git_salvar(msg):
    import subprocess
    g = "git -c user.name=robo -c user.email=robo@users.noreply.github.com"   # identidade também no pull (o rebase cria commits)
    subprocess.run(f"git add estado sfx; {g} commit -qm '{msg}'; for i in 1 2 3; do {g} pull -q --rebase -X theirs && git push -q && break; sleep 5; done",
                   shell=True, cwd=RAIZ)


def proximo_slot(depois):
    d = depois
    for i in range(15):
        dia = (d + timedelta(days=i)).date()
        wd = dia.weekday()
        if wd in SLOTS_LONGO:
            hh, mm = SLOTS_LONGO[wd]
            s = datetime(dia.year, dia.month, dia.day, hh, mm, tzinfo=BRT)
            if s > depois:
                return s
    raise RuntimeError("sem slot")


def playlists_links():
    """Links fixos que vão em toda descrição: o piloto ("empieza aquí") e a playlist com todos os arquivos em ordem."""
    pl = ler(EST / "playlists.json", {}); pil = ler(PILOTO / "caso.json", {}).get("status", {}).get("1", {})
    txt = ""
    if pil.get("video_id"):
        txt += f"\n▶️ Empieza aquí (episodio piloto): https://youtu.be/{pil['video_id']}"
    if pl.get("todos"):
        txt += f"\n📂 Todos los archivos, en orden: https://www.youtube.com/playlist?list={pl['todos']}"
    return txt


def colocar_em_playlists(vid, caso_id=None, nome_caso=None, temporada=1):
    """Todo vídeo longo entra na playlist geral (em ordem) e, se for caso, na playlist do caso (Parte 1 e Parte 2)."""
    from youtube import playlist, na_playlist
    pl = ler(EST / "playlists.json", {})
    try:
        if not pl.get("todos"):
            pl["todos"] = playlist("Los Archivos Valcárcel · Todos los archivos, en orden",
                                   "Empieza por el episodio piloto y sigue caso por caso. Historias de FICCIÓN.")
        na_playlist(pl["todos"], vid)
        tk = f"temporada_{temporada}"
        if not pl.get(tk):
            pl[tk] = playlist(f"Los Archivos Valcárcel · Temporada {temporada}", f"Temporada {temporada} de Los Archivos Valcárcel, en orden. Historias de FICCIÓN.")
        na_playlist(pl[tk], vid)
        if caso_id:
            casos = pl.setdefault("casos", {})
            if not casos.get(caso_id):
                casos[caso_id] = playlist(nome_caso[:140], f"{nome_caso} — Parte 1 y Parte 2. Historia de FICCIÓN de Los Archivos Valcárcel.")
            na_playlist(casos[caso_id], vid)
    except Exception as e:
        print("AVISO playlist:", str(e)[:150])
    salvar(EST / "playlists.json", pl)


def retratos(pers, epoca, lugar, pasta):
    pasta.mkdir(parents=True, exist_ok=True); out = {}
    for p in pers:
        f = pasta / f"{p['id']}.jpg"
        if not f.exists():
            IMG.retrato(p, epoca, lugar, f); print("retrato:", p.get("nombre"))
        out[p["id"]] = f
    return out


# ---------------------------------------------------------------- SHORTS
def gerar_imagens(planos, pers, rts, d, pasta, prefixo, w, h):
    """Gera as imagens que faltam do storyboard. Imagem que falha vira vídeo. Cota acabou = levanta CotaEsgotada."""
    (pasta / prefixo.split("/")[0]).mkdir(parents=True, exist_ok=True)
    for j, pl in enumerate(planos):
        if pl.get("tipo") != "img":
            continue
        rel = f"{prefixo}{j}.jpg"
        if not (pasta / rel).exists():
            try:
                IMG.cena(pl, pers, rts, d.get("epoca"), d.get("lugar"), pasta / rel, w=w, h=h, d=d, cenarios=d.get("_cenarios"))
            except IMG.CotaEsgotada:
                raise
            except Exception as e:
                print("cena falhou, vira vídeo:", e); pl["tipo"] = "vid"; pl.setdefault("busca_en", "candle dark room"); continue
        pl["_arquivo"] = rel


def confirmar_videos(planos, d, semente=0):
    """Antes de gerar imagens: cada plano de vídeo procura um vídeo de banco CONFIRMADO pela visão; se não achar, vira imagem."""
    import longa
    rnd = random.Random(semente); usados = set()
    for pl in planos:
        if pl.get("tipo") != "vid" or pl.get("_video") or pl.get("_conferido"):
            continue
        tr = re.sub(r"\[[^\]]*\]", "", pl.get("trecho") or "")
        h = longa.escolher_video(pl.get("busca_en") or "dark night", tr, str(d.get("epoca", "")), rnd, usados)
        pl["_conferido"] = True
        if h:
            pl["_video"] = h
        else:
            pl["tipo"] = "img"; pl["personajes"] = []
            pl["prompt_en"] = f"{pl.get('busca_en') or 'dark old room'}, dark eerie cinematic scene matching: {tr[:200]}"


def aprovar(video, vertical, titulo, longo, minimo, maximo):
    """Revisor final: se o vídeo tiver erro grave, NÃO sobe (o robô refaz na próxima rodada)."""
    import qa
    erros = qa.video(video, vertical=vertical, titulo=titulo, longo=longo)
    d_ = dur(video)
    if not (minimo <= d_ <= maximo):
        erros.append(f"duração fora do esperado: {d_:.0f}s")
    if erros:
        raise RuntimeError("REVISOR reprovou o vídeo, não vou subir: " + "; ".join(erros))


# ---------------- orçamento de imagens (a cota grátis rende ~40 imagens por dia) ----------------
LIMITE_IMG_PARTE = 45    # imagens NOVAS por parte de vídeo longo; o resto reaproveita a imagem mais parecida já feita
LIMITE_IMG_SHORT = 4     # imagens NOVAS por Short; o resto vem do acervo do caso
_VAZIAS = set("with from into that this their there over under near dark scene shot light very while inside outside wooden".split())


def _palavras(t):
    return {w for w in re.findall(r"[a-z]{4,}", str(t or "").lower()) if w not in _VAZIAS}


ATMOSFERA = ["candle flame dark", "fog night forest", "rain window night", "old stone wall shadows", "storm clouds night", "moon clouds night"]
ATMOSFERA_HOJE = ["candle flame dark", "rain window night", "dust light beam dark", "old wooden stairs dark"]
_HOJE = set("attic envelope envelopes seal cardboard boxes archive archives ledger flashlight julian sweater".split())


def _mundo(pl):
    """'hoje' = Julián no sótão/casona hoje; 'caso' = a história na época do caso. Uma imagem nunca troca de mundo."""
    if pl.get("_modo") in ("conversa",):
        return "hoje"
    if pl.get("_modo") == "historia":
        return "caso"
    return "hoje" if _palavras(pl.get("prompt_en")) & _HOJE else "caso"


def _prioridade(pl, anterior_esc):
    return (3 * len(pl.get("objetos") or []) + 2 * len([x for x in (pl.get("personajes") or []) if x not in ("elias", "rodrigo")])
            + (2 if pl.get("escenario") and pl.get("escenario") != anterior_esc else 0) + 1)


def orcamento(planos, limite, existe, primeiro_novo=False):
    """Marca como reaproveitamento (_reuso) os planos de imagem menos importantes, para gerar no máximo `limite` imagens novas.
    primeiro_novo: a 1ª imagem (a capa do Short) é sempre nova (19/12/2026: capas iguais por reaproveitamento)."""
    imgs = [pl for pl in planos if pl.get("tipo") == "img"]
    if primeiro_novo and imgs and not existe(imgs[0]):
        imgs[0]["_capa"] = True
    feitos = [pl for pl in imgs if existe(pl)]
    resto = [pl for pl in imgs if not existe(pl)]
    vagas = max(0, limite - len(feitos))
    esc_ant, notas = None, []
    for pl in imgs:
        if pl in resto:
            notas.append((_prioridade(pl, esc_ant), -len(notas), pl))
        esc_ant = pl.get("escenario") or esc_ant
    notas.sort(key=lambda x: (1 if x[2].get("_capa") else 0, x[0], x[1]), reverse=True)
    for k, (_, _, pl) in enumerate(notas):
        pl["_reuso"] = k >= max(vagas, 1 if pl.get("_capa") else 0)
    return sum(1 for pl in resto if not pl["_reuso"])


def reaproveitar(planos, acervo, unico=False, max_reuso=None):
    """Cada plano marcado _reuso recebe a imagem já feita mais parecida (mesmo lugar, mesmos personagens e objetos, mesma ação),
    sem repetir a imagem do plano vizinho. acervo = [{"arq", "pers", "esc", "objs", "pal"}]."""
    usos, ant = {}, None
    for k, pl in enumerate(planos):
        if pl.get("tipo") == "img" and pl.get("_reuso") and not pl.get("_arquivo") and acervo:
            pers, objs, pal = set(pl.get("personajes") or []), set(pl.get("objetos") or []), _palavras(pl.get("prompt_en"))
            prox = planos[k + 1].get("_arquivo") if k + 1 < len(planos) else None
            mundo = _mundo(pl)
            def nota(a):
                j = len(pal & a["pal"]) / (len(pal | a["pal"]) or 1)
                return (4 * bool(pl.get("escenario") and a["esc"] == pl.get("escenario")) + 3 * len(pers & a["pers"]) - 2 * len(a["pers"] - pers)
                        + 2 * len(objs & a["objs"]) + 14 * j - 1.5 * usos.get(a["arq"], 0) - (10 if a["arq"] in (ant, prox) else 0)
                        - (20 if a.get("mundo") and a["mundo"] != mundo else 0))
            def parecido(a):
                return (bool(pl.get("escenario") and a["esc"] == pl.get("escenario")) or bool(pers & a["pers"]) or bool(objs & a["objs"])
                        or len(pal & a["pal"]) / (len(pal | a["pal"]) or 1) >= 0.12) and a.get("mundo", mundo) == mundo
            bons = [a for a in acervo if parecido(a) and a["arq"] not in (ant, prox) and not (unico and usos.get(a["arq"]))
                    and not (max_reuso is not None and usos.get(a["arq"], 0) >= max_reuso)]
            if not bons:   # nada parecido de verdade: cena de atmosfera (melhor que uma imagem errada)
                pl["tipo"] = "vid"; pl["busca_en"] = ATMOSFERA[k % len(ATMOSFERA)] if mundo == "caso" else ATMOSFERA_HOJE[k % len(ATMOSFERA_HOJE)]
                continue
            melhor = max(bons, key=nota)
            pl["_arquivo"] = melhor["arq"]; usos[melhor["arq"]] = usos.get(melhor["arq"], 0) + 1
        if pl.get("_arquivo"):
            ant = pl["_arquivo"]


def acervo_de(planos, base, pasta_raiz):
    out = []
    for pl in planos:
        if pl.get("tipo") == "img" and pl.get("_arquivo") and not pl.get("_reuso") and (pasta_raiz / pl["_arquivo"]).exists():
            out.append({"arq": os.path.relpath(pasta_raiz / pl["_arquivo"], base), "pers": set(pl.get("personajes") or []),
                        "esc": pl.get("escenario"), "objs": set(pl.get("objetos") or []), "pal": _palavras(pl.get("prompt_en")),
                        "mundo": _mundo(pl)})
    return out


def acervo_cenarios(d, base):
    return [{"arq": os.path.relpath(f, base), "pers": set(), "esc": eid, "objs": set(), "mundo": "caso",
             "pal": _palavras(next((e.get("descripcion_en") for e in d.get("escenarios", []) if e["id"] == eid), ""))}
            for eid, f in (d.get("_cenarios") or {}).items() if Path(f).exists()]


MAX_USOS_IMG = 2   # cada imagem aparece em no máximo 2 Shorts (19/12/2026)


def usos_imagens():
    """Quantas vezes cada imagem (caminho completo) já apareceu em Shorts."""
    cont = {}
    for f in CASOS.glob("*/short_*.json"):
        try:
            sj = json.loads(f.read_text())
        except Exception:
            continue
        for pl in sj.get("planos") or []:
            if pl.get("tipo") == "img" and pl.get("_arquivo"):
                k = str((f.parent / pl["_arquivo"]).resolve()); cont[k] = cont.get(k, 0) + 1
    return cont


def acervo_shorts(base, caso_id=None):
    """Imagens verticais dos Shorts já feitos DO MESMO CASO (nunca de outro caso: época e lugares diferentes),
    só as que ainda apareceram menos de MAX_USOS_IMG vezes."""
    out, cont = [], usos_imagens()
    for f in CASOS.glob("*/short_*.json"):
        if caso_id and f.parent.name != caso_id:
            continue
        try:
            sj = json.loads(f.read_text())
        except Exception:
            continue
        out += [a for a in acervo_de(sj.get("planos") or [], base, f.parent)
                if cont.get(str((Path(base) / a["arq"]).resolve()), 0) < MAX_USOS_IMG]
    vistos, uni = set(), []
    for a in out:
        if a["arq"] not in vistos:
            vistos.add(a["arq"]); uni.append(a)
    return uni


def subir_legenda(vid, legendas):
    if not legendas:
        return
    try:
        import longa
        from youtube import legenda
        legenda(vid, longa.srt(legendas)); print("legenda (CC) enviada")
    except Exception as e:
        print("AVISO legenda:", str(e)[:150])


def cenarios_todos(c):
    """Imagem de referência fixa de cada cenário do caso (consistência dos lugares em todas as cenas e nas 2 partes)."""
    d = c["dossie"]; pasta = CASOS / c["id"] / "cenarios"; pasta.mkdir(parents=True, exist_ok=True); out = {}
    for e in d.get("escenarios", []):
        f = pasta / f"{e['id']}.jpg"
        if not f.exists():
            IMG.referencia_cenario(e, d.get("epoca"), d.get("lugar"), d.get("guia_epoca_en") or {}, f); print("cenário:", e.get("nombre"))
        out[e["id"]] = str(f)
    d["_cenarios"] = out
    return out


def retratos_todos(c):
    d = c["dossie"]
    if not d.get("escenarios"):
        CASO.ambientacao(d); salvar(CASOS / c["id"] / "caso.json", c)
    cenarios_todos(c)
    pers = {p["id"]: p for p in d["personajes"]}
    rts = retratos(list(pers.values()), d.get("epoca"), d.get("lugar"), CASOS / c["id"] / "retratos")
    fx = {p["id"]: p for p in lore.FIXOS}
    rts.update(retratos(lore.FIXOS, "1612 to today", "Real de Ánimas, Mexico", LORE_RT)); pers.update(fx)
    return pers, rts


def casos_fila():
    return [c for c in (ler(CASOS / cid / "caso.json", None) for cid in ler(EST / "fila_casos.json", [])) if c]


def _pub(c, k):
    st = c.get("status", {}).get(k)
    return datetime.fromisoformat(st["publica"].replace("Z", "+00:00")) if st else None


def escolher_tipo_short(alvo, sh_estado):
    """Qual Short sai nesse horário: o próximo CAPÍTULO do caso cujo vídeo longo vem mais cedo (para criar expectativa);
    se não houver capítulo sobrando, um fato da família Valcárcel ainda não contado."""
    if not sh_estado.get("julian"):
        return "julian", caso_atual()
    caso_atual()   # garante que o próximo caso já existe
    futuros, recentes, sem_data = [], [], []
    for c in casos_fila():
        if sh_estado.get(f"{c['id']}:cap", 0) >= CASO.N_CAPITULOS:
            continue
        pubs = [x for x in (_pub(c, "1"), _pub(c, "2")) if x]
        prox = [x for x in pubs if x > alvo]
        if prox:
            futuros.append((min(prox), c))
        elif pubs and max(pubs) > alvo - timedelta(days=6):
            recentes.append((max(pubs), c))
        elif not pubs:
            sem_data.append(c)
    if futuros:
        return "capitulo", min(futuros, key=lambda x: x[0])[1]
    if sem_data:   # o próximo caso (ainda sem data) vem antes de um caso que já terminou
        return "capitulo", sem_data[0]
    if recentes:
        return "capitulo", max(recentes, key=lambda x: x[0])[1]
    return "familia", caso_atual()


def textos_shorts_anteriores(exceto=None):
    """Todos os textos de Shorts já escritos (de todos os casos), para nunca repetir locução."""
    out = []
    for f in CASOS.glob("*/short_*.json"):
        if exceto and Path(f) == Path(exceto):
            continue
        x = ler(f, None)
        if isinstance(x, dict) and x.get("texto"):
            out.append(x["texto"])
    return out


def cta_capitulo(c, n, cap, alvo):
    p = cap.get("parte", 1); quando = _pub(c, str(p))
    if quando and quando <= alvo:
        fim = f"La Parte {NUM_ES[p]} completa ya está en el canal: ahí está todo lo que no te puedo contar aquí."
    elif quando:
        fim = f"La Parte {NUM_ES[p]} se estrena este {DIAS_ES[quando.astimezone(BRT).weekday()]} en el canal."
    else:
        fim = "El caso completo llega muy pronto al canal."
    if n < CASO.N_CAPITULOS:
        return f"Sígueme para el capítulo {n + 1}. {fim}"
    return f"Y el final... solo en el video completo. {fim}"


def horarios_short(janela=36):
    """Próximos horários de Short ainda sem vídeo (até 36 h à frente)."""
    out, pub = [], {p.get("publica") for p in ler(EST / "publicados.json", []) if p.get("tipo") == "short"}
    for dia in range(0, 3):
        base = (agora() + timedelta(days=dia)).replace(second=0, microsecond=0)
        horas = HORAS_SHORT_RITMO if base >= INICIO_RITMO else [HORA_SHORT]
        for hh, mm in horas:
            t = base.replace(hour=hh, minute=mm)
            if agora() + timedelta(hours=1, minutes=30) < t < agora() + timedelta(hours=janela) and iso(t) not in pub:
                out.append(t)
    return sorted(out)


def fazer_short(teste=False, alvo=None):
    if alvo is None:
        hs = horarios_short(72 if teste else 36)   # no teste, pega o próximo horário livre mesmo se estiver mais longe
        if not hs:
            return print("Shorts dos próximos horários já agendados")
        alvo = hs[0]
    pub = ler(EST / "publicados.json", [])
    if not teste and any(p.get("tipo") == "short" and p.get("publica") == iso(alvo) for p in pub):
        return print("Short de", alvo.strftime("%d/%m %H:%M"), "já agendado")
    if not teste:
        try:
            from youtube import ja_agendado
            if ja_agendado(iso(alvo)):
                return print("Short já está no YouTube para", alvo)
        except Exception as e:
            print("AVISO conferência YouTube:", e)
    sh_est = ler(EST / "shorts_estado.json", {})
    pend = (sh_est.get("pendentes") or {}).get(iso(alvo))
    if pend:
        tipo, c = pend["tipo"], ler(CASOS / pend["caso"] / "caso.json", None)
    else:
        tipo, c = escolher_tipo_short(alvo, sh_est)
    d = c["dossie"]; pc = CASOS / c["id"]
    arq = Path(RAIZ / pend["arq"]) if pend else pc / f"short_{tipo}_{alvo.strftime('%Y%m%d%H')}.json"
    s = ler(arq, None)
    if s and not s.get("planos"):   # texto pronto mas sem storyboard: refaz só o storyboard
        s["planos"] = CASO.storyboard({**d, "personajes": d["personajes"] + lore.FIXOS,
                                       "guia_visual": "El tío Elías está muerto: aparece SOLO en fotografías antiguas. Julián nunca muestra el rostro."},
                                      s["texto"], "historia" if tipo.startswith("resumo") or tipo == "capitulo" else "conversa_short", alvo=14, vertical=True,
                                      prop="unos siete de cada diez")
        salvar(arq, s)
    if not s:
        if tipo == "capitulo":
            caps = ler(pc / "capitulos.json", None)
            if not caps:
                caps = CASO.capitulos(d, textos_shorts_anteriores(), sh_est.get("historico", []))
                salvar(pc / "capitulos.json", caps)
            n = sh_est.get(f"{c['id']}:cap", 0)
            ant = textos_shorts_anteriores()
            while n < len(caps) and (CASO.titulo_repetido(caps[n].get("gancho", ""), sh_est.get("historico", []))
                                     or any(CASO.parecido(caps[n]["texto"], t) > 0.2 for t in ant)):
                print("capítulo", n + 1, "parece um Short que já saiu: pulo"); n += 1
            if n >= len(caps):
                sh_est[f"{c['id']}:cap"] = CASO.N_CAPITULOS; salvar(EST / "shorts_estado.json", sh_est)
                return fazer_short(teste, alvo)
            cap = caps[n]; num = n + 1
            nome = d.get("titulo", "").split(":")[0].strip()
            s = {"titulo": titulo_capitulo(nome, cap.get("parte", 1), num, cap.get("gancho", "")),
                 "texto": f"{nome}. Capítulo {num}. " + cap["texto"] + " " + cta_capitulo(c, num, cap, alvo),
                 "capitulo": num, "parte_longo": cap.get("parte", 1),
                 "fim": (f"CAPÍTULO {num + 1} ➜" if num < CASO.N_CAPITULOS else "EL FINAL\\NEN EL CANAL"),
                 "cartela": {"numero": d.get("numero"), "nome": nome}}
            sh_est[f"{c['id']}:cap"] = num   # reservado (se falhar depois, o arquivo pendente guarda o texto)
        elif tipo == "familia":
            usados = sh_est.get("familia_usados", [])
            livres = [t for t in FAMILIA_TEMAS if t not in usados] or FAMILIA_TEMAS
            tema = livres[0]; sh_est["familia_usados"] = usados + [tema]
            s = CASO.short_unico("familia", None, False, sh_est.get("historico", []),
                                 extra=f"Tema OBLIGATORIO de este Short (no otro): {tema}.")
        elif tipo in ("resumo1", "resumo2"):
            par = ler(pc / "shorts_resumo.json", None)
            if not par:
                par = CASO.par_shorts(d, 0); salvar(pc / "shorts_resumo.json", par)
            s = par[0 if tipo == "resumo1" else 1]
        else:
            ctx = d if tipo in ("pregunta", "curiosidad") else None
            ja_saiu = bool(c.get("status", {}).get("1")) and datetime.fromisoformat(c["status"]["1"]["publica"].replace("Z", "+00:00")) <= alvo
            n_casos = ler(EST / "pista.json", {"i": 0})["i"]
            dica = ("Si encaja, menciona el SOBRE NEGRO del archivo ciento ochenta, cerrado con cadena y candado, que Julián encontró y todavía "
                    "no se atreve a abrir (sin revelar su contenido)." if tipo == "casa" and 7 <= n_casos <= 9 else "")
            s = CASO.short_unico(tipo, ctx, ja_saiu, sh_est.get("historico", [])[-8:], extra=dica)
        s["planos"] = CASO.storyboard({**d, "personajes": d["personajes"] + lore.FIXOS,
                                       "guia_visual": "El tío Elías está muerto: aparece SOLO en fotografías antiguas. Julián nunca muestra el rostro."},
                                      s["texto"], "historia" if tipo.startswith("resumo") or tipo == "capitulo" else "conversa_short", alvo=14, vertical=True,
                                      prop="unos siete de cada diez")
        s["tipo"] = tipo; salvar(arq, s)
        sh_est.setdefault("pendentes", {})[iso(alvo)] = {"tipo": tipo, "caso": c["id"], "arq": str(arq.relative_to(RAIZ))}
        salvar(EST / "shorts_estado.json", sh_est)
    s.setdefault("epoca", d.get("epoca") if tipo.startswith("resumo") or tipo == "capitulo" else "hoy, dentro de una casona colonial antigua de 1631")
    confirmar_videos(s["planos"], {"epoca": s.get("epoca", "")}, 1); salvar(arq, s)
    pers, rts = retratos_todos(c)
    novas = orcamento(s["planos"], LIMITE_IMG_SHORT, lambda pl: bool(pl.get("_arquivo")) and not pl.get("_reuso"), primeiro_novo=True)
    print(f"Short: {novas} imagens novas; o resto reaproveita o acervo")
    try:
        _so_novas = [pl if not pl.get("_reuso") else {**pl, "tipo": "_pula"} for pl in s["planos"]]
        gerar_imagens(_so_novas, pers, rts, d, pc, f"sh/{arq.stem}_", 720, 1280)
        for pl, x in zip(s["planos"], _so_novas):
            if x.get("_arquivo"):
                pl["_arquivo"] = x["_arquivo"]
            if x.get("tipo") == "vid":
                pl["tipo"] = "vid"; pl.setdefault("busca_en", x.get("busca_en"))
    except IMG.CotaEsgotada:   # cota acabou: em vez de atrasar o Short, completa com o acervo
        print("cota de imagens acabou: completo o Short com imagens do acervo")
        for pl in s["planos"]:
            if pl.get("tipo") == "img" and not pl.get("_arquivo"):
                pl["_reuso"] = True
    primeira = next((pl for pl in s["planos"] if pl.get("tipo") == "img"), None)
    if primeira is not None and not primeira.get("_arquivo"):   # sem cota para a capa: abre com vídeo de banco (nunca capa repetida)
        primeira["tipo"] = "vid"; primeira.setdefault("busca_en", ATMOSFERA[0])
    reaproveitar(s["planos"], acervo_shorts(pc, c["id"]), unico=True)
    for pl in s["planos"]:   # sem nenhuma imagem possível: vira vídeo de banco
        if pl.get("tipo") == "img" and not pl.get("_arquivo"):
            pl["tipo"] = "vid"; pl.setdefault("busca_en", "candle dark room")
    salvar(arq, s); git_salvar("valcarcel: imagens do Short")
    import shorts
    pasta = RAIZ / "saida" / f"short_{alvo.strftime('%Y%m%d%H')}"; pasta.mkdir(parents=True, exist_ok=True)
    parte = {"resumo1": 1, "resumo2": 2}.get(tipo, 0)
    try:   # capa do Short (27/12/2026): quadro desenhado no primeiro instante, no estilo das capas novas
        import capas
        gancho = re.sub(r"#\w+", "", (s.get("titulo") or "")).split("|")[0].strip()
        img1 = next((pc / pl["_arquivo"] for pl in s["planos"] if pl.get("tipo") == "img" and pl.get("_arquivo") and (pc / pl["_arquivo"]).exists()), None)
        rt = capas.retrato_de(pc, None, int(alvo.strftime("%d%H"))) if tipo == "capitulo" else (LORE_RT / "elias.jpg")
        fundo = capas.fundo_de(pc, int(alvo.strftime("%d%H")), img1)
        if gancho and fundo:
            s["capa_png"] = str(capas.short(fundo, rt, capas.linhas_de(gancho), f"CAP. {s['capitulo']}" if s.get("capitulo") else "ARCHIVO",
                                            pasta / "capa_short.jpg"))
    except Exception as e:
        print("AVISO capa do Short falhou:", e)
    video, motor = shorts.render(s, s["planos"], pc, pasta / "short.mp4", pasta / "tmp", parte, semente=int(alvo.strftime("%d%m")))
    print(f"Short pronto ({tipo}): {s.get('titulo')} ({dur(video):.0f}s, voz {motor})")
    if teste:
        return
    tit = (s.get("titulo") or "Los Archivos Valcárcel")[:85]
    if parte:   # resumo do caso: mesmo padrão do episódio
        tit = f"Archivo Nº {int(d.get('numero') or 0):03d} · {d.get('titulo', '').split(':')[0]} · Parte {parte}"
    tit = f"{tit} #shorts"[:100]
    if tipo == "capitulo":
        pl_p = s.get("parte_longo", 1); vid_l = (c.get("status", {}).get(str(pl_p)) or {}).get("video_id")
        desc_topo = (f"Archivo Nº {int(d.get('numero') or 0):03d} · {d.get('titulo', '')} — Capítulo {s.get('capitulo')} de {CASO.N_CAPITULOS}\n"
                     f"▶️ El caso completo: Parte {pl_p} en el canal" + (f" (youtu.be/{vid_l})" if vid_l else "") + "\n")
    else:
        desc_topo = ""
    desc = desc_topo + (f"{d.get('titulo', '') if parte else 'Los Archivos Valcárcel'}\n🗝️ Mi tío Elías dejó cientos de cajas llenas de archivos en el ático. Cada semana abro nuevos archivos.\n"
            f"🔔 Suscríbete a {lore.ARROBA} para no perderte ningún archivo.{playlists_links()}\n\n{AVISO}\n\n#terror #misterio #historiasdeterror #shorts")
    aprovar(video, True, tit, False, 15, 185)
    from youtube import enviar
    vid = enviar(video, tit, desc, ["historias de terror", "terror", "misterio", "relatos de terror", "casos sin resolver", "shorts"], iso(alvo))
    p1 = (c.get("status") or {}).get("1")
    # no Facebook o caso só entra se a Parte 1 também estiver lá (ou ainda for sair): nada de capítulos de um caso sem a Parte 1 na página
    redes_ids = redes_short(video, tit, alvo) if (not p1 or (p1.get("redes") or {}).get("facebook")) else {}
    pub.append({"tipo": "short", "subtipo": tipo, "caso": c["id"], "video_id": vid, "publica": iso(alvo), "titulo": tit, "redes": redes_ids})
    salvar(EST / "publicados.json", pub)
    if tipo == "julian":
        sh_est["julian"] = True
    elif tipo.startswith("resumo"):
        sh_est[f"{c['id']}:{tipo}"] = True
    else:
        sh_est["rodizio"] = sh_est.get("rodizio", 0) + 1
    sh_est["historico"] = sh_est.get("historico", []) + [s.get("titulo", "")]
    (sh_est.get("pendentes") or {}).pop(iso(alvo), None); salvar(EST / "shorts_estado.json", sh_est)
    for f in (pc / "sh").glob(f"{arq.stem}_*.jpg"):
        f.unlink(missing_ok=True)
    git_salvar("valcarcel: Short agendado"); print("Short agendado:", tit, alvo)


# ---------------------------------------------------------------- EPISÓDIO PILOTO
def fazer_piloto(c1):
    import piloto
    p = ler(PILOTO / "caso.json", None)
    if p and p.get("status", {}).get("1"):
        return True
    if not p:
        p = piloto.criar(c1); salvar(PILOTO / "caso.json", p); git_salvar("valcarcel: roteiro do piloto")
    d = p["dossie"]
    pers = {x["id"]: x for x in lore.FIXOS}
    rts = retratos(lore.FIXOS, "1612 to today", "Real de Ánimas, Mexico", LORE_RT)
    if not all(s.get("planos") for s in p["partes"]["1"]["secoes"]):
        CASO.planejar_visual(p, 1); salvar(PILOTO / "caso.json", p)
    for k, s_ in enumerate(p["partes"]["1"]["secoes"]):
        confirmar_videos(s_["planos"], d, k)
    salvar(PILOTO / "caso.json", p)
    try:
        for i, s in enumerate(p["partes"]["1"]["secoes"]):
            gerar_imagens(s["planos"], pers, rts, d, PILOTO, f"img/{i}_", 1280, 720)
    except IMG.CotaEsgotada:
        salvar(PILOTO / "caso.json", p); git_salvar("valcarcel: imagens do piloto (parcial)")
        print("cota de imagens acabou; o piloto continua na próxima rodada"); return False
    salvar(PILOTO / "caso.json", p); git_salvar("valcarcel: imagens do piloto")
    p["partes"]["1"]["proximo"] = f"Archivo Nº {int(c1['dossie'].get('numero') or 0):03d} · {c1['dossie'].get('titulo', '').split(':')[0]}"
    import longa
    video, cp, capitulos, motores = longa.render(p, 1, PILOTO, RAIZ / "saida" / "piloto" / "tmp")
    m = p["partes"]["1"]["meta"]; slot = PILOTO_SLOT
    if slot < agora() + timedelta(hours=2):
        slot = agora() + timedelta(hours=2)
    pl = ler(EST / "playlists.json", {})
    if not pl.get("todos"):
        try:
            from youtube import playlist
            pl["todos"] = playlist("Los Archivos Valcárcel · Todos los archivos, en orden",
                                   "Empieza por el episodio piloto y sigue caso por caso. Historias de FICCIÓN.")
            salvar(EST / "playlists.json", pl)
        except Exception as e:
            print("AVISO playlist:", str(e)[:150])
    link_pl = f"\n\n📂 Todos los archivos, en orden: https://www.youtube.com/playlist?list={pl['todos']}" if pl.get("todos") else ""
    desc = (m["descricao"] + link_pl + f"\n\n💬 ¿Qué crees que guardaba mi familia en ese ático?\n🔔 Suscríbete a {lore.ARROBA}: cada semana abro un archivo.\n\n"
            + "\n".join(capitulos) + f"\n\n{AVISO}\n\n#historiasdeterror #misterio #terror")
    aprovar(video, False, m["titulo"][:100], False, 360, 3600)
    from youtube import enviar, capa as enviar_capa
    vid = enviar(video, m["titulo"][:100], desc, m["tags"], iso(slot))
    redes_longo(video, m["titulo"][:100], m.get("descricao", ""), slot)
    subir_legenda(vid, p["partes"]["1"].get("_legendas"))
    if cp:
        try:
            enviar_capa(vid, cp)
        except Exception as e:
            print("AVISO capa (precisa do canal verificado):", e)
    p.setdefault("status", {})["1"] = {"video_id": vid, "publica": iso(slot), "titulo": m["titulo"]}
    salvar(PILOTO / "caso.json", p)
    colocar_em_playlists(vid)
    pub = ler(EST / "publicados.json", []); pub.append({"tipo": "piloto", **p["status"]["1"]}); salvar(EST / "publicados.json", pub)
    shutil.rmtree(PILOTO / "img", ignore_errors=True)
    git_salvar("valcarcel: piloto agendado"); print("PILOTO agendado para", slot, f"({dur(video) / 60:.1f} min, voz {', '.join(motores)})")
    return False   # a próxima rodada segue com o caso


# ---------------------------------------------------------------- CASO LONGO
# O ARQUIVO 180 (combinado com Felipe em 09/12/2026): envelope PRETO, fechado com corrente e cadeado, sem solução, o mais aterrorizante.
# Chega aos poucos, ligado à história: no 7º caso Julián encontra o envelope; no 8º a chave antiga (pista do tio) entra no cadeado;
# no 9º ele lê a nota do tio no livro de registro; no 10º abre.
SERIE_180 = {
    7: {"fim_p2": ("Antes de despedirse, Julián cuenta en voz baja que, al guardar los sobres de esta caja, encontró uno distinto al fondo: un "
                   "sobre NEGRO, sin lacre, cerrado con una cadena fina y un candado pequeño, con el número ciento ochenta escrito a mano. "
                   "No tiene la llave. Dice que no sabe si quiere encontrarla.")},
    8: {"fim_p2": ("Antes de despedirse, Julián cuenta que se acordó del sobre negro del archivo ciento ochenta y probó en el candado la llave "
                   "antigua que encontró (la de la pista de este video). Entró. Giró a medias. Y la sacó sin abrir. Todavía no.")},
    9: {"inicio_p1": ("Al abrir el libro de registro del tío para buscar este archivo, Julián ve, junto al número ciento ochenta, una nota a lápiz "
                      "con la letra temblorosa de Elías: 'No abrir. Nunca supe quién fue. Y no terminó.' Lo comenta con inquietud, sin explicar."),
        "fim_p2": "Antes de despedirse, Julián anuncia que el próximo archivo será el ciento ochenta, el sobre negro. Que ya no puede seguir evitándolo."},
}


def caso_atual():
    """O caso que está no ar agora (o primeiro da fila cuja Parte 2 ainda não foi ao ar); se não houver, cria um novo."""
    fila = ler(EST / "fila_casos.json", None)
    if fila is None:   # migração: o caso que já existia vira o primeiro da fila
        at = ler(EST / "atual.json", {}); fila = [at["caso"]] if at.get("caso") else []; salvar(EST / "fila_casos.json", fila)
    agora_utc = datetime.now(timezone.utc)
    for c in casos_fila():
        p2 = _pub(c, "2")
        if not p2 or p2 > agora_utc:
            return c
    return novo_caso()


def guia_serie(k):
    """Instruções da Bíblia Mestra para o k-ésimo caso: só a peça e os limites daquele momento (nunca a bíblia inteira)."""
    import biblia
    try:
        b = biblia.ler()
    except Exception as e:
        print("AVISO bíblia:", e); return "", False, {}
    if not b:
        return "", False, {}
    t, pos = biblia.temporada_de(k)
    base = "LÍMITES DE REVELACIÓN DE LA SERIE:\n" + b["reglas"] + "\n"
    info = {"temporada": t, "posicion": pos}
    if t == 1:
        if k == 10:
            return base + "ESTE CASO ES EL ARCHIVO 180 Y DEBE SEGUIR EXACTAMENTE ESTE ARGUMENTO (sin resolución):\n" + b["caso180"], False, info
        return "", False, info
    if t > 10:
        return base + "Fase posterior al Archivo 180 (se detalla más adelante). Caso independiente.", False, info
    T = b["temporadas"][str(t)]; info["cor"] = T["cor"]
    if pos < 10:
        plano = biblia.ler("plano_temporadas") or {}
        if str(t) not in plano:
            m = CASO._json(
                f"Temporada {t} de la serie (sobre {T['cor']}). Misterio de la temporada: {T['misterio']}\nVerdad (SECRETA, se revela solo en el "
                f"caso 10): {T['verdad']}\n\nCrea 9 PIEZAS, una para cada caso 1 a 9 de la temporada (casos independientes de épocas y lugares "
                "distintos). Cada pieza es un detalle pequeño, concreto y ambiguo (objeto, nombre, fecha, frase, símbolo) que el público atento "
                "conecta con el misterio, pero que SOLA no explica nada ni revela la verdad. Que vayan acercándose a la verdad poco a poco. "
                'Responde SOLO JSON: {"piezas": ["...", "..."]}', max_tokens=2500)
            plano[str(t)] = (m.get("piezas") or [])[:9]; biblia.salvar(plano, "plano_temporadas")
        pz = (plano[str(t)] + [""] * 9)[pos - 1]
        return (base + f"Este caso pertenece a la TEMPORADA {t} (sobre {T['cor']}). Es un caso completo e independiente, pero incluye de forma "
                f"natural esta PIEZA del misterio de la temporada, sin explicarla ni resaltarla demasiado: {pz}\nMisterio que el público va "
                f"armando (NO lo resuelvas aquí): {T['misterio']}"), False, info
    extra = ""
    if t == 10:
        extra = ("\nESTE ES EL GRAN FINAL DE LA SERIE: revela TODA la verdad del Archivo 180, con todas las piezas encajando:\n" + b["verdad180"]
                 + "\nY abre el misterio mayor:\n" + b["mayor"])
    return (base + f"FINAL DE LA TEMPORADA {t}: este archivo viene en un SOBRE {T['cor']}, cerrado con cadena y candado como el 180. Debe RESOLVER "
            f"el misterio de la temporada ({T['misterio']}) con esta verdad: {T['verdad']}\nY entrega esta pieza del Archivo 180, sin explicar el "
            f"resto: {T['pieza180']}{extra}"), True, info


def novo_caso():
    usados = ler(EST / "nomes_usados.json", [])
    idx = ler(EST / "pista.json", {"i": 0})["i"]
    rnd = random.Random(agora().strftime("%Y%m%d%H%M"))
    k = idx + 1   # este será o k-ésimo caso do canal
    num = ler(EST / "numero.json", {"n": 31})["n"] + rnd.randint(3, 17)   # número do arquivo (o ático tem centenas)
    if k < 10:
        num = min(num, 172)   # o 180 é reservado
    serie, especial = SERIE_180.get(k, {}), (k == 10)
    if especial:
        num = 180
    salvar(EST / "numero.json", {"n": num})
    cx = ler(EST / "caixa.json", {"caja": 0, "sobres": 0, "usados": 0})   # cada caixa tem vários envelopes (um caso cada)
    if cx["usados"] >= cx["sobres"]:
        cx = {"caja": (cx["caja"] + rnd.randint(2, 9)) if cx["caja"] else 7, "sobres": rnd.randint(3, 7), "usados": 0}
    cx["usados"] += 1; salvar(EST / "caixa.json", cx)
    fichas = ler(EST / "arquivo_casos.json", [])
    lig = None
    if len(fichas) >= 4 and rnd.random() < 0.35 and not (fichas[-1].get("ligado")):   # do 5º caso em diante, ~1 em 3 se liga a um anterior
        lig = rnd.choice(fichas[:-1] if len(fichas) > 1 else fichas)
    gs, perm, info = guia_serie(k)
    try:   # apelidos reservados para a série (só o robô sabe quais são)
        import biblia as _b
        if not especial:
            usados = usados + [n for n in (_b.ler() or {}).get("reservados", []) if n not in usados]
    except Exception:
        pass
    fichas = []
    if not especial:   # munição do investigador (o Arquivo 180 segue só a Bíblia)
        try:
            import municao
            municao.construir()   # completa o banco se faltar ficha
            fichas = municao.sortear(rnd)
            print("munição sorteada:", [f["texto"][:60] for f in fichas])
        except Exception as e:
            print("munição indisponível, sigo sem:", str(e)[:100])
    c = CASO.criar(rnd, usados, lore.PISTAS[idx % len(lore.PISTAS)], numero=num, caixa=cx, ligacao=None if (especial or gs) else lig,
                   fichas=fichas,
                   serie=serie, especial180=especial, guia_serie=gs, permitir_lore=perm)
    c["k"], c["temporada"] = k, info.get("temporada", 1)
    import unicodedata
    ap = unicodedata.normalize("NFKD", c["dossie"].get("apellido_caso") or "caso").encode("ascii", "ignore").decode().lower()
    cid = agora().strftime("%Y%m%d") + "-" + ("".join(ch for ch in ap if ch.isalnum())[:20] or "caso")
    c["id"] = cid
    (CASOS / cid).mkdir(parents=True, exist_ok=True); salvar(CASOS / cid / "caso.json", c)
    salvar(EST / "nomes_usados.json", usados + [p["nombre"] for p in c["dossie"].get("personajes", [])])
    salvar(EST / "pista.json", {"i": idx + 1}); salvar(EST / "atual.json", {"caso": cid})
    salvar(EST / "fila_casos.json", ler(EST / "fila_casos.json", []) + [cid])
    git_salvar(f"valcarcel: novo caso {cid}")
    return c


def teorias(vid):
    """Comentários da Parte 1 (para a Parte 2 comentar as teorias do público)."""
    import urllib.request
    from youtube import token
    try:
        H = {"Authorization": "Bearer " + token()}
        u = f"https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&videoId={vid}&maxResults=40&order=relevance&textFormat=plainText"
        it = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60)).get("items", [])
        return [(i["snippet"]["topLevelComment"]["snippet"]["authorDisplayName"].lstrip("@"),
                 i["snippet"]["topLevelComment"]["snippet"]["textDisplay"][:300]) for i in it]
    except Exception as e:
        print("AVISO comentários:", e); return []


def ultimo_longo():
    ts = [datetime.fromisoformat(p["publica"].replace("Z", "+00:00")).astimezone(BRT)
          for p in ler(EST / "publicados.json", []) if p.get("tipo") in ("longo", "piloto")]
    return max(ts) if ts else None


def proxima_tarefa():
    """Próxima parte a produzir, em ordem: casos da fila (Parte 1 e depois 2); se todos prontos, cria um caso novo."""
    for c in casos_fila():
        st = c.get("status", {})
        for parte in (1, 2):
            if not st.get(str(parte)):
                return c, parte
    return novo_caso(), 1


def fazer_longo(max_partes=2):
    c0 = caso_atual()
    if not fazer_piloto(c0):
        return
    for _ in range(max_partes):
        ult = ultimo_longo()
        if ult and ult > agora() + HORIZONTE:
            return print("a próxima semana já está pronta e agendada até", ult.strftime("%d/%m %H:%M"))
        c, parte = proxima_tarefa()
        if not produzir_parte(c, parte):
            return


def slot_para(c, parte):
    """Horário da parte: 1ª semana fixa (Arquivo 38: sexta 11 e domingo 13); depois seg/qua/sex/dom às 21h, sempre após o último agendado."""
    st = c.get("status", {})
    publicados = [p for p in ler(EST / "publicados.json", []) if p.get("tipo") == "longo"]
    if not publicados and parte == 1:
        return max(PRIMEIRO_P1, proximo_slot(agora() + timedelta(hours=2, minutes=30)))
    if len(publicados) == 1 and parte == 2 and st.get("1"):
        return max(PRIMEIRO_P2, proximo_slot(agora() + timedelta(hours=2, minutes=30)))
    base = max(ultimo_longo() or agora(), agora() + timedelta(hours=2, minutes=30), INICIO_RITMO - timedelta(minutes=1))
    return proximo_slot(base + timedelta(minutes=1))


def produzir_parte(c, parte):
    cid = c["id"]; pasta = CASOS / cid; d = c["dossie"]
    st = c.setdefault("status", {})
    pers, rts = retratos_todos(c)
    if not all(s.get("planos") for s in c["partes"][str(parte)]["secoes"]):
        CASO.planejar_visual(c, parte); salvar(pasta / "caso.json", c)
    for k, s_ in enumerate(c["partes"][str(parte)]["secoes"]):
        confirmar_videos(s_["planos"], d, k)
    salvar(pasta / "caso.json", c)
    todos = []
    for i, s in enumerate(c["partes"][str(parte)]["secoes"]):
        for j, pl in enumerate(s["planos"]):
            pl["_alvo"] = f"img/p{parte}_{i}_{j}.jpg"; pl["_modo"] = s.get("modo"); todos.append(pl)
    novas = orcamento(todos, LIMITE_IMG_PARTE, lambda pl: (pasta / pl["_alvo"]).exists())
    print(f"Parte {parte}: faltam {novas} imagens novas (máximo {LIMITE_IMG_PARTE} por parte); o resto reaproveita as mais parecidas")
    falta = 0
    try:
        for pl in todos:
            if pl.get("tipo") != "img" or pl.get("_reuso"):
                continue
            rel = pl["_alvo"]
            if not (pasta / rel).exists():
                (pasta / "img").mkdir(exist_ok=True)
                try:
                    IMG.cena(pl, pers, rts, d.get("epoca"), d.get("lugar"), pasta / rel, d=d, cenarios=d.get("_cenarios"))
                except IMG.CotaEsgotada:
                    raise
                except Exception as e:
                    print("cena falhou, reaproveito outra imagem:", e); pl["_reuso"] = True; continue
            pl["_arquivo"] = rel
    except IMG.CotaEsgotada:
        falta = sum(1 for pl in todos if pl.get("tipo") == "img" and not pl.get("_reuso") and not pl.get("_arquivo"))
        try:
            perto = slot_para(c, parte) - agora() < timedelta(hours=36)
        except Exception:
            perto = False
        if perto:   # o vídeo vai ao ar logo: não atrasa, completa com as imagens já feitas
            print(f"cota acabou e o vídeo vai ao ar em menos de 36 h: completo {falta} cenas reaproveitando imagens"); falta = 0
            for pl in todos:
                if pl.get("tipo") == "img" and not pl.get("_arquivo"):
                    pl["_reuso"] = True
    if not falta:
        acervo = acervo_de(todos, pasta, pasta) + acervo_cenarios(d, pasta)
        if parte == 2:
            acervo += acervo_de([x for s_ in c["partes"]["1"]["secoes"] for x in s_.get("planos", [])], pasta, pasta)
        reaproveitar(todos, acervo, max_reuso=2)   # cada imagem no máximo 3 vezes por parte (20/12/2026); o resto vira vídeo de banco
        for pl in todos:
            if pl.get("tipo") == "img" and not pl.get("_arquivo"):
                pl["tipo"] = "vid"; pl.setdefault("busca_en", "candle dark room")
    salvar(pasta / "caso.json", c); git_salvar(f"valcarcel: imagens {cid} parte {parte}")
    if falta:
        print(f"cota de imagens do dia acabou; faltam {falta} cenas da Parte {parte} (continua na próxima rodada)"); return False
    slot = slot_para(c, parte)
    if parte == 2 and _pub(c, "1") and _pub(c, "1") <= datetime.now(timezone.utc):   # Parte 1 já no ar: comenta as teorias, se houver
        tt = teorias(st["1"]["video_id"])
        if len(tt) >= 2 and not st.get("2_teorias"):
            from ia import gerar
            s0 = c["partes"]["2"]["secoes"][0]
            s0["texto"] = gerar(
                f"Reescribe este inicio de video de Julián Valcárcel (Parte 2 del caso '{d.get('titulo')}') para que, después de saludar y resumir, "
                f"comente con cariño y humor dos o tres teorías del público, diciendo el nombre de quien la escribió (sin revelar si acertaron). "
                f"Comentarios:\n" + "\n".join(f"- {a}: {t}" for a, t in tt[:12]) + f"\n\nTexto original:\n{s0['texto']}\n\n"
                "Mantén la longitud (unas 280 palabras), sin emojis, solo el texto hablado.", sistema=CASO.REGRAS, max_tokens=2500)
            s0["texto"] = CASO.limpar_texto(s0["texto"])
            st["2_teorias"] = True; salvar(pasta / "caso.json", c)
    nome = d.get("titulo", "").split(":")[0].strip(); sub = d.get("titulo", "").split(":", 1)[1].strip() if ":" in d.get("titulo", "") else ""
    m0 = c["partes"][str(parte)]["meta"]
    m0["titulo"] = titulo_longo(c, parte)
    c["partes"][str(parte)]["proximo"] = (f"Parte 2 · {nome}" if parte == 1 else "Una nueva caja acaba de llegar")
    import longa
    tmp = RAIZ / "saida" / cid / f"tmp{parte}"
    video, cp, capitulos, motores = longa.render(c, parte, pasta, tmp)
    m = c["partes"][str(parte)]["meta"]
    print(f"Parte {parte} pronta: {m['titulo']} ({dur(video) / 60:.1f} min, voz {', '.join(motores)})")
    from youtube import enviar, capa as enviar_capa, ja_agendado
    try:
        if ja_agendado(iso(slot)):
            print("já existe vídeo nesse horário; uso o próximo"); slot = proximo_slot(slot + timedelta(hours=1))
    except Exception as e:
        print("AVISO conferência:", e)
    link1 = f"\n▶️ Parte 1: https://youtu.be/{st['1']['video_id']}" if parte == 2 else ""
    if d.get("ligacao") and d["ligacao"].get("videos"):
        link1 += f"\n🔗 Relacionado: Archivo Nº {int(d['ligacao']['numero']):03d} · {d['ligacao']['titulo'].split(':')[0]}: https://youtu.be/{d['ligacao']['videos'][0]}"
    desc = (f"{m.get('descricao', '')}{link1}{playlists_links()}\n\n🗝️ Mi tío Elías Valcárcel guardó cientos de cajas en su ático. Alguien se las mandó durante décadas. "
            f"Ahora siguen llegando... a mi nombre.\n💬 Deja tu teoría en los comentarios.\n🔔 Suscríbete a {lore.ARROBA}\n\n"
            + "\n".join(capitulos) + f"\n\n{AVISO}\n\n#historiasdeterror #misterio #terror")
    if "kokoro" in motores and slot - agora() > timedelta(hours=30):
        raise RuntimeError("REVISOR: a voz reserva entrou numa seção (narrador mudaria de voz); refaço na próxima rodada")
    aprovar(video, False, m["titulo"][:100], True, 480, 3600)
    vid = enviar(video, m["titulo"][:100], desc, (m.get("tags") or [])[:12] + ["los archivos valcárcel"], iso(slot))
    fb_ids = redes_longo(video, m["titulo"][:100], m.get("descricao", ""), slot)
    subir_legenda(vid, c["partes"][str(parte)].get("_legendas"))
    if cp:
        try:
            enviar_capa(vid, cp)
        except Exception as e:
            print("AVISO capa (precisa do canal verificado):", e)
    st[str(parte)] = {"video_id": vid, "publica": iso(slot), "titulo": m["titulo"], "redes": fb_ids or {}}
    colocar_em_playlists(vid, cid, f"Archivo Nº {int(d.get('numero') or 0):03d} · {d.get('titulo', '')}", c.get("temporada", 1))
    pub = ler(EST / "publicados.json", []); pub.append({"tipo": "longo", "caso": cid, "parte": parte, **st[str(parte)]})
    salvar(EST / "publicados.json", pub)
    if parte == 2:
        c["finalizado"] = True
        fichas = ler(EST / "arquivo_casos.json", [])   # ficha do caso para futuras ligações entre arquivos
        fichas.append({"numero": d.get("numero"), "titulo": d.get("titulo"), "epoca": d.get("epoca"), "lugar": d.get("lugar"),
                       "personajes": [{"nombre": p["nombre"], "rol": p.get("rol"), "destino": p.get("destino")} for p in d["personajes"]],
                       "pruebas": d.get("caja"), "final": d.get("final"), "imagen_final": d.get("imagen_final"),
                       "videos": [st["1"]["video_id"], vid], "ligado": bool(d.get("ligacao"))})
        salvar(EST / "arquivo_casos.json", fichas)
        shutil.rmtree(pasta / "img", ignore_errors=True)   # as cenas do longo já foram usadas; ficam retratos e cenas dos Shorts
    salvar(pasta / "caso.json", c)
    git_salvar(f"valcarcel: {cid} parte {parte} agendada"); print("agendado para", slot)
    return True


def autoteste():
    """Testa o revisor com as chaves de verdade: texto com erros de propósito, voz e conferência da voz. Não publica nada."""
    import qa, voz
    ruim = ("Narrador: La campana sonó a medianoche. (pausa) [SFX:campana] Nadie en el pueblo se atrevió a subir al campanario. "
            "Say this in a calm voice. La puerta de la torre estaba abierta [música tensa] y en el suelo había una vela todavía encendida.")
    t = qa.texto(ruim, "historia"); print("TEXTO REVISADO:", t)
    out = RAIZ / "saida" / "autoteste"; out.mkdir(parents=True, exist_ok=True)
    a, motor = voz.falar(t, "historia", out / "voz.wav"); print("VOZ:", motor, f"{dur(a):.1f}s")
    print("CONFERÊNCIA DA VOZ:", qa.fala(a, t, voz.VAZOU))
    errado = "El tren llegó a la estación de Guanajuato con tres horas de retraso y ningún pasajero bajó."
    print("CONFERÊNCIA COM TEXTO ERRADO (tem que reprovar):", qa.fala(a, errado, voz.VAZOU))


def conferir_shorts():
    """Baixa os vídeos de Shorts já feitos (artefatos do GitHub) e confere se a voz bate com o roteiro. Não publica nada."""
    import io, zipfile, urllib.request, qa, voz
    repo, tk = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GH_TOKEN")
    h = {"Authorization": f"Bearer {tk}", "Accept": "application/vnd.github+json"}
    arts = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{repo}/actions/artifacts?per_page=10", headers=h)))
    vistos = set()
    for a in arts["artifacts"]:
        if a["expired"] or a["name"] != "videos":
            continue
        import subprocess
        zb = subprocess.run(["curl", "-sSL", "-H", f"Authorization: Bearer {tk}", a["archive_download_url"]], capture_output=True).stdout
        z = zipfile.ZipFile(io.BytesIO(zb))
        for nome in z.namelist():
            m = re.search(r"short_(\d{10})/short\.mp4$", nome)
            if not m or m.group(1) in vistos:
                continue
            vistos.add(m.group(1))
            js = list(CASOS.glob(f"*/short_*_{m.group(1)}.json"))
            if not js:
                continue
            sj = json.loads(js[0].read_text())
            out = RAIZ / "saida" / "conferir"; out.mkdir(parents=True, exist_ok=True)
            mp4 = out / f"{m.group(1)}.mp4"; mp4.write_bytes(z.read(nome))
            wav = out / f"{m.group(1)}.wav"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-ac", "1", "-ar", "16000", str(wav)], check=True)
            ok, motivo = qa.fala(wav, sj["texto"], voz.VAZOU)
            ouvido = qa.transcrever(wav) or ""
            print(f"SHORT {m.group(1)} | {sj.get('titulo')}\n  RESULTADO: {'OK' if ok else 'PROBLEMA'} — {motivo}\n  OUVIDO: {ouvido[:1500]}\n")


def reparar():
    """Grava no estado as partes que o YouTube já tem agendadas mas o registro se perdeu (falha ao salvar)."""
    import urllib.request
    from youtube import token
    h = {"Authorization": "Bearer " + token()}
    g = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=60))
    up = g("https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = ",".join(i["contentDetails"]["videoId"] for i in g(
        f"https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=25&playlistId={up}")["items"])
    vids = g(f"https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id={ids}")["items"]
    pub = ler(EST / "publicados.json", []); conhecidos = {x.get("video_id") for x in pub}
    for c in casos_fila():
        st = c.setdefault("status", {})
        for parte in ("1", "2"):
            m = c["partes"][parte].get("meta", {})
            for v in vids:
                t_meta = (m.get("titulo") or "").strip()
                if v["id"] in conhecidos or not t_meta or t_meta not in v["snippet"]["title"]:
                    continue
                quando = v["status"].get("publishAt") or v["snippet"]["publishedAt"]
                st[parte] = {"video_id": v["id"], "publica": quando, "titulo": v["snippet"]["title"]}
                pub.append({"tipo": "longo", "caso": c["id"], "parte": int(parte), **st[parte]}); conhecidos.add(v["id"])
                print(f"REPARO: {c['id']} parte {parte} = {v['id']} ({quando})")
        if st.get("1") and st.get("2"):
            c["finalizado"] = True
        salvar(CASOS / c["id"] / "caso.json", c)
    if "refazer2" in sys.argv:   # apaga a Parte 2 agendada para o robô montar de novo (ex.: voz misturada)
        for c in casos_fila():
            st = c.get("status", {})
            if st.get("2") and st["2"]["publica"] > agora().astimezone(timezone.utc).isoformat():
                vid = st["2"]["video_id"]
                req = urllib.request.Request(f"https://www.googleapis.com/youtube/v3/videos?id={vid}", headers=h, method="DELETE")
                urllib.request.urlopen(req, timeout=60)
                print(f"REPARO: Parte 2 {vid} apagada do YouTube para ser refeita")
                st.pop("2"); c["finalizado"] = False
                pub = [x for x in pub if x.get("video_id") != vid]
                salvar(CASOS / c["id"] / "caso.json", c)
        salvar(EST / "publicados.json", pub)
    git_salvar("valcarcel: reparo do registro das partes agendadas")


def tirar_shorts():
    """Tira do agendamento os Shorts listados em estado/tirar_shorts.json (ficam privados, sem data: não saem) e libera o horário
    para o robô fazer Shorts novos. Não apaga nada do canal."""
    import urllib.request
    from youtube import token
    ids = ler(EST / "tirar_shorts.json", [])
    if not ids:
        return print("nenhum Short para tirar")
    h = {"Authorization": "Bearer " + token(), "Content-Type": "application/json"}
    pub = ler(EST / "publicados.json", [])
    for vid in ids:
        corpo = {"id": vid, "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
        req = urllib.request.Request("https://www.googleapis.com/youtube/v3/videos?part=status", json.dumps(corpo).encode(), h, method="PUT")
        r = json.load(urllib.request.urlopen(req, timeout=60))
        print("Short tirado do agendamento:", vid, r.get("status", {}).get("privacyStatus"), r.get("status", {}).get("publishAt"))
        pub = [x for x in pub if x.get("video_id") != vid]
    salvar(EST / "publicados.json", pub); salvar(EST / "tirar_shorts.json", [])
    git_salvar("valcarcel: Shorts antigos tirados do agendamento")


def titulo_longo(c, parte):
    """Título do vídeo longo com o MISTÉRIO primeiro (pedido de Felipe em 18/12/2026):
    'El lente que borra a las personas de las fotos | El Caso Carvajal · Parte 1 · Archivo Nº 047'."""
    d = c["dossie"]; nome = d.get("titulo", "").split(":")[0].strip(); n = int(d.get("numero") or 0)
    gs = c.setdefault("ganchos_titulo", {})
    if not gs.get(str(parte)):
        gs[str(parte)] = CASO.gancho_titulo_longo(d, parte) or (d.get("titulo", "").split(":", 1)[1].strip() if ":" in d.get("titulo", "") else "")
    g = gs[str(parte)]
    for t in (f"{g} | {nome} · Parte {parte} · Archivo Nº {n:03d}", f"{g} | {nome} · Parte {parte}", f"{nome} · Parte {parte} · Archivo Nº {n:03d}"):
        if g and len(t) <= 100 or t.startswith(nome):
            return t[:100]


def titulo_capitulo(nome, parte, num, gancho):
    return f"{gancho.strip().rstrip('.')} | {nome} · Parte {parte} · Cap. {num}"


def renomear_capitulos():
    """Põe o título dos vídeos JÁ AGENDADOS no formato novo, com o mistério primeiro (pedido de Felipe em 18/12/2026)."""
    import urllib.request
    from youtube import token
    h = {"Authorization": "Bearer " + token(), "Content-Type": "application/json"}
    pub = ler(EST / "publicados.json", [])
    for x in pub:
        if x["publica"] <= iso(agora()) or not x.get("caso"):
            continue
        pc = CASOS / x["caso"]; c = ler(pc / "caso.json", None)
        if not c:
            continue
        nome = c["dossie"].get("titulo", "").split(":")[0].strip()
        if x.get("subtipo") == "capitulo":
            m = re.search(r"Cap\. (\d+)", x["titulo"]); caps = ler(pc / "capitulos.json", [])
            if not m or not caps:
                continue
            cap = caps[int(m.group(1)) - 1]
            novo = titulo_capitulo(nome, cap.get("parte", 1), int(m.group(1)), cap.get("gancho", "")) + " #shorts"
        elif x.get("tipo") == "longo":
            novo = titulo_longo(c, x["parte"])
            c["partes"][str(x["parte"])]["meta"]["titulo"] = novo
            c.setdefault("status", {}).setdefault(str(x["parte"]), {})["titulo"] = novo
            salvar(pc / "caso.json", c)
        else:
            continue
        if novo == x["titulo"]:
            continue
        v = json.load(urllib.request.urlopen(urllib.request.Request(
            f"https://www.googleapis.com/youtube/v3/videos?part=snippet&id={x['video_id']}", headers=h), timeout=60))["items"][0]["snippet"]
        corpo = {"id": x["video_id"], "snippet": {"title": novo[:100], "description": v.get("description", ""), "tags": v.get("tags", []),
                                                   "categoryId": v["categoryId"], "defaultLanguage": "es", "defaultAudioLanguage": "es"}}
        urllib.request.urlopen(urllib.request.Request("https://www.googleapis.com/youtube/v3/videos?part=snippet", json.dumps(corpo).encode(),
                                                      h, method="PUT"), timeout=60).read()
        print("título novo:", novo); x["titulo"] = novo
    salvar(EST / "publicados.json", pub)
    git_salvar("valcarcel: títulos com o mistério primeiro")


def redes_short(video, tit, alvo):
    """Mesmo Short no Facebook (Reel) — e no Instagram/TikTok quando conectados — pelo Buffer (24/12/2026). Nunca derruba o YouTube."""
    try:
        import redes
        if not redes.ativo():
            return {}
        t = tit.replace(" #shorts", "")
        texto = (f"{t}\n\n🗝️ Cada semana abro un nuevo archivo de mi familia. Sigue la página para no perderte el siguiente capítulo.\n"
                 f"▶️ El caso completo está en YouTube: {lore.ARROBA}\n\n{AVISO}\n\n#terror #misterio #historiasdeterror")
        return redes.agendar_short(video, t, texto, alvo.astimezone(timezone.utc))
    except Exception as e:
        print("AVISO Buffer (Short):", str(e)[:200]); return {}


def redes_longo(video, titulo, descricao, slot):
    """Parte do caso como vídeo longo na página do Facebook pelo Buffer (24/12/2026). Nunca derruba o YouTube."""
    try:
        import redes
        if not redes.ativo():
            return {}
        texto = f"{titulo}\n\n{descricao}\n\n🔔 Sigue la página: cada semana abro un nuevo archivo.\n\n{AVISO}\n\n#terror #misterio #historiasdeterror"
        return redes.agendar_longo(video, texto, slot.astimezone(timezone.utc))
    except Exception as e:
        print("AVISO Buffer (vídeo longo):", str(e)[:200]); return {}


def recapas():
    """Troca as capas dos vídeos longos ainda agendados pelo estilo novo (27/12/2026)."""
    import capas
    from youtube import capa as enviar_capa
    recentes = []
    for x in ler(EST / "publicados.json", []):
        if x.get("tipo") != "longo" or x["publica"] <= iso(agora()) or not x.get("caso"):
            continue
        pc = CASOS / x["caso"]; c = ler(pc / "caso.json", None)
        if not c:
            continue
        parte = int(x.get("parte") or 1); d = c["dossie"]; m = c["partes"][str(parte)]["meta"]
        frase, pid = capas.frase_longa(d, parte, m.get("titulo", ""), recentes)
        recentes.append(frase)
        fundo = capas.fundo_de(pc, parte)
        if not frase or not fundo:
            print("sem frase ou imagem para", x["titulo"][:50]); continue
        arq = RAIZ / "saida" / f"recapa_{x['video_id']}.jpg"; arq.parent.mkdir(parents=True, exist_ok=True)
        capas.longa(fundo, capas.retrato_de(pc, pid, parte), capas.linhas_de(frase), parte, arq)
        enviar_capa(x["video_id"], arq)
        m["frase_capa"] = frase; salvar(pc / "caso.json", c)
        print("capa nova:", x["titulo"][:60], "→", frase)
    git_salvar("valcarcel: capas novas nos vídeos agendados")


def main():
    if "recapas" in sys.argv:
        return recapas()
    if "testebuffer" in sys.argv:   # só confere a chave e as redes conectadas (não posta nada)
        import redes
        print("chave do Buffer presente:", redes.ativo())
        if redes.ativo():
            print("redes:", sorted(redes.canais()))
            ids = [x["redes"]["facebook"] for x in ler(EST / "publicados.json", []) if isinstance(x, dict) and x.get("redes", {}).get("facebook")]
            redes.conferir(ids)   # 28/12/2026: confere se os posts agendados estão com o vídeo guardado
        return
    if "renomear" in sys.argv:
        return renomear_capitulos()
    if "refazer1" in sys.argv:   # reescreve a Parte 1 do próximo caso que ainda não saiu (ex.: roteiro curto demais) e já produz
        for c in casos_fila():
            if not _pub(c, "1"):
                d = c["dossie"]
                c["partes"]["1"] = CASO.escrever_parte(d, 1, d.get("numero"), d.get("pista_lore", ""), d.get("especial180", False))
                c.get("ganchos_titulo", {}).pop("1", None); c.get("status", {}).pop("1", None)
                salvar(CASOS / c["id"] / "caso.json", c); git_salvar(f"valcarcel: Parte 1 de {c['id']} reescrita")
                print("Parte 1 reescrita:", c["id"], [len(s_["texto"].split()) for s_ in c["partes"]["1"]["secoes"]])
                break
        sys.argv = [sys.argv[0], "longo"]
    if "tirar" in sys.argv:
        tirar_shorts()
        sys.argv = [sys.argv[0], "short"]   # e já faz os Shorts novos nos horários liberados
    if "testeff" in sys.argv:   # monta 1 Short de teste (não publica) mostrando o progresso do ffmpeg
        os.environ["FFDEBUG"] = "1"
        return fazer_short(teste=True)
    if "testemix" in sys.argv:
        import testemix
        return testemix.main()
    if "municao" in sys.argv:   # monta/completa o banco de fichas do investigador e mostra um sorteio de exemplo (sem gastar fichas)
        import municao
        m = municao.construir()
        from collections import Counter
        print("TIPOS:", dict(Counter(f["tipo"] for f in m["fichas"]))); print("REGIÕES:", dict(Counter(f["region"] for f in m["fichas"]).most_common(12)))
        for f in random.sample(m["fichas"], min(12, len(m["fichas"]))):
            print("FICHA:", f["tipo"], "|", f["texto"], "|", f["fuente"])
        return
    if "reparar" in sys.argv:
        return reparar()
    if "novocaso" in sys.argv:   # adianta o próximo caso (só cria o roteiro; não gera imagem nem publica)
        if len(casos_fila()) < 2:
            c = novo_caso(); P = c["partes"]
            print("CASO:", c["id"], "|", c["dossie"].get("titulo"), "|", c["dossie"].get("epoca"), "|", c["dossie"].get("lugar"))
            print("ARTE:", json.dumps(c["dossie"].get("direccion_arte"), ensure_ascii=False))
            for k_, p_ in P.items():
                print(f"PARTE {k_}:", p_.get("meta", {}).get("titulo"), "|", [(s_.get("modo"), len(s_["texto"].split())) for s_ in p_["secoes"]])
            h = next(s_ for s_ in P["1"]["secoes"] if s_.get("modo") == "historia")
            print("AMOSTRA:", h["texto"][:900])
        else:
            print("já há casos suficientes na fila")
        return
    if "conferir" in sys.argv:
        return conferir_shorts()
    if "autoteste" in sys.argv:
        return autoteste()
    teste = "teste" in sys.argv
    if teste:
        return fazer_short(teste=True)
    so = sys.argv[1] if len(sys.argv) > 1 else ""
    import faulthandler, signal, socket, time as _t
    socket.setdefaulttimeout(180)   # nenhuma conexão de internet pode ficar esperando para sempre
    faulthandler.dump_traceback_later(900, repeat=True)   # se travar, mostra no registro onde está parado (a cada 15 min)
    inicio = _t.monotonic()

    class Estourou(Exception):
        pass

    def _alarme(*_):
        raise Estourou()
    signal.signal(signal.SIGALRM, _alarme)
    # cronômetro: um Short não pode passar de 50 min; o vídeo longo usa o tempo que sobrar (a rodada tem 355 min no total)
    for nome, f in (("short", fazer_short), ("short", fazer_short), ("longo", fazer_longo)):
        if so and so != nome:
            continue
        resta = 330 * 60 - (_t.monotonic() - inicio)
        limite = int(min(50 * 60, resta) if nome == "short" else resta)
        if limite < 120:
            print("sem tempo para", nome, "nesta rodada"); continue
        signal.alarm(limite)
        try:
            f()
        except Estourou:
            print(f"AVISO: {nome} passou de {limite // 60} min e foi abandonado para não travar a rodada")
            import qa; qa._log("tempo", f"{nome} passou de {limite // 60} min e foi abandonado (veja estado/travou.txt: onde travou)")
            faulthandler.dump_traceback()
            try:   # guarda na hora onde travou (para o médico e para o diagnóstico)
                with open(EST / "travou.txt", "w") as fh:
                    fh.write(f"{agora().isoformat()} — {nome} passou de {limite // 60} min. Pilha de execução:\n")
                    faulthandler.dump_traceback(file=fh)
                git_salvar(f"valcarcel: {nome} abandonado por tempo (diagnóstico em estado/travou.txt)")
            except Exception as e:
                print("não consegui salvar o diagnóstico:", e)
        except IMG.CotaEsgotada:
            print("cota de imagens do dia acabou (", nome, ")")
        except Exception:
            traceback.print_exc(); print("ERRO em", nome)
        finally:
            signal.alarm(0)


if __name__ == "__main__":
    main()
