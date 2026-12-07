"""Cria um CASO completo de Los Archivos Valcárcel com IA grátis (Groq, reserva Gemini):
1) dossiê (personagens com rosto fixo, linha do tempo, pistas, verdade, reviravolta, tipo de final);
2) revisão de consistência (todo personagem tem função, nada solto);
3) roteiro da Parte 1 e da Parte 2, seção por seção, com marcas de som [SFX:...] e intensidade;
4) plano visual de cada seção (cenas com os personagens certos ou vídeo de banco).
Também cria mini-casos para os Shorts (2 partes de ~1 min)."""
import json, random, re
from ia import gerar
import lore

SFX_LISTA = ["puerta_golpe", "puerta_cruje", "pasos", "cadenas", "cuervo", "lobo", "grito", "grito_lejano", "gruñido", "silla_arrastre",
             "trueno", "golpes_puerta", "susurros", "latido", "campana", "perro_lejos", "vidrio_roto", "reloj", "caballo", "telefono_antiguo",
             "estatica", "respiracion", "risa_nino", "madera_cruje", "agua_gotea", "llave_cerradura", "fosforo", "golpe_seco"]
AMBIENTES = ["lluvia", "viento", "tormenta", "bosque_noche", "fuego", "interior_silencio", "mar", "ciudad_noche", "iglesia", "ninguno"]

REGRAS = f"""{lore.BIBLIA}

REGLAS DE ESCRITURA (obligatorias):
- Español latinoamericano neutro, natural, frases variadas. Números escritos con letras.
- Historias de FICCIÓN con nombres y apellidos FUERTES e inventados (nunca personas reales, nunca crímenes reales).
- Muy perturbador e inquietante (que el público quiera mirar hacia otro lado), pero NUNCA explícito: nada de gore detallado,
  nada sexual, ninguna violencia contra niños mostrada; el horror está en lo que se insinúa, en los detalles y en lo que no se ve.
- Cada personaje tiene una función en la trama. Nada suelto: cada pista sembrada se paga después.
- Los personajes del caso NUNCA se llaman Julián, Elías ni Valcárcel (esos nombres son del narrador y de su tío).
- El CASO es INDEPENDIENTE del misterio del tío: Elías, Julián, el remitente y las cajas NO participan en los hechos del caso,
  no tienen relación con el crimen, y la verdad y el giro NUNCA los mencionan ni revelan nada sobre el remitente.
  El misterio del tío solo aparece en la charla de Julián (inicio y cierre), con la pista indicada, nunca dentro de la historia.
- Julián NO estuvo en el caso: en modo historia narra en TERCERA PERSONA lo que cuenta el expediente (nunca 'yo vi', 'nosotros',
  'mis manos'). Puede intervenir brevemente en primera persona solo como quien lee la caja hoy ('en esta carta, la letra se vuelve temblorosa...').
- El giro debe ser sorprendente PERO lógico: se explica con las pistas sembradas. Prohibido: viajes en el tiempo, bucles temporales,
  'todo era un sueño', clones, versiones futuras de alguien, gemelos secretos sacados de la nada, y explicar el crimen con una
  enfermedad mental (personalidad múltiple, 'estaba loco'): el culpable actúa por un motivo humano comprensible (celos, dinero, miedo, venganza, secreto).
- Prohibido: política, religión ofendida, odio a grupos, marcas reales, instrucciones peligrosas."""


def _json(prompt, max_tokens=6000, sistema=REGRAS):
    for t in range(3):
        txt = gerar(prompt, sistema=sistema, max_tokens=max_tokens, json_saida=True)
        try:
            d = json.loads(txt)
            return d[0] if isinstance(d, list) and d and isinstance(d[0], dict) else d
        except Exception:
            m = re.search(r"\{.*\}", txt, re.S)
            if m:
                try:
                    return json.loads(m.group(0))
                except Exception:
                    pass
    raise RuntimeError("a IA não devolveu JSON válido")


