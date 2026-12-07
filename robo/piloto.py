"""EPISODIO PILOTO (introdução do canal): a família Valcárcel desde 1612, a casona, o tio Elías e a descoberta do sótão,
terminando com Julián abrindo o primeiro arquivo (o caso que vai ao ar nos vídeos seguintes).
Gera o roteiro (seções fixas, escritas pela IA dentro da biblia), monta como um "caso" e usa o mesmo render do vídeo longo."""
import json
import caso as C
import lore

SECOES = [
    ("conversa", 3, "interior_silencio", "Gancho frío y presentación",
     "Empieza directo, sin saludo largo: 'Mi tío Elías murió a los noventa y siete años, sentado frente a la ventana del ático... y me dejó su casa.' "
     "Julián se presenta en pocas frases (cálido, cercano, pero se nota que algo lo inquieta), dice que lo que encontró en esa casa cambió su vida "
     "y que este canal existe por eso. Promete contar todo desde el principio. Pide que se queden hasta el final."),
    ("historia", 2, "viento", "Real de Ánimas",
     "Describe el pueblo: la sierra, las calles de piedra, la neblina de cada tarde, las minas abandonadas, las campanas que suenan sin campanero, "
     "los viejos que no dicen el apellido y llaman a la familia 'los de la loma'. La casona en lo alto, mirando al pueblo."),
    ("historia", 3, "viento", "1612: Don Rodrigo",
     "La llegada de Don Rodrigo de Valcárcel y Osorio desde Extremadura en 1612, con Doña Inés y dos hijos, huyendo de algo que nunca se supo. "
     "El valle 'donde no cantan los pájaros'. Las mulas y el ganado para las minas de plata. La riqueza que llega demasiado rápido. Rumores."),
    ("historia", 4, "interior_silencio", "La casona y el retrato",
     "1631: la casona de cantera y el ático 'más grande que la casa misma'. Los albañiles que nadie volvió a ver. El retrato al óleo de Don Rodrigo "
     "en la escalera, la mirada que sigue, y el detalle que Julián notó tarde: la caja de madera con sello de cera a los pies del patriarca."),
    ("historia", 3, "lluvia", "Las generaciones",
     "La Hacienda La Soledad: ganado, café, mezcal. La prosperidad imposible: pozos que no se secan, la epidemia de 1737 que no tocó la casa. "
     "El 'guardián' de cada generación. El incendio de 1858 entre Gaspar y Tomás, la desaparición de Tomás y el ala norte tapiada. "
     "Los revolucionarios que no entraron porque 'ya había alguien adentro'. Todo insinuado, nada explicado."),
    ("historia", 4, "interior_silencio", "El tío Elías",
     "Elías: nacido en 1928, el guardián desde niño, nunca se casó, setenta años solo en la casona. Las fotos por toda la casa y los álbumes: "
     "en casi todas las fotos de familia, Elías está al fondo, serio, mirando a la cámara. El único recuerdo de Julián niño: 'Un día vas a entender'. "
     "La muerte frente a la ventana del ático. El testamento escrito a mano que le deja la casa a Julián, y no a otro."),
    ("historia", 4, "tormenta", "La puerta detrás del armario",
     "Los primeros días de Julián en la casona: ruidos en el techo, el frío en el último piso, una carta sin remitente que llega a su nombre con un "
     "sello de cera roja. El armario del pasillo que estaba un poco separado de la pared. La puerta. La escalera angosta. El olor a papel y polvo."),
    ("historia", 5, "interior_silencio", "El necrotorio de archivos",
     "El ático: enorme, imposible, estantes hasta el techo con cientos de cajas numeradas, unas del siglo XIX y otras de hace pocos años. El escritorio "
     "del tío con la lámpara y la lupa, el libro de registro con fechas de llegada, las notas a lápiz. Julián entiende: son casos, expedientes que alguien "
     "mandó durante décadas, todos con el mismo sello. Su tío nunca fue a la policía. Y lo peor: las cajas siguen llegando, ahora a su nombre."),
    ("cierre", 4, "interior_silencio", "El primer archivo",
     "Julián decide contarlo todo: abrirá una caja en cada video, caso por caso, y tal vez así entienda quién era su tío. Elige la primera caja: "
     "{ARQ}. Describe cómo abre la caja, ve los sobres, elige el primero y rompe su lacre (el sello que se rompe, el olor, lo primero que ve) y corta en suspenso: el caso completo lo contará en el "
     "próximo video, que ya viene (Parte 1). Invita a suscribirse y a comentar qué creen que guardaba la familia. NUNCA digas 'adiós'; la última frase deja un escalofrío."),
]


