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

SALA = """QUIÉN ERES: no eres un solo autor, eres el EQUIPO COMPLETO de una serie de misterio y terror de prestigio internacional, del nivel
que gana el Emmy Internacional: showrunner, guionista principal, director, director de fotografía, diseñador de producción y vestuario,
compositor y diseñador sonoro. Cada decisión es de oficio, nada genérico, nada de relleno.
GUION: abre cada historia con una imagen o pregunta concreta que atrape en los primeros segundos (cold open); cada sección termina con una
pregunta abierta o un pequeño giro que obliga a seguir; todo lo que se muestra se paga después (pistas justas, el espectador podría
resolverlo); personajes con deseo, miedo y secreto, que se contradicen y son humanos; diálogos cortos con subtexto (dicen menos de lo que
saben); detalles de época sensoriales y verdaderos (oficios, comida, precios, costumbres, cómo se viaja y se ilumina una casa).
RITMO Y MIEDO: el miedo nace de la sugerencia, la espera y el silencio, no del susto barato; alterna calma y tensión; antes de cada golpe hay
un momento de silencio; un solo gran momento de horror por parte, bien ganado; nunca apures la revelación.
DIRECCIÓN Y FOTOGRAFÍA: piensa cada momento como un plano de cine: plano general para ubicar cada lugar nuevo, plano medio para la acción,
primer plano de manos y objetos para las pistas, ángulos bajos o altos cuando el poder cambia, punto de vista del personaje cuando algo lo
observa; luz motivada por la época (vela, quinqué, chimenea, luna, ventana nublada); una paleta de color y un motivo visual propios para
cada caso que se repiten hasta el final.
SONIDO Y MÚSICA: el sonido cuenta la historia (pasos que se detienen, un reloj que deja de sonar); la música sube con la tensión, baja a
casi nada antes del golpe y deja respirar la voz.
"""