ESQUEMA_DOSSIE = """{
 "titulo": "El Caso <Apellido>: <subtítulo corto e inquietante>",
 "apellido_caso": "...",
 "tipo": "...", "epoca": "año exacto", "lugar": "pueblo o ciudad ficticia + país",
 "premisa": "2 frases",
 "caja": "cómo es la caja y qué objetos trae (cartas, fotos, diario...)",
 "personajes": [ {"id": "p1", "nombre": "Nombre Apellido", "edad": 40, "rol": "víctima/sospechoso/testigo/culpable/...",
                  "funcion_en_trama": "por qué existe", "secreto": "...", "destino": "qué le pasa al final",
                  "aspecto_en": "DESCRIPCIÓN FÍSICA EN INGLÉS para generar su retrato siempre igual: gender, exact age, ethnicity, face shape, eyes, hair style and color, facial hair, marks, build",
                  "ropa_en": "ropa de época en inglés, siempre la misma"} ],
 "linea_tiempo": ["evento 1", "..."],
 "pistas": [ {"pista": "...", "parte": 1, "se_paga_en": "cómo y cuándo se explica"} ],
 "verdad": "qué pasó realmente (completo)",
 "giro": "la revelación final, increíble pero coherente con las pistas (el lector debe pensar: ¡estaba ahí todo el tiempo!)",
 "final": "resuelto" o "abierto",
 "imagen_final": "la última imagen perturbadora que queda en la cabeza",
 "gancho_parte1": "el cliffhanger con que termina la Parte 1"
}"""


PROIBIDOS = re.compile(r"\b(juli[aá]n|el[ií]as|valc[aá]rcel)\b", re.I)
LORE = re.compile(r"\b(el[ií]as|valc[aá]rcel|remitente|sobrino)\b", re.I)


def problemas(d):
    erros = [p.get("nombre") for p in d.get("personajes", []) if PROIBIDOS.search(p.get("nombre", ""))]
    if erros:
        return f"personajes con nombres prohibidos: {erros}"
    for campo in ("verdad", "giro", "linea_tiempo", "pistas", "imagen_final", "gancho_parte1"):
        if LORE.search(json.dumps(d.get(campo, ""), ensure_ascii=False)):
            return f"el campo {campo} mezcla el caso con el tío Elías/Julián/el remitente"
    return None


def dossie(rnd, usados):
    tipo, desc_tipo = rnd.choice(lore.TIPOS_CASO)
    epoca = rnd.choice(lore.EPOCAS); lugar = rnd.choice(lore.LUGARES)
    final = "resuelto con un giro increíble" if rnd.random() < 0.7 else "abierto e inquietante (sin explicación total, pero con todas las pistas pagadas)"
    p = (f"Crea el expediente de un caso NUEVO para el canal.\nTipo: {tipo} — {desc_tipo}.\nÉpoca: {epoca}.\nLugar: {lugar}.\n"
         f"Final: {final}.\nEntre 4 y 7 personajes, todos con función. Ningún nombre ni apellido de esta lista (ya usados): "
         f"{', '.join(usados[-200:]) or 'ninguno'}.\nResponde SOLO en JSON con este formato:\n{ESQUEMA_DOSSIE}")
    for t in range(4):
        d = _json(p)
        erro = problemas(d)
        if not erro:
            break
        print("dossiê rejeitado:", erro); p += f"\nATENCIÓN: el intento anterior fue rechazado ({erro}). Corrígelo."
    d["tipo"] = d.get("tipo") or tipo
    return d


def revisar(d):
    p = ("Eres el editor jefe de una serie de misterio. Revisa este expediente buscando agujeros de trama: personajes sin función, pistas "
         "sin pagar, contradicciones de tiempo, giro que no se sostiene con las pistas, culpable demasiado obvio. CORRIGE todo lo necesario "
         "y devuelve el expediente COMPLETO corregido, mismo formato JSON (mantén los id y el aspecto físico de los personajes).\n\n"
         + json.dumps(d, ensure_ascii=False))
    try:
        n = _json(p, max_tokens=7000)
        if n.get("personajes") and n.get("verdad") and not problemas(n):
            return n
    except Exception as e:
        print("revisão falhou, sigo com o original:", e)
    return d


