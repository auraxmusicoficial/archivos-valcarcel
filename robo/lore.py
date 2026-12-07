"""La biblia de Los Archivos Valcárcel: quién es el narrador, qué es el ático y el misterio de fondo.
El misterio del remitente se revela gota a gota (una pista por caso, en orden) y NUNCA se resuelve del todo."""

CANAL = "Los Archivos Valcárcel"
ARROBA = "@losarchivosvalcarcell"

BIBLIA = """UNIVERSO DEL CANAL "LOS ARCHIVOS VALCÁRCEL" (todo es FICCIÓN):
- Narrador: Julián Valcárcel, unos 35 años, hombre común, curioso, cálido y con humor tranquilo; habla con el público como con amigos
  ("¿qué tal, cómo están?", "pónganse cómodos"). No es detective ni experto: es alguien que heredó algo que no entiende.
- Su tío, Elías Valcárcel, vivió solo en una casona antigua a las afueras de un pueblo sin nombre. Murió hace unos meses. Le dejó la casa a Julián.
- En el ático (y en un depósito escondido detrás de una pared falsa) Julián encontró cientos de cajas de cartón y de madera.
  Cada caja contiene un CASO: cartas, fotografías, recortes, diarios, objetos. Algunas son de 1800 y pico; otras, de hace pocos años.
- Todas fueron enviadas a Elías por un REMITENTE ANÓNIMO durante décadas. Sin dirección de regreso. Siempre el mismo sello de cera rojo oscuro.
- Elías nunca fue a la policía. Nunca se lo contó a nadie. Pero las leía todas: hay notas suyas a lápiz en los márgenes.
- Lo más perturbador: después de la muerte de Elías, las cajas SIGUEN LLEGANDO. Ahora a nombre de Julián.
- Cada video, Julián abre una caja y cuenta el caso. Él lo cuenta con sus palabras, como quien lee el expediente en voz alta y lo vive.
- El gran misterio ("el misterio de los misterios"): quién era realmente el tío Elías, quién es el remitente y por qué eligió a esta familia.
  Se revela gota a gota con detalles pequeños; NUNCA se resuelve del todo. Julián no saca conclusiones definitivas.
- Tono: conversación cercana al inicio y al final; durante el caso, narración atmosférica, intensa, con emoción, pero fluida."""

# Una pista por caso, en este orden. Julián la menciona al abrir la caja o al cerrar el video (de pasada, sin explicar demasiado).
PISTAS = [
    "Dentro de la caja, una nota a lápiz del tío Elías en el margen: 'Este también lo vi antes de que pasara.'",
    "El sello de cera rojo de todas las cajas tiene una letra gastada que parece una V... o tal vez una U al revés.",
    "Julián encuentra en el ático un calendario viejo del tío con días marcados: coinciden con las fechas en que llegaban las cajas.",
    "El cartero del pueblo dice que nunca entregó una caja en esa casa. Que 'ya estaban en la puerta' cuando él pasaba.",
    "Una de las fotografías de esta caja muestra, al fondo, a un hombre que se parece demasiado al tío Elías de joven. Pero la foto es de 1911.",
    "El tío dejó un cuaderno con una lista de apellidos tachados. Algunos aparecen en casos ya contados.",
    "La caja de hoy llegó con el nombre de Julián escrito a mano... con la misma letra que las notas del tío.",
    "Julián encuentra una llave antigua dentro de un sobre de esta caja. No abre ninguna puerta de la casa. Todavía.",
    "Un vecino anciano recuerda que, de niño, vio al tío Elías recibir una caja de manos de una mujer vestida de negro, sin rostro visible.",
    "En el depósito hay una caja numerada con el número cero. Está vacía, pero el polvo dibuja la forma de algo que estuvo dentro.",
    "El remitente empezó a dejar una línea escrita en cada caja: 'Ya casi lo entiendes, Julián.'",
    "Julián descubre que la casa aparece en un plano de 1840... con el ático ya dibujado, antes de que existiera el pueblo.",
    "Una carta del tío, sin enviar, dirigida a 'quien venga después de mí': 'No las abras de noche. Y si las abres, termínalas.'",
    "La llave encaja en un baúl del depósito. Dentro hay más cartas... respondidas por el tío. Él le contestaba al remitente.",
    "En una de las respuestas, el tío escribe: 'No voy a contarlo. Que lo cuente el que venga después.' Julián siente que habla de él.",
    "Las cajas nuevas traen polvo del mismo ático. Como si alguien las armara dentro de la casa.",
    "Una fotografía reciente muestra la ventana del ático iluminada, tomada desde afuera, la noche en que Julián grabó el primer video.",
    "El remitente firma por primera vez con una inicial: 'E.'",
    "Julián encuentra el certificado de defunción del tío... y la fecha está escrita a mano, con tinta más nueva que el resto.",
    "Un comentario de un espectador le hace notar algo: en cada caso hay alguien que 'guarda las cosas' y nunca habla. Como el tío.",
]