def criar(primeiro_caso):
    d1 = primeiro_caso["dossie"]
    arq = (f"la CAJA número {d1.get('caja_numero', 7)}: adentro hay {d1.get('sobres_en_caja', 5)} sobres gruesos, cada uno con etiqueta y lacre; "
           f"Julián toma el primero, el ARCHIVO NÚMERO {d1.get('numero')}, cuyo nombre es \"{d1.get('titulo', '')}\" ({d1.get('epoca')}, {d1.get('lugar')}). "
           f"Lo que trae el sobre (describe SOLO estas pruebas, sin inventar otras): {d1.get('caja', '')}. Premisa del caso (no la cuentes, solo "
           f"insinúa el primer detalle): {d1.get('premisa', '')}. Julián dice en voz alta el número y el nombre completo del archivo")
    d = {"titulo": "Los Archivos Valcárcel: El Ático", "apellido_caso": "Valcárcel", "epoca": "varias épocas, de 1612 a hoy",
         "lugar": "Real de Ánimas, sierra de San Luis Potosí, México", "personajes": lore.FIXOS, "piloto": True,
         "ambientacion": "pueblo minero de sierra con neblina, casona colonial de cantera, ático enorme lleno de cajas",
         "guia_visual": ("REGLAS DE ESTE VIDEO: el tío Elías está muerto y aparece SOLO en fotografías antiguas (enmarcadas en la casa, en álbumes, "
                         "en blanco y negro o color desteñido, a distintas edades), nunca vivo en escena. Don Rodrigo aparece SOLO como un retrato al "
                         "óleo antiguo colgado en la escalera. Las escenas históricas (1612, 1631, 1737, 1858, 1914) pueden mostrar gente de época "
                         "sin rostro definido (de espaldas, lejos, en sombra). Escribe en cada prompt_en el año o la época de esa escena. "
                         "Julián nunca muestra el rostro.")}
    secs, anterior = [], ""
    for i, (modo, inten, amb, tit, que) in enumerate(SECOES):
        s = {"titulo": tit, "modo": modo, "intensidad": inten, "ambiente": amb, "que_pasa": que.replace("{ARQ}", arq)}
        extra = ("Este es el EPISODIO PILOTO del canal: Julián cuenta la historia de su propia familia y de la casa (no es un caso de una caja). "
                 "En este video SÍ habla de su familia y de su tío en primera persona cuando hace falta, pero siempre con misterio y sin explicar las sombras. "
                 "Usa SOLO los hechos de la biblia del universo; puedes añadir detalles sensoriales, pero no cambies fechas ni nombres. "
                 "Cuenta SOLO lo de esta sección y continúa con naturalidad desde el final del texto anterior; NO adelantes lo que viene después"
                 + (": la puerta secreta, el ático y las cajas se revelan recién al final del video, aquí como mucho se insinúan." if i < 6 else "."))
        s["texto"] = C.escrever_secao(d, 0, {**s, "modo": "conversa" if modo == "conversa" else ("cierre" if modo == "cierre" else "piloto")},
                                      i, anterior, extra)
        secs.append(s); anterior = s["texto"]; print(f"  piloto seção {i + 1}: {len(s['texto'].split())} palavras")
    meta = {"titulo": "Heredé la casa de mi tío... y encontré esto en el ático | Los Archivos Valcárcel",
            "descricao": "Mi tío Elías murió a los noventa y siete años y me dejó la casona de la familia en Real de Ánimas. "
                         "Detrás de un armario había una puerta... y arriba, cientos de cajas que alguien le mandó durante décadas. "
                         "Este es el comienzo de todo.",
            "tags": ["historias de terror", "misterio", "relatos de terror", "casa embrujada", "herencia", "ático", "los archivos valcárcel"],
            "texto_capa": "LO QUE HABÍA EN EL ÁTICO"}
    return {"id": "piloto", "dossie": d, "partes": {"1": {"secoes": secs, "meta": meta}}}