def estrutura(d, parte):
    """Divide a parte em seções (sem escrever ainda)."""
    if parte == 1:
        guia = ("Parte 1 (unos veintidós minutos): 1) charla inicial de Julián con el público y apertura de la caja (modo conversa); "
                "2 a 7) la historia desde el principio, presentando personajes y sembrando pistas, con tensión creciente (modo historia); "
                "8) clímax de la Parte 1 que termina en el cliffhanger del expediente, y Julián despidiéndose sin decir adiós: invita a la Parte 2 "
                "y a comentar sus teorías (modo cierre).")
    else:
        guia = ("Parte 2 (unos veintidós minutos): 1) Julián vuelve, saluda, resume en pocas frases y comenta teorías del público (modo conversa); "
                "2 a 7) la historia continúa: investigación, nuevas pistas, el miedo aumenta, momento de máximo horror (modo historia); "
                "8) la revelación y el giro, la imagen final, y Julián cerrando con la pista del misterio del tío y la llegada de otra caja (modo cierre).")
    p = (f"Expediente:\n{json.dumps(d, ensure_ascii=False)}\n\n{guia}\nPara cada una de las 8 secciones da: titulo, modo (conversa/historia/cierre), "
         f"intensidad (1 a 5), ambiente (uno de: {', '.join(AMBIENTES)}), y 'que_pasa' (4-6 frases con los hechos concretos, qué personajes "
         'aparecen y qué pistas se muestran). Responde SOLO JSON: {"secciones": [...]}')
    return _json(p)["secciones"][:8]


def limpar_texto(t):
    """Tira restos de instrução que a IA às vezes repete (ex.: '[modo historia]', 'Sin títulos...')."""
    t = re.sub(r"\[(?!SFX:)[^\]]*\]", " ", t.strip().strip('"'))
    linhas = [l for l in t.splitlines() if not re.match(r"\s*(sin t[ií]tulo|modo (historia|conversa|cierre)|secci[oó]n \d|parte \d|escribe|\(|\*\*)", l, re.I)]
    t = "\n".join(linhas)
    t = re.sub(r"\[SFX:([^\]]+)\]", lambda m: f"[SFX:{m.group(1).strip().lower()}]", t)
    return re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", t)).strip()


def escrever_secao(d, parte, sec, i, anterior, extra=""):
    alvo = 250 if sec.get("modo") == "conversa" else (320 if sec.get("modo") == "cierre" else 420)
    p = (f"Expediente del caso:\n{json.dumps(d, ensure_ascii=False)}\n\nEstás escribiendo la PARTE {parte}, sección {i + 1} de 8: "
         f"\"{sec.get('titulo')}\" (modo {sec.get('modo')}, intensidad {sec.get('intensidad')}/5).\nQué pasa: {sec.get('que_pasa')}\n{extra}\n"
         f"Final del texto anterior: \"{anterior[-500:]}\"\n\n"
         "Escribe SOLO el texto que dice Julián en voz alta. En modo conversa habla directo con el público, cercano y con algo de humor. "
         "En modo historia narra como un gran narrador de radio: concreto, sensorial, diálogos cortos de los personajes citados, tensión. "
         f"Inserta efectos de sonido en el punto exacto donde ocurren con la marca [SFX:nombre] (usa solo: {', '.join(SFX_LISTA)}), "
         "entre dos y cinco por sección en modo historia, ninguno o uno en modo conversa. "
         f"ESCRIBE ENTRE {alvo - 30} Y {alvo + 40} PALABRAS. Sin títulos, sin acotaciones, sin emojis.")
    if sec.get("modo") == "historia":
        p += (" En esta sección NO menciones al tío Elías, al remitente, las cajas ni el ático: solo la historia del caso. "
              "NO saludes, NO te presentes, NO digas 'amigos': continúa la narración directamente desde donde terminó el texto anterior.")
    txt = ""
    for t in range(3):
        txt = limpar_texto(gerar(p, sistema=REGRAS, max_tokens=3500))
        if sec.get("modo") == "historia":   # tira saudação que escapou no começo ("¿Qué tal, amigos? Aquí Julián...")
            while re.match(r"\s*[¿¡]?\s*(qu[eé] tal|hola|aqu[ií] (su compa )?juli[aá]n|bienvenid|amigos)", txt, re.I):
                corte = re.search(r"[.!?…]\s", txt)
                if not corte:
                    break
                txt = txt[corte.end():].lstrip()
        if sec.get("modo") == "historia" and re.search(r"\b(el[ií]as|remitente|mi t[ií]o)\b", txt, re.I) and t < 2:
            p += " ATENCIÓN: mencionaste al tío o al remitente dentro de la historia; NO lo hagas."; continue
        if len(re.sub(r"\[[^\]]*\]", "", txt).split()) >= alvo * 0.8:
            break
        p += f" ATENCIÓN: quedó corto; escribe al menos {alvo} palabras."
    return txt