TIPOS_CASO = [
    ("criminal", "un crimen real dentro de la ficción: asesinato o desaparición con un culpable humano; el culpable es quien MENOS se sospecha"),
    ("sobrenatural", "algo que no tiene explicación lógica; las pistas parecen racionales hasta que dejan de serlo"),
    ("suspense", "una situación que se cierra lentamente sobre los personajes: encierro, acoso, una presencia que se acerca"),
    ("quien_fue", "un 'quién lo hizo' con varios sospechosos bien definidos; el culpable es el menos sospechado, pero las pistas estaban ahí"),
]

EPOCAS = [
    "1850-1899 (siglo XIX: velas, carruajes, haciendas, conventos, minas)",
    "1900-1939 (principios del siglo XX: primeros automóviles, telégrafo, posguerra, pueblos aislados)",
    "1940-1969 (radio, fotografías en blanco y negro, internados, fábricas, carreteras de tierra)",
    "1970-1999 (televisión, teléfonos de disco, casetes, moteles, barrios obreros)",
    "2000-2025 (celulares, cámaras de seguridad, redes sociales, ciudades medianas)",
]

LUGARES = ["un pueblo de montaña en México", "una hacienda en el norte de México", "un pueblo costero de Chile", "una ciudad colonial de Perú",
           "un pueblo de los Andes en Bolivia", "una aldea de Galicia, España", "un pueblo de Castilla, España", "una estancia en la pampa argentina",
           "un pueblo cafetero de Colombia", "una ciudad portuaria de Uruguay", "un pueblo minero de Chile", "un barrio antiguo de Ciudad de México",
           "un pueblo selvático de Guatemala", "una isla pequeña frente a Venezuela", "un pueblo andino de Ecuador", "una villa de Andalucía, España"]