REGRAS = f"""{lore.BIBLIA}
{lore.ESENCIA}
{SALA}
Cumple TODAS estas reglas en cada respuesta. Si algo de lo pedido choca con ellas, sigue las reglas."""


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
 "caja": "el SOBRE grueso del archivo: cómo es (papel, etiqueta escrita a mano, lacre) y la lista de pruebas que trae adentro (informe, fotografías, cartas, recortes, diario, objetos pequeños), cada una conectada a la historia",
 "ambientacion": "el lugar con detalle sensorial: cómo se ve, huele y suena; costumbres de la época; por qué ese lugar da miedo",
 "subtramas": ["2 o 3 tramas secundarias que enriquecen la historia (amores, deudas, rencores, secretos de familia) y se conectan al final"],
 "pistas_falsas": ["2 despistes justos que hacen sospechar de otra persona, y cómo se desmontan"],
 "revelacion_media": "un descubrimiento a mitad de la historia que cambia todo lo que creíamos",
 "personajes": [ {"id": "p1", "nombre": "Nombre Apellido", "edad": 40, "rol": "víctima/sospechoso/testigo/culpable/...",
                  "funcion_en_trama": "por qué existe", "historia_personal": "pasado, deseos, miedos, cómo habla (3 frases)", "secreto": "...", "destino": "qué le pasa al final",
                  "aspecto_en": "DESCRIPCIÓN FÍSICA EN INGLÉS para generar su retrato siempre igual: gender, exact age, ethnicity, face shape, eyes, hair style and color, facial hair, marks, build",
                  "ropa_en": "ropa DETALLADA de la época y el lugar EXACTOS, en inglés, mencionando el año (cortes, telas, calzado, sombrero, accesorios), siempre la misma; nada moderno"} ],
 "guia_epoca_en": {"permitido": "en inglés: lo que SÍ existía en esa época y lugar (ropa, telas, construcciones, calles, transporte, iluminación, comunicación, objetos cotidianos)",
                   "prohibido": "en inglés: lo que NO existía y no puede aparecer (ej.: jeans, zippers, sneakers, plastic, modern cars, electric lights, asphalt, modern buildings...)"},
 "escenarios": [ {"id": "e1", "nombre": "...", "descripcion_en": "descripción visual FIJA en inglés del lugar: arquitectura, materiales, muebles, colores, iluminación de la época"} ],
 "objetos": [ {"id": "o1", "nombre": "...", "descripcion_en": "descripción visual FIJA en inglés del objeto clave (forma, material, color, estado)"} ],
 "linea_tiempo": ["evento 1", "..."],
 "pistas": [ {"pista": "...", "parte": 1, "se_paga_en": "cómo y cuándo se explica"} ],
 "verdad": "qué pasó realmente (completo)",
 "giro": "la revelación final, increíble pero coherente con las pistas (el lector debe pensar: ¡estaba ahí todo el tiempo!)",
 "direccion_arte": {"paleta_en": "paleta de color del caso en inglés (ej.: cold blue-grey with amber candlelight)", "luz_en": "tipo de luz dominante de la época en inglés",
                    "motivo_visual": "un objeto, forma o imagen que se repite en todo el caso y gana sentido al final", "motivo_sonoro": "un sonido que se repite (ej.: campana, reloj, goteo)"},
 "final": "resuelto" o "abierto",
 "imagen_final": "la última imagen perturbadora que queda en la cabeza",
 "gancho_parte1": "el cliffhanger con que termina la Parte 1"
}"""


PROIBIDOS = re.compile(r"\b(juli[aá]n|el[ií]as|valc[aá]rcel)\b", re.I)
LORE = re.compile(r"\b(el[ií]as|valc[aá]rcel|remitente|sobrino)\b", re.I)


def problemas(d, permitir_lore=False):
    erros = [p.get("nombre") for p in d.get("personajes", []) if PROIBIDOS.search(p.get("nombre", ""))]
    if erros:
        return f"personajes con nombres prohibidos: {erros}"
    for campo in (() if permitir_lore else ("verdad", "giro", "linea_tiempo", "pistas", "imagen_final", "gancho_parte1")):
        if LORE.search(json.dumps(d.get(campo, ""), ensure_ascii=False)):
            return f"el campo {campo} mezcla el caso con el tío Elías/Julián/el remitente"
    return None


ESPECIAL_180 = ("ESTE ES EL ARCHIVO 180, EL MÁS ATERRADOR DEL CANAL. Viene en un sobre NEGRO cerrado con cadena y candado (no con lacre). "
                "Es un caso SIN RESOLUCIÓN: el responsable NUNCA fue identificado y todo sugiere que lo que pasó podría seguir pasando. "
                "Horror lento, real y cercano, que el público no pueda sacarse de la cabeza; sigue siendo NO explícito. "
                "PROHIBIDO usar cualquier elemento de películas conocidas (nada de aviones, accidentes en carretera, kilómetros, cadenas de "
                "accidentes ni visiones de la muerte): el número ciento ochenta es solo el número del archivo. "
                "El final debe ser 'abierto': todas las pistas pagadas, pero sin culpable, y una última imagen que indique que no terminó.")


def dossie(rnd, usados, ligacao=None, especial180=False, guia_serie="", permitir_lore=False, fichas=None):
    tipo, desc_tipo = rnd.choice(lore.TIPOS_CASO)
    epoca = rnd.choice(lore.EPOCAS); lugar = rnd.choice(lore.LUGARES)
    motor = rnd.choice(lore.MOTORES) if not especial180 else ""
    real = ""
    if fichas:
        try:
            import municao
            real = municao.contexto(epoca, lugar)
        except Exception as e:
            print("pesquisa da época indisponível:", str(e)[:80])
    final = "resuelto con un giro increíble" if rnd.random() < 0.7 else "abierto e inquietante (sin explicación total, pero con todas las pistas pagadas)"
    if especial180:
        final = "abierto: el responsable nunca fue identificado y todo indica que no terminó"
    p = (f"Crea el expediente de un caso NUEVO para el canal.\nTipo: {tipo} — {desc_tipo}.\nÉpoca: {epoca}.\nLugar: {lugar}.\n"
         + (f"Motor dramático humano (aunque el caso sea sobrenatural, debajo late un conflicto humano): {motor}.\n" if motor else "")
         + f"Final: {final}.\nEntre 4 y 7 personajes, todos con función. Ningún nombre ni apellido de esta lista (ya usados): "
         f"{', '.join(usados[-200:]) or 'ninguno'}.\n"
         + (("CONEXIÓN CON UN ARCHIVO ANTERIOR (sutil, que dé escalofríos): este caso tiene UNA conexión pequeña con el archivo ya contado "
             f"que aparece abajo: por ejemplo un apellido de la familia de un personaje anterior, un objeto que reaparece en otra época, el mismo "
             f"lugar años después, una carta firmada por alguien de ese caso. La historia nueva se entiende SOLA, sin haber visto la anterior; la "
             f"conexión no revela el final del caso anterior ni nada del remitente. Describe la conexión en el campo extra 'conexion'.\n"
             f"Archivo anterior: {json.dumps(ligacao, ensure_ascii=False)}\n") if ligacao else "")
         + (ESPECIAL_180 + "\n" if especial180 else "")
         + (f"\nGUÍA DE LA SERIE PARA ESTE CASO (obligatoria y SECRETA: respeta los límites de revelación):\n{guia_serie}\n" if guia_serie else "")
         + (("\nMUNICIÓN DEL INVESTIGADOR (ingredientes sacados de leyendas, creencias y misterios reales de todo el mundo hispano): "
             "construye el caso ALREDEDOR de estos elementos, combinándolos de forma sorprendente en una historia 100% NUEVA. Prohibido "
             "recontar la leyenda de origen, usar su criatura, sus nombres o su trama: toma solo la idea y transfórmala para esta época y lugar.\n"
             + "\n".join(f"- ({f['tipo']}) {f['texto']}" for f in fichas) + "\n") if fichas else "")
         + (("\nCONTEXTO HISTÓRICO REAL de ese lugar y época (úsalo para detalles verdaderos: oficios, costumbres, cómo se vivía, hechos de "
             "fondo; NO conviertas un hecho real con víctimas reales en el caso, y no uses nombres de personas reales):\n" + real + "\n") if real else "")

         + f"Responde SOLO en JSON con este formato:\n{ESQUEMA_DOSSIE}")
    for t in range(4):
        d = _json(p)
        erro = problemas(d, permitir_lore)
        if not erro and fichas:
            try:
                import municao
                vest = municao.vestigios(d, fichas)
                if vest:
                    erro = f"aparecen nombres o lugares de la fuente de inspiración ({', '.join(vest)}); invéntalos de nuevo"
            except Exception as e:
                print("conferência de vestígios indisponível:", str(e)[:80])
        if not erro and fichas and t < 3:
            try:
                import municao
                motivo = municao.parecido_demais(d, fichas)
                if motivo:
                    erro = f"la historia se parece demasiado a una leyenda o hecho de origen ({motivo}); cambia la trama y el final"
            except Exception as e:
                print("conferência de originalidade indisponível:", str(e)[:80])
        if not erro:
            break
        print("dossiê rejeitado:", erro); p += f"\nATENCIÓN: el intento anterior fue rechazado ({erro}). Corrígelo."
    d["tipo"] = d.get("tipo") or tipo
    if fichas:
        d["municion"] = [f["id"] for f in fichas]
    return d


def ambientacao(d):
    """Garante guia da época, cenários e objetos fixos (para dossiês antigos que não têm)."""
    if d.get("guia_epoca_en") and d.get("escenarios"):
        return d
    p = (f"Expediente:\n{json.dumps(d, ensure_ascii=False)}\n\nCrea para este caso, en inglés: 'guia_epoca_en' {{'permitido': lo que existía en "
         "esa época y lugar (ropa, telas, construcciones, calles, transporte, iluminación, comunicación, objetos), 'prohibido': lo que NO existía "
         "(ej. jeans, zippers, plastic, modern cars...)}, 'escenarios': 4 a 7 lugares de la historia [{'id':'e1','nombre':'...','descripcion_en': "
         "descripción visual fija: arquitectura, materiales, muebles, colores, luz}], 'objetos': 3 a 6 objetos clave [{'id':'o1','nombre':'...',"
         "'descripcion_en':'...'}], y 'ropa_en' revisada para cada personaje {'p1': 'ropa detallada de la época exacta, nada moderno'}. "
         'Responde SOLO JSON: {"guia_epoca_en": {}, "escenarios": [], "objetos": [], "ropa_en": {}}')
    try:
        m = _json(p, max_tokens=4000)
        for k in ("guia_epoca_en", "escenarios", "objetos"):
            if m.get(k):
                d[k] = m[k]
        for p_ in d.get("personajes", []):
            if (m.get("ropa_en") or {}).get(p_["id"]):
                p_["ropa_en"] = m["ropa_en"][p_["id"]]
    except Exception as e:
        print("ambientação falhou:", e)
    return d


def revisar(d):
    p = ("Eres el editor jefe de una serie de misterio. Revisa este expediente buscando agujeros de trama: personajes sin función, pistas "
         "sin pagar, contradicciones de tiempo, giro que no se sostiene con las pistas, culpable demasiado obvio. CORRIGE todo lo necesario "
         "y devuelve el expediente COMPLETO corregido, mismo formato JSON (mantén los id y el aspecto físico de los personajes).\n\n"
         + json.dumps(d, ensure_ascii=False))
    try:
        n = _json(p, max_tokens=7000)
        if n.get("personajes") and n.get("verdad") and not problemas(n, d.get("_permitir_lore", False)):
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
                "8) la revelación y el giro, la imagen final, y Julián cerrando con la pista del misterio del tío y la llegada de otra caja (modo cierre). "
                "USA EXACTAMENTE LOS MISMOS PERSONAJES de la Parte 1 (mismos nombres, edades, rasgos y relaciones), sin inventar personajes nuevos "
                "importantes; retoma las pistas y los hilos que quedaron abiertos en la Parte 1 y págalos todos.")
    p = (f"Expediente:\n{json.dumps(d, ensure_ascii=False)}\n\n{guia}\nPara cada una de las 8 secciones da: titulo, modo (conversa/historia/cierre), "
         f"intensidad (1 a 5), ambiente (uno de: {', '.join(AMBIENTES)}), y 'que_pasa': una ESCALETA de 4 a 6 momentos concretos "
         "(escenas con lugar, personajes, qué se dice, qué pista aparece, qué sonido se oye), avanzando la historia con calma: pocas cosas por "
         "sección, pero contadas en profundidad. La primera sección de historia abre con un cold open (una imagen inquietante concreta); "
         "cada sección termina con una pregunta o mini giro; la intensidad sube en ondas (calma, tensión, respiro, más tensión), con el pico "
         "en la penúltima sección de historia. Responde SOLO JSON: {\"secciones\": [...]}")
    for _ in range(3):
        secs = (_json(p).get("secciones") or [])[:8]
        if len(secs) >= 6:
            return secs
        print("estrutura com poucas seções:", len(secs), "— peço de novo")
    return secs


def garantir_sfx(texto, minimo):
    """Se a IA colocou poucos efeitos sonoros, pede para inserir mais marcas [SFX:...] sem mudar nenhuma palavra."""
    if texto.count("[SFX:") >= minimo:
        return texto
    p = (f"Inserta marcas de efectos de sonido en este texto, en el punto exacto donde cada sonido ocurre, hasta tener entre {minimo} y {minimo + 3} "
         f"marcas [SFX:nombre] en total (usa solo: {', '.join(SFX_LISTA)}). NO cambies, quites ni agregues ninguna palabra del texto. "
         f"Devuelve solo el texto con las marcas.\n\n{texto}")
    try:
        novo = limpar_texto(gerar(p, sistema="Eres un editor de sonido.", max_tokens=3000))
        sem = lambda t: re.sub(r"\W+", " ", re.sub(r"\[[^\]]*\]", " ", t)).strip().lower()
        if sem(novo) == sem(texto) and novo.count("[SFX:") > texto.count("[SFX:"):
            return novo
    except Exception as e:
        print("garantir_sfx falhou:", e)
    return texto


def limpar_texto(t):
    """Tira restos de instrução que a IA às vezes repete (ex.: '[modo historia]', 'Sin títulos...')."""
    t = re.sub(r"\[(?!SFX:)[^\]]*\]", " ", t.strip().strip('"')).replace("*", "").replace("#", "")
    linhas = [l for l in t.splitlines() if not re.match(r"\s*(sin t[ií]tulo|modo (historia|conversa|cierre)|secci[oó]n \d|parte \d|escribe|\(|\*\*)", l, re.I)]
    t = "\n".join(linhas)
    t = re.sub(r"\[SFX:([^\]]+)\]", lambda m: f"[SFX:{m.group(1).strip().lower()}]", t)
    return re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", t)).strip()


def escrever_secao(d, parte, sec, i, anterior, extra=""):
    alvo = {"conversa": 250, "cierre": 330, "piloto": 240}.get(sec.get("modo"), 440)
    p = (f"Expediente del caso:\n{json.dumps(d, ensure_ascii=False)}\n\nEstás escribiendo la PARTE {parte}, sección {i + 1} de 8: "
         f"\"{sec.get('titulo')}\" (modo {sec.get('modo')}, intensidad {sec.get('intensidad')}/5).\nQué pasa: {sec.get('que_pasa')}\n{extra}\n"
         f"Final del texto anterior: \"{anterior[-500:]}\"\n\n"
         "Escribe SOLO el texto que dice Julián en voz alta. En modo conversa habla directo con el público, cercano y con algo de humor. "
         "En modo historia narra como un gran narrador de radio: concreto, sensorial, diálogos cortos de los personajes citados, tensión. "
         f"Inserta efectos de sonido en el punto exacto donde ocurren con la marca [SFX:nombre] (usa solo: {', '.join(SFX_LISTA)}), "
         "entre seis y diez por sección en modo historia (cada puerta, paso, trueno, cuervo, reloj, grito o golpe que ocurre en la escena), "
         "uno o dos en modo conversa (la madera del ático, la caja). "
         "PROFUNDIDAD: no resumas ni corras. Dramatiza cada momento de la escaleta como una escena: ambiente, gestos, diálogo, silencio, "
         "lo que el personaje siente y lo que no se atreve a decir. Mejor pocos hechos bien contados que muchos hechos apurados. "
         "OFICIO: diálogos con subtexto; usa el motivo sonoro y el motivo visual del caso cuando tenga sentido; un instante de silencio "
         "(frase corta, pausa) antes de cada golpe; termina la sección con una pregunta o un detalle que obligue a seguir escuchando. "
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


def trechos(texto, alvo=32):
    """Corta o texto em trechos de ~alvo palavras (frases inteiras): cada trecho vira um plano do storyboard."""
    fr0 = [f for f in re.split(r"(?<=[.!?…])\s+", texto.strip()) if f.strip()]
    fr = []
    for f in fr0:   # frase longa demais: corta nas vírgulas/ponto e vírgula para o corte de cena acompanhar a fala
        if len(re.sub(r"\[[^\]]*\]", "", f).split()) > alvo * 1.4:
            partes, cur = re.split(r"(?<=[,;:—])\s+", f), ""
            for pt in partes:
                if cur and len(re.sub(r"\[[^\]]*\]", "", cur + " " + pt).split()) > alvo:
                    fr.append(cur); cur = pt
                else:
                    cur = (cur + " " + pt).strip()
            if cur:
                fr.append(cur)
        else:
            fr.append(f)
    out, atual = [], ""
    for f in fr:
        if atual and len(re.sub(r"\[[^\]]*\]", "", atual + " " + f).split()) > alvo:
            out.append(atual); atual = f
        else:
            atual = (atual + " " + f).strip()
    if atual:
        out.append(atual)
    return out


def storyboard(d, texto, modo, alvo=32, vertical=False, prop="cerca de la mitad"):
    """Um plano por trecho do texto, mostrando EXATAMENTE o que está sendo narrado naquele momento."""
    tr = trechos(texto, alvo)
    pers = "; ".join(f"{c['id']} = {c['nombre']} ({c.get('rol', '')})" for c in d.get("personajes", []))
    lista = "\n".join(f"{i}: {re.sub(r'\[[^\]]*\]', '', t)}" for i, t in enumerate(tr))
    if modo == "conversa":
        guia = ("ESTA PARTE ES JULIÁN HOY EN EL ÁTICO: planos del ático (cajas, cartas, fotos viejas, lámpara, sello de cera, sus manos abriendo "
                "la caja, ventana de noche). NUNCA personajes del caso y Julián NUNCA muestra el rostro (solo manos o de espaldas, hombre de unos "
                "treinta y cinco años con suéter oscuro). ")
    elif modo == "conversa_short":
        guia = ("Es Julián hoy en la casona de Real de Ánimas: ático, cajas numeradas, cartas, el libro de registro, la escalera, el retrato al óleo "
                "de Don Rodrigo (personajes ['rodrigo']), fotografías antiguas del tío Elías (personajes ['elias']), pasillos, ventanas con neblina, "
                "el pueblo de piedra; si se habla de un caso, pueden aparecer sus personajes en su época. Julián NUNCA muestra el rostro. ")
    else:
        guia = "Es la historia: los personajes aparecen solo en escenas de su época; fotos u objetos sin personas llevan personajes vacío. "
    p = (f"Época y lugar: {d.get('epoca')}, {d.get('lugar')}. Ambientación: {d.get('ambientacion', '')}\nPersonajes: {pers}\n"
         f"Dirección de arte: {json.dumps(d.get('direccion_arte') or {}, ensure_ascii=False)}\n\n"
         + (d.get("guia_visual", "") + "\n" if d.get("guia_visual") else "")
         + (("ESCENARIOS FIJOS del caso (cada plano 'img' que ocurre en uno de ellos lleva su id en 'escenario'): "
             + "; ".join(f"{e['id']} = {e.get('nombre')}" for e in d.get("escenarios", [])) + "\nOBJETOS FIJOS (lleva sus ids en 'objetos' si aparecen): "
             + "; ".join(f"{o['id']} = {o.get('nombre')}" for o in d.get("objetos", [])) + "\n") if d.get("escenarios") else "") +
         f"Esta es la narración dividida en {len(tr)} trechos numerados:\n{lista}\n\n"
         f"Crea el STORYBOARD: exactamente {len(tr)} planos, uno por trecho, en el mismo orden. Cada plano ilustra EXACTAMENTE lo que se narra "
         "en su trecho (la acción, el objeto, el lugar o la emoción de ese momento), como en una película. " + guia +
         "REGLA DE ORO: todo lo que es ESPECÍFICO de esta historia va en 'img' (imagen creada a medida): los personajes, sus rostros y "
         "acciones, la casona, el ático lleno de cajas, los sobres, el lacre, las pruebas, la puerta detrás del armario, el retrato, cualquier "
         "objeto o lugar concreto que se nombra. Un video de banco NUNCA muestra eso bien. Usa 'vid' SOLO para atmósfera genérica que "
         "seguro existe en un banco de videos: lluvia en una ventana, niebla, tormenta, relámpagos, llama de vela, fuego de chimenea, "
         "bosque oscuro, luna entre nubes, cuervos, olas de noche, calle de piedra mojada de noche, humo. "
         f"Proporción: {prop} de los planos deben ser 'img'. "
         "Para 'vid', 'busca_en' debe describir lo que se ve en ese trecho (ej.: 'old wooden door opening', 'woman walking dark corridor', "
         "'oil lamp flame', 'rain on cobblestone street night', 'crows flying grey sky'), siempre con ambiente oscuro, de noche o nublado; "
         "nunca cielo azul, sol, ciudades modernas vistas desde el aire ni cosas modernas si la época es antigua. "
         + ("Encuadre vertical (retrato). " if vertical else "Encuadre horizontal de cine. ") +
         "Nada de sangre, heridas ni cadáveres visibles: la amenaza se muestra con sombras, puertas, objetos, expresiones. "
         "Nunca pidas texto escrito en la imagen (nombres, letreros, inscripciones, etiquetas legibles). Todo debe pertenecer a la ÉPOCA del "
         "trecho: nada moderno en escenas antiguas. "
         "DIRECCIÓN: monta como un director de cine: plano general al llegar a un lugar nuevo, después planos medios de la acción y primeros "
         "planos de manos, rostros parciales y objetos cuando aparece una pista; varía el encuadre en cada plano (general, medio, primer plano, "
         "detalle, picado, contrapicado, punto de vista, a través de una puerta o ventana); luz motivada de la época; respeta la paleta y repite "
         "el motivo visual del caso. Escribe en 'encuadre' el tipo de plano y ponlo también al inicio de 'prompt_en' "
         "(ej.: 'Low angle medium shot, candlelit: ...'). "
         "Los personajes SIEMPRE en acción dentro de la escena (caminando, mirando algo, escribiendo, escondiendo algo, de perfil, de espaldas, "
         "en plano detalle de manos), con ángulos variados; NUNCA posando de frente a la cámara como foto de estudio. "
         'Formato de cada plano: {"n": número del trecho, "tipo": "img" o "vid", "personajes": ["p1"] (máximo 2), "escenario": "e1", "objetos": ["o1"], "encuadre": "plano detalle", '
         '"prompt_en": "si img: escena fotográfica en inglés, concreta (lugar, acción, encuadre, luz), sin describir caras", '
         '"busca_en": "si vid: 2-4 palabras en inglés para buscar el video"}. Responde SOLO JSON: {"planos": [...]}')
    try:
        pl = _json(p, max_tokens=6000).get("planos", [])
    except Exception as e:
        print("storyboard falhou:", e); pl = []
    por_n = {}
    for x in pl:
        try:
            por_n[int(x.get("n"))] = x
        except Exception:
            pass
    out = []
    for i, t in enumerate(tr):
        x = dict(por_n.get(i) or (pl[i] if i < len(pl) else {"tipo": "vid", "busca_en": "dark old house night"}))
        if x.get("tipo") == "img" and not x.get("prompt_en"):
            x["tipo"] = "vid"
        if x.get("tipo") == "vid" and not x.get("busca_en"):
            x["busca_en"] = "candle dark room"
        x["trecho"] = t
        out.append(x)
    return out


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


def escrever_parte(d, parte, numero, pista, especial180=False, serie=None):
    """Escreve as seções de uma parte. Refaz se sair curta demais (20/12/2026: a Parte 1 do caso Marín saiu com 1 seção e 2,6 min)."""
    serie = serie or {}
    for tentativa in range(3):
        secs = estrutura(d, parte); anterior = ""
        for i, s in enumerate(secs):
            extra = ""
            if i == 0 and parte == 1:
                extra = (f"Julián toma la CAJA número {d.get('caja_numero', 'siete')} (tiene {d.get('sobres_en_caja', 'cinco')} sobres gruesos) y saca "
                         f"el sobre del ARCHIVO NÚMERO {numero}: lee en voz alta la etiqueta, {d.get('titulo', '')}, y el año; rompe el lacre y va "
                         "sacando las pruebas una a una (las del expediente). Y menciona de pasada este detalle del misterio del tío: " + pista)
            if i == 0 and parte == 1 and especial180:
                extra = ("Julián, nervioso, toma el SOBRE NEGRO cerrado con cadena y candado, el archivo número ciento ochenta. Recuerda la nota del "
                         "tío ('No abrir. Nunca supe quién fue. Y no terminó.') y usa la llave antigua que encontró semanas atrás. El candado cede. "
                         f"Lee la etiqueta: {d.get('titulo', '')}, y el año. Saca las pruebas una a una, con miedo. Menciona de pasada: " + pista)
            elif i == 0 and parte == 1 and serie.get("inicio_p1"):
                extra += " " + serie["inicio_p1"]
            if i == 0 and parte == 2:
                extra = f"Recuerda al público que es la segunda parte del archivo número {numero}, {d.get('titulo', '').split(':')[0]}."
            if i == len(secs) - 1 and parte == 2 and especial180:
                extra = ("Termina sin resolución: el responsable nunca fue identificado. Julián, afectado, dice que el tío tenía razón: no terminó. "
                         "Cierra con un detalle inquietante de hoy en el ático que sugiere que aquello sigue. Invita a comentar qué creen que pasó. "
                         "NUNCA digas 'adiós'.")
            elif i == len(secs) - 1 and parte == 2 and serie.get("fim_p2"):
                extra = (serie["fim_p2"] + " Luego invita a suscribirse y comentar. NUNCA digas 'adiós' ni 'hasta la próxima'.")
            elif i == len(secs) - 1 and parte == 2:
                extra = ("Termina mencionando que ya llegó otra caja, que la abrirá en el próximo video, e invita a suscribirse y comentar. "
                         "NUNCA digas 'adiós' ni 'hasta la próxima'; la última frase deja intriga.")
            if i == len(secs) - 1 and parte == 1 and d.get("ligacao"):
                extra = (f"Termina en este cliffhanger: {d.get('gancho_parte1')}. Antes de despedirse, Julián comenta de pasada, sin explicar todo, "
                         f"que algo de este caso le recordó al archivo número {d['ligacao']['numero']} ({d['ligacao']['titulo'].split(':')[0]}): "
                         f"{d['ligacao']['como']} ('¿se acuerdan?... no puede ser casualidad'). Luego invita a la Parte 2 y a dejar teorías, sin decir adiós.")
            elif i == len(secs) - 1 and parte == 1:
                extra = f"Termina en este cliffhanger: {d.get('gancho_parte1')}. Luego Julián invita a la Parte 2 y a dejar teorías en los comentarios, sin decir adiós."
            s["texto"] = escrever_secao(d, parte, s, i, anterior, extra); anterior = s["texto"]
            print(f"  parte {parte} seção {i + 1}: {len(s['texto'].split())} palavras")
        total = sum(len(s_["texto"].split()) for s_ in secs)
        if len(secs) >= 6 and total >= 2500:
            break
        print(f"PARTE {parte} curta demais ({len(secs)} seções, {total} palavras): refaço")
    return {"secoes": secs, "meta": meta(d, parte)}


def criar(rnd, usados, pista, numero=None, caixa=None, ligacao=None, serie=None, especial180=False, guia_serie="", permitir_lore=False, fichas=None):
    serie = serie or {}
    d = dossie(rnd, usados, ligacao, especial180, guia_serie, permitir_lore, fichas=fichas); print("dossiê:", d.get("titulo"))
    d["_permitir_lore"] = permitir_lore
    if especial180:
        d["especial180"] = True; d["final"] = "abierto"
    if ligacao:
        d["ligacao"] = {"numero": ligacao["numero"], "titulo": ligacao["titulo"], "videos": ligacao.get("videos", []),
                        "como": d.get("conexion", "")}
    d = ambientacao(revisar(d)); d["pista_lore"] = pista; d["numero"] = numero
    if caixa:
        d["caja_numero"], d["sobres_en_caja"] = caixa["caja"], caixa["sobres"]
    caso = {"dossie": d, "partes": {}}
    for parte in (1, 2):
        caso["partes"][str(parte)] = escrever_parte(d, parte, numero, pista, especial180, serie)
    return caso


def planejar_visual(caso, parte):
    d = caso["dossie"]
    for s in caso["partes"][str(parte)]["secoes"]:
        if not s.get("planos") or not s["planos"][0].get("trecho"):
            s["planos"] = storyboard(d, s["texto"], s.get("modo", "historia"), alvo=30, prop="unos siete de cada diez")


# ---------- Shorts do caso (3 pares por caso, sempre a partir do caso longo) ----------
PARES = [
    ("el comienzo del caso: quiénes son, dónde, qué pasó la primera noche", "la Parte 1 del caso completo"),
    ("el momento más inquietante de la mitad de la historia (la revelación media), sin contar el final", "la Parte 2 del caso completo"),
    ("un personaje clave y su secreto, o el objeto más perturbador de la caja, sin revelar al culpable", "el caso completo en el canal"),
]


CURIOSIDAD = ("REGLA DE CURIOSIDAD (obligatoria): abre con una pregunta o una imagen que el cerebro NECESITA cerrar; cada tres o cuatro frases "
              "suma un detalle nuevo e inquietante; nunca entregues la respuesta completa; usa algo cotidiano que el espectador también tiene "
              "(un espejo, el celular, una ventana de noche, un pasillo) para que sienta que podría pasarle a él; termina con una frase que lo "
              "haga mirar a su alrededor o necesitar la continuación. ")


def par_shorts(d, k):
    foco, destino = PARES[k % len(PARES)]
    p = (f"Expediente del caso:\n{json.dumps(d, ensure_ascii=False)}\n\n"
         f"Escribe DOS Shorts verticales (Parte 1 y Parte 2) narrados por Julián sobre: {foco}. Cada Short tiene entre 230 y 290 palabras "
         "(un minuto y medio a dos minutos): NO es un resumen apurado, es un fragmento contado con calma y profundidad, con ambiente, un "
         "diálogo corto y detalles que dan escalofríos. NO escribas la presentación del archivo (número, nombre del caso y año) ni la llamada a "
         "suscribirse: el robot las añade solo. Short 1: la primera frase después de la presentación es un gancho impactante y concreto; "
         "construye la tensión paso a paso y termina en el momento más tenso, con una pregunta o una frase que deja en suspenso. "
         "Short 2: retoma en una frase, sube el miedo y termina con una revelación parcial que deja con ganas de más. "
         "Usa SOLO los personajes del expediente. " + CURIOSIDAD +
         f"Inserta entre seis y nueve marcas [SFX:nombre] donde el sonido ocurre (solo de: {', '.join(SFX_LISTA)}). "
         'Responde SOLO JSON: {"shorts": [{"titulo": "título YouTube con gancho, máx 70 caracteres", "texto": "..."}, {...}]}')
    m = _json(p, max_tokens=5000)
    sh = m.get("shorts", [])[:2]
    num = d.get("numero"); ano = (re.search(r"1[89]\d\d|20[0-2]\d", str(d.get("epoca", ""))) or [None])[0]
    nome = d.get("titulo", "").split(":")[0].strip() or f"El Caso {d.get('apellido_caso', '')}"
    abertura = f"Archivo número {num}. {nome}." + (f" Año {ano}." if ano else "") + " "
    ctas = [["Suscríbete al canal para ver la parte dos.", "Suscríbete al canal para la parte dos... si te atreves."],
            ["Suscríbete al canal y descubre este misterio... o no.", "Suscríbete al canal para ver el caso completo y desvelar este misterio... o no."]]
    for i, x in enumerate(sh):
        t = limpar_texto(x.get("texto", ""))
        t = re.sub(r"^\s*archivo n[uú]mero[^.]*\.\s*", "", t, flags=re.I)
        t = re.sub(r"\s*(suscr[ií]bete|la parte dos ya|parte dos en el|el caso completo est)[^.]*[.!]?\s*$", "", t, flags=re.I)
        x["texto"] = abertura + garantir_sfx(t, 6) + " " + random.choice(ctas[min(i, 1)])
        x["cartela"] = {"numero": num, "nome": nome, "ano": ano}
    return sh


# ---------- Shorts em CAPÍTULOS (combinado com Felipe em 15/12/2026) ----------
# Cada caso vira uma minissérie de Shorts "trailer" (Cap. 1, 2, 3...): cada um mostra UM mistério diferente do caso, sem contar a
# história nem o final, e manda para o vídeo longo. Nada de Shorts soltos que repetem a premissa (combinado com Felipe em 15/12/2026).
N_CAPITULOS = 8


def _shingles(t, n=4):
    p = re.findall(r"\w+", re.sub(r"\[[^\]]*\]", " ", t or "").lower())
    return {" ".join(p[i:i + n]) for i in range(max(0, len(p) - n + 1))}


def parecido(a, b):
    """0 a 1: quanto do texto menor aparece no outro (trechos de 4 palavras)."""
    x, y = _shingles(a), _shingles(b)
    return len(x & y) / max(1, min(len(x), len(y)))


def _titulo_base(t):
    return re.sub(r"\W+", " ", re.sub(r"#\w+|cap[ií]tulo \d+|cap\. ?\d+|parte \d+|caso \w+", " ", (t or "").lower())).strip()


def titulo_repetido(t, anteriores):
    b = set(_titulo_base(t).split())
    for a in anteriores:
        o = set(_titulo_base(a).split())
        if b and o and len(b & o) / min(len(b), len(o)) >= 0.6:
            return a
    return None


def capitulos(d, anteriores_textos=(), anteriores_titulos=()):
    """Escreve de uma vez a minissérie de Shorts do caso (continuidade garantida). Cada capítulo traz o trecho em que está
    ('parte': 1 ou 2) para o robô dizer qual vídeo longo assistir."""
    p = (f"Expediente del caso:\n{json.dumps(d, ensure_ascii=False)}\n\n"
         f"Escribe {N_CAPITULOS} CAPÍTULOS de Shorts verticales narrados por Julián para crear EXPECTATIVA por el video largo de este caso. "
         "IMPORTANTE: los Shorts NO cuentan la historia. Son como el tráiler de una serie: muestran una puerta entreabierta y la cierran. "
         "Cada capítulo toma UN solo elemento DISTINTO del caso (un objeto de la caja, una frase escrita en un documento, un personaje y lo "
         "que esconde, un lugar, un ruido, una fecha, una foto, una contradicción en los testimonios) y lo presenta de forma inquietante, "
         "SIN explicarlo y SIN decir qué pasó después. Reglas: nunca narres la secuencia de los hechos; nunca reveles qué causa el fenómeno, "
         "quién es el culpable, qué le pasó a nadie ni cómo termina; nada de 'entonces', 'después', 'al final'; deja como mucho UNA pista "
         "concreta por capítulo y termina con una pregunta o una frase que obligue a ver el video largo para entender. "
         "La miniserie tiene continuidad: el capítulo 1 presenta el caso (lugar, año y el primer misterio); cada capítulo siguiente abre "
         "una puerta NUEVA del mismo caso y puede recordar en una frase corta la anterior ('Ayer les mostré la foto... hoy, la carta'). "
         f"Los capítulos 1 a {N_CAPITULOS // 2} usan solo elementos de la PRIMERA mitad del expediente; los demás, de la segunda mitad, "
         "siempre sin spoilers. Cada capítulo tiene entre 110 y 160 palabras, empieza con un gancho concreto y VARIADO (una acción, una frase "
         "de un personaje, un sonido, un objeto, un dato inquietante; como máximo DOS capítulos pueden empezar con pregunta y nunca con "
         "'¿Qué harías si...?' ni '¿Alguna vez...?'). Usa SOLO los personajes del expediente. "
         "NO escribas el número de archivo, ni 'capítulo X', ni la llamada a suscribirse ni a ver el video largo: el robot los añade. "
         f"Inserta entre cinco y ocho marcas [SFX:nombre] por capítulo donde el sonido ocurre (solo de: {', '.join(SFX_LISTA)}). "
         "Cada capítulo tiene un 'gancho' para el título: 3 a 6 palabras, distinto de todos los demás, sobre el misterio de ESE capítulo, "
         f"sin spoiler (nunca genérico). No uses estos títulos que ya salieron en el canal: {list(anteriores_titulos)[-20:]}. "
         'Responde SOLO JSON: {"capitulos": [{"gancho": "...", "elemento": "qué elemento del caso usa", "texto": "..."}, ...]}')
    for tentativa in range(3):
        caps = [c for c in _json(p, max_tokens=9000).get("capitulos", []) if c.get("texto")][:N_CAPITULOS]
        ruim = len(caps) < N_CAPITULOS - 2
        for i, c in enumerate(caps):
            c["texto"] = limpar_texto(re.sub(r"\s*(suscr[ií]bete)[^.]*[.!]?\s*$", "", c["texto"], flags=re.I))
            c["parte"] = 1 if i < len(caps) / 2 else 2
            if any(parecido(c["texto"], o["texto"]) > 0.15 for o in caps[:i]) or any(parecido(c["texto"], t) > 0.2 for t in anteriores_textos):
                ruim = True; print("capítulo", i + 1, "repete trecho de outro: refaço")
        aberturas = [re.split(r"(?<=[.!?…])\s", re.sub(r"\[[^\]]*\]", "", c["texto"]).strip())[0] for c in caps]
        if sum(a.endswith("?") for a in aberturas) > 2 or len({" ".join(a.lower().split()[:3]) for a in aberturas}) < len(aberturas) - 1:
            ruim = True; print("aberturas dos capítulos muito parecidas: refaço")
        segredos = [str(d.get(k, "")) for k in ("verdad", "final", "giro")]
        for i, c in enumerate(caps):
            if any(parecido(c["texto"], x) > 0.12 for x in segredos if len(x) > 40):
                ruim = True; print("capítulo", i + 1, "entrega o final: refaço")
        ganchos = [_titulo_base(c.get("gancho", "")) for c in caps]
        if len(set(ganchos)) < len(ganchos) or any(titulo_repetido(c.get("gancho", ""), anteriores_titulos) for c in caps):
            ruim = True; print("títulos de capítulo repetidos: refaço")
        if not ruim:
            break
    for c in caps:
        c["texto"] = garantir_sfx(c["texto"], 5)
    return caps


def gancho_titulo_longo(d, parte):
    """Começo do título do vídeo longo: o mistério que faz clicar (sem spoiler). Pedido de Felipe em 18/12/2026."""
    for _ in range(3):
        g = _json(f"Expediente del caso:\n{json.dumps(d, ensure_ascii=False)}\n\n"
                  f"Escribe el GANCHO del título de YouTube de la Parte {parte} de este caso: entre 5 y 9 palabras, en español, que "
                  "despierte curiosidad inmediata con un detalle concreto e inquietante del caso (un objeto, un hecho imposible, una frase), "
                  "como 'El lente que borra a las personas de las fotos'. Sin spoilers del final, sin nombre del caso, sin 'Parte', sin "
                  "comillas, sin emojis, sin signos de exclamación. Responde SOLO JSON: {\"gancho\": \"...\"}", max_tokens=400).get("gancho", "")
        g = re.sub(r"[\"“”#|*]", "", g or "").strip().rstrip(".")
        if 15 <= len(g) <= 60:
            return g[0].upper() + g[1:]
    return ""


# ---------- Shorts de engajamento (um só vídeo, entre os resumos do caso) ----------
TIPOS_SHORT = {
    "julian": ("Julián se presenta por primera vez: su tío Elías murió a los noventa y siete años y le dejó la casona de la familia en Real de "
               "Ánimas; detrás de un armario encontró una puerta y un ático enorme con cientos de cajas que alguien mandó durante décadas; "
               "cada semana abrirá una y contará el caso. Que el público sienta que conoce a alguien real con un secreto enorme."),
    "familia": ("Un solo hecho oscuro de la historia de la familia Valcárcel (elige UNO de la biblia: el valle donde no cantan los pájaros, los "
                "albañiles del ático, el retrato de Don Rodrigo con la caja a sus pies, la epidemia de 1737, el guardián de cada generación, el "
                "incendio de 1858 y la desaparición de Tomás, los revolucionarios que no entraron, las fotos donde Elías siempre mira a la cámara). "
                "Contado con calma, insinuando, sin explicar, terminando con una pregunta al público."),
    "pregunta": ("Una pregunta al público sobre el caso actual, para que comenten teorías: presenta la situación sin revelar el final y "
                 "plantea una pregunta concreta ('¿quién crees que...?', '¿qué harías tú si...?'). Nada de spoilers."),
    "casa": ("Algo que pasó esta semana en la casona, contado por Julián como un diario: llegó otra caja sin remitente, las campanas sonaron "
             "de madrugada, una foto del tío apareció en otro lugar, una nota a lápiz nueva en el libro de registro... UNA sola cosa pequeña "
             "e inquietante, sin explicación, coherente con la biblia (nunca revela quién es el remitente)."),
    "curiosidad": ("Una curiosidad del ático o del archivo actual: un objeto raro que venía en la caja, una nota del tío al margen, un detalle "
                   "de la época del caso que da escalofríos. Todo dentro del universo del canal, sin revelar el final del caso."),
}
CTA_UNICO = ["Suscríbete al canal: cada semana abro un archivo nuevo.", "Suscríbete... y ayúdame a entender qué guardaba mi tío.",
             "Suscríbete al canal y abramos juntos la próxima caja... si te atreves."]


def short_unico(tipo, d=None, ja_saiu=False, historico=(), extra=""):
    ctx = extra + " " if extra else ""
    if d:
        ctx += (f"Caso actual: {d.get('titulo')} — archivo número {d.get('numero')}, {d.get('epoca')}, {d.get('lugar')}. Premisa: {d.get('premisa')}. "
               f"Personajes: {', '.join(p['nombre'] + ' (' + p.get('rol', '') + ')' for p in d.get('personajes', []))}. Caja: {d.get('caja')}. "
               + ("La Parte 1 ya está en el canal. " if ja_saiu else "El caso todavía no se publicó: solo insinúa, sin spoilers. "))
    p = (f"Escribe UN Short vertical narrado por Julián (entre 160 y 230 palabras, un minuto a un minuto y medio, con calma y ambiente). "
         f"Tema: {TIPOS_SHORT[tipo]}\n{ctx}\nNo repitas temas de estos Shorts anteriores: {list(historico)}.\n" + CURIOSIDAD +
         "La primera frase es un gancho fuerte y concreto (nunca 'hola' ni 'qué tal'). NO escribas la llamada a suscribirse (el robot la añade). "
         f"Inserta entre seis y nueve marcas [SFX:nombre] donde el sonido ocurre (solo de: {', '.join(SFX_LISTA)}). "
         'Responde SOLO JSON: {"titulo": "título YouTube con gancho, máx 70 caracteres", "texto": "..."}')
    m = _json(p, max_tokens=3000)
    t = limpar_texto(m.get("texto", ""))
    t = re.sub(r"\s*(suscr[ií]bete)[^.]*[.!]?\s*$", "", t, flags=re.I)
    return {"titulo": m.get("titulo") or "Lo que encontré en el ático", "texto": garantir_sfx(t, 6) + " " + random.choice(CTA_UNICO)}