def plano_visual(d, sec, texto, n):
    pers = "; ".join(f"{c['id']} = {c['nombre']}" for c in d.get("personajes", []))
    p = (f"Época y lugar del caso: {d.get('epoca')}, {d.get('lugar')}. Personajes: {pers}.\nTexto narrado de esta parte del video:\n{texto}\n\n"
         f"Planea {n} planos visuales EN ORDEN que acompañan esta narración (uno cada ~18 segundos). Para cada uno: "
         '{"tipo": "img" o "vid", "personajes": ["p1"] (máximo 2, vacío si no aparece nadie), '
         '"prompt_en": "si img: descripción en inglés de la escena fotográfica (lugar, acción, encuadre, luz) sin describir caras", '
         '"busca_en": "si vid: 2-3 palabras en inglés para video de banco atmosférico (ej.: foggy forest night, candle flame dark, rain window)"}. '
         "Usa 'vid' en cerca de un tercio de los planos (paisajes, ambientes, detalles), 'img' para momentos con personajes o lugares concretos. "
         + ("ESTA PARTE ES JULIÁN HOY EN EL ÁTICO: planos del ático (cajas, cartas, fotos viejas, lámpara, sello de cera, sus manos abriendo "
            "la caja, ventana de noche). NUNCA personajes del caso (personajes vacío) y Julián NUNCA muestra el rostro (solo manos o de espaldas, "
            "un hombre de unos treinta y cinco años con suéter oscuro). "
            if sec.get("modo") == "conversa" else
            "Los personajes solo aparecen en escenas de su época; fotos u objetos sin personas llevan personajes vacío. ")
         + "Nada de sangre ni violencia gráfica en las imágenes: muestra la amenaza por sombras, puertas, objetos, expresiones. "
         'Responde SOLO JSON: {"planos": [...]}')
    try:
        pl = _json(p, max_tokens=3000).get("planos", [])
    except Exception as e:
        print("plano visual falhou:", e); pl = []
    while len(pl) < n:
        pl.append({"tipo": "vid", "busca_en": random.choice(["foggy forest night", "candle dark", "old house night", "rain window night", "dark corridor"])})
    return pl[:n]


def meta(d, parte):
    p = (f"Expediente: título '{d.get('titulo')}', premisa: {d.get('premisa')}. Video: PARTE {parte}.\n"
         "Crea para YouTube (español): 'titulo' (máx 90 caracteres, empieza con el título del caso y termina con ' | Parte {parte}'), "
         "'descricao' (3-4 líneas intrigantes sin revelar el final), 'tags' (12 etiquetas), 'texto_capa' (2 a 4 palabras en mayúsculas "
         'para la miniatura, impactantes). Responde SOLO JSON.').replace("{parte}", str(parte))
    try:
        m = _json(p, max_tokens=1500)
    except Exception:
        m = {}
    m.setdefault("titulo", f"{d.get('titulo')} | Parte {parte}")
    if f"Parte {parte}" not in m["titulo"]:
        m["titulo"] = m["titulo"][:80] + f" | Parte {parte}"
    m.setdefault("descricao", d.get("premisa", "")); m.setdefault("tags", ["historias de terror", "misterio", "casos sin resolver"])
    m.setdefault("texto_capa", d.get("apellido_caso", "").upper())
    return m


