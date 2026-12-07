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