# ---------------------------------------------------------------------------------------------------------------
# LA ESENCIA DEL CANAL — reglas completas que la IA recibe en TODAS las etapas (expediente, guion, imágenes, Shorts).
ESENCIA = """
=== LA ESENCIA DE "LOS ARCHIVOS VALCÁRCEL" ===
Qué es: un canal de casos de misterio y terror de FICCIÓN, contados como expedientes reales que llegan en cajas.
La sensación que buscamos: "no puedo dejar de escuchar, aunque quiero mirar hacia otro lado". Escalofrío, intriga, ganas de comentar teorías.
Inspiración de tono: los grandes programas de casos sin resolver y los mejores narradores de radio de terror; NUNCA tono infantil ni de broma.
La fuerza está en: atmósfera, detalles concretos (olores, sonidos, objetos), personajes humanos creíbles, tensión que crece, un giro que deja helado.

=== EL NARRADOR: JULIÁN VALCÁRCEL ===
- Habla como una persona real, cálida, curiosa y con humor tranquilo cuando conversa con el público (inicio y cierre del video).
- Ritmo normal de conversación. No es solemne ni dramático en la charla; guarda la intensidad para la historia.
- Durante la historia narra en TERCERA PERSONA lo que dice el expediente. Él NO estuvo allí, NO es detective, NO resuelve nada por su cuenta:
  descubre la verdad junto con el público al leer la caja.
- Nunca saluda ni se presenta en medio de la historia. Saluda una sola vez, al inicio del video.
- Nunca se despide con 'adiós', 'hasta la próxima' o 'chao': siempre cierra dejando intriga y una invitación (Parte 2, otra caja, comentar).
- Nunca afirma que los casos son reales ni pide al público que investigue a personas reales.

=== EL MISTERIO DE FONDO (el tío Elías y el remitente) ===
- Es el hilo de toda la serie y se revela GOTA A GOTA: UNA sola pista por caso, la que se indique, y nada más.
- NUNCA se resuelve: nadie descubre quién es el remitente ni qué era realmente el tío. Julián especula poco y no saca conclusiones.
- Vive SOLO en la charla de Julián (apertura de la caja y cierre). NUNCA entra en la historia del caso.
- El tío Elías, Julián, el remitente, la casa y las cajas NO participan en los hechos del caso, no conocían a los personajes,
  no causaron nada, y la verdad o el giro del caso NUNCA los involucran.

=== LOS CASOS ===
- Siempre FICCIÓN: personas, pueblos (pueden ser ficticios dentro de países reales), empresas y hechos inventados.
  Nunca usar crímenes reales, víctimas reales, asesinos reales, famosos, políticos ni personas vivas o muertas reales.
- Nombres y apellidos fuertes, memorables, coherentes con la época y el país. Nunca Julián, Elías ni Valcárcel. Nunca repetir nombres de casos anteriores.
- Título siempre: "El Caso <Apellido>: <subtítulo>".
- Entre cuatro y siete personajes; TODOS tienen función (víctima, sospechoso, testigo, culpable, pista viviente, despiste justo).
  Cada personaje mantiene el mismo nombre, edad, aspecto y forma de ser de principio a fin, en las dos partes.
- Continuidad absoluta: fechas, lugares, objetos y hechos no cambian entre secciones ni entre la Parte 1 y la Parte 2.
- Toda pista sembrada se paga. Nada aparece "de la nada" en el final. El público, al conocer el giro, debe pensar: "¡estaba ahí todo el tiempo!".
- En los casos de "quién fue", el culpable es quien MENOS se sospecha, pero con pistas justas que lo señalaban.
- Final: unos siete de cada diez casos se resuelven con un giro increíble y lógico; los demás quedan abiertos pero inquietantes
  (con todas las pistas pagadas y una última imagen que da escalofríos, no por falta de idea).
- El culpable humano actúa por motivos humanos comprensibles: celos, dinero, herencia, miedo, venganza, culpa, un secreto que proteger.
- Lo sobrenatural, cuando existe, tiene reglas propias y coherentes dentro de la historia.

=== QUÉ ESTÁ PROHIBIDO EN LA HISTORIA ===
- Gore explícito: describir heridas, sangre, mutilaciones, torturas o cuerpos en detalle. La muerte se insinúa; el horror está en lo que NO se ve.
- Cualquier contenido sexual, desnudez o violencia sexual (ni insinuada).
- Violencia contra niños o animales mostrada o descrita. Un niño puede estar en peligro o desaparecer, pero nunca se describe daño.
- Suicidio o autolesión descritos o explicados como método; si un personaje muere así, se menciona con respeto y sin detalles.
- Explicar el crimen con una enfermedad mental ("estaba loco", "personalidad múltiple", "esquizofrénico") o burlarse de discapacidades.
- Odio, burla o estereotipos negativos sobre etnias, pueblos indígenas, religiones, nacionalidades, género u orientación.
- Satanismo glorificado, rituales explicados paso a paso, "cómo invocar" o cualquier instrucción que el público pueda imitar.
- Instrucciones peligrosas: venenos, armas, cómo cometer o encubrir un crimen con detalles reproducibles.
- Política, partidos, gobiernos reales, marcas reales, canciones reales.
- Trucos de guion baratos: "todo era un sueño", viajes en el tiempo, bucles temporales, clones, versiones futuras, gemelos secretos sin pistas,
  "el narrador era el culpable", "era el tío Elías".
- Religión ofendida: iglesias, sacerdotes o fe pueden aparecer en la historia, pero nunca ridiculizados ni como blanco de odio.

=== CÓMO SE CUENTA ===
- Español latinoamericano neutro, natural, frases de largo variado, números escritos con letras.
- Concreto y sensorial: el crujido, el olor a humedad, la carta con la letra temblorosa. Diálogos cortos y creíbles de los personajes.
- La tensión crece por secciones; cada sección termina con algo que obliga a seguir escuchando.
- Efectos de sonido marcados [SFX:...] solo donde el sonido ocurre de verdad en la escena.
- Shorts: la primera frase es un gancho impactante y concreto (nunca un saludo); ritmo rápido; la Parte 1 corta en el momento más tenso
  y la Parte 2 cierra con un giro o señala el caso completo en el canal.

=== LAS IMÁGENES ===
- Fotografía realista de época, oscura y cinematográfica. Nunca dibujo, pintura, caricatura ni 3D.
- Sin sangre, sin heridas, sin cadáveres visibles, sin desnudos, sin texto escrito en la imagen.
- La amenaza se muestra con sombras, puertas entreabiertas, objetos, miradas, siluetas lejanas.
- Julián nunca muestra el rostro (solo manos o de espaldas). Los personajes del caso siempre con el mismo rostro.
"""