def criar(rnd, usados, pista):
    d = dossie(rnd, usados); print("dossiê:", d.get("titulo"))
    d = revisar(d); d["pista_lore"] = pista
    caso = {"dossie": d, "partes": {}}
    for parte in (1, 2):
        secs = estrutura(d, parte); anterior = ""
        for i, s in enumerate(secs):
            extra = ""
            if i == 0 and parte == 1:
                extra = "Al abrir la caja, menciona de pasada este detalle del misterio del tío: " + pista
            if i == len(secs) - 1 and parte == 2:
                extra = ("Termina mencionando que ya llegó otra caja, que la abrirá en el próximo video, e invita a suscribirse y comentar. "
                         "NUNCA digas 'adiós' ni 'hasta la próxima'; la última frase deja intriga.")
            if i == len(secs) - 1 and parte == 1:
                extra = f"Termina en este cliffhanger: {d.get('gancho_parte1')}. Luego Julián invita a la Parte 2 y a dejar teorías en los comentarios, sin decir adiós."
            s["texto"] = escrever_secao(d, parte, s, i, anterior, extra); anterior = s["texto"]
            print(f"  parte {parte} seção {i + 1}: {len(s['texto'].split())} palavras")
        caso["partes"][str(parte)] = {"secoes": secs, "meta": meta(d, parte)}
    return caso


def planejar_visual(caso, parte):
    d = caso["dossie"]
    for s in caso["partes"][str(parte)]["secoes"]:
        if s.get("planos"):
            continue
        n = max(3, round(len(s["texto"].split()) / 45))
        s["planos"] = plano_visual(d, s, s["texto"], n)


# ---------- mini-casos para Shorts (2 partes) ----------
def mini_caso(rnd, usados, base=None):
    """base = dossiê do caso longo (Shorts que apontam para o vídeo longo); None = mini-caso independente ("una caja pequeña")."""
    if base:
        p = (f"Del expediente:\n{json.dumps(base, ensure_ascii=False)}\n\nEscribe DOS Shorts (vertical, unos 55 segundos cada uno, 140 a 160 palabras) "
             "narrados por Julián. Short 1: gancho fuerte en la primera frase, cuenta el inicio del caso y corta en el momento más tenso diciendo "
             "'parte dos en el siguiente Short'. Short 2: retoma, sube el miedo, y termina SIN revelar la verdad: 'el caso completo está en el canal'. "
             "Usa los MISMOS personajes del expediente (por su id).")
        pers_base = base["personajes"]
    else:
        tipo, desc_tipo = rnd.choice(lore.TIPOS_CASO)
        p = (f"Crea una historia corta NUEVA ({tipo}: {desc_tipo}; época {rnd.choice(lore.EPOCAS)}; lugar {rnd.choice(lore.LUGARES)}) que viene en "
             "una caja pequeña del ático, para DOS Shorts (vertical, unos 55 segundos cada uno, 140 a 160 palabras) narrados por Julián. "
             "Short 1: gancho fuerte en la primera frase, presenta y corta en el momento más tenso con 'parte dos en el siguiente Short'. "
             "Short 2: retoma y cierra con un giro perturbador (o un final abierto que da escalofríos), y termina invitando a ver los casos largos del canal. "
             f"2 o 3 personajes con nombres fuertes inventados (no usar: {', '.join(usados[-150:])}).")
        pers_base = None
    p += (" REGLAS DE LOS SHORTS: la PRIMERA frase es un gancho impactante y concreto (nunca un saludo, nunca 'hoy les traigo'), "
          "ej.: 'En mil novecientos veintitrés, una sirvienta desapareció... y su cama seguía tibia.' Frases cortas, ritmo rápido, "
          "una sola línea de historia clara, sin personajes que no estén en la lista, nada de sangre descrita.")
    p += (f" Inserta 2-3 marcas [SFX:nombre] (solo de: {', '.join(SFX_LISTA)}).\nResponde SOLO JSON: "
          '{"titulo_caso": "El Caso <Apellido>", "epoca": "año", "lugar": "...", '
          + ('' if base else '"personajes": [{"id":"p1","nombre":"...","edad":30,"aspecto_en":"physical description in English","ropa_en":"clothes in English"}], ')
          + '"shorts": [{"texto": "...", "titulo": "título YouTube corto con gancho (máx 70 car.)", '
          '"planos": [{"personajes": ["p1"], "prompt_en": "escena fotográfica vertical en inglés, sin describir caras"}]  (7 planos por short)}]}')
    m = _json(p, max_tokens=5000)
    for sh in m.get("shorts", []):
        sh["texto"] = limpar_texto(sh.get("texto", ""))
    if base:
        m["personajes"] = pers_base; m.setdefault("epoca", base.get("epoca")); m.setdefault("lugar", base.get("lugar"))
        m.setdefault("titulo_caso", base.get("titulo", "").split(":")[0])
    return m
