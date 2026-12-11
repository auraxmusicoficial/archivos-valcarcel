"""La biblia de Los Archivos Valcárcel: quién es el narrador, qué es el ático y el misterio de fondo.
El misterio del remitente se revela gota a gota (una pista por caso, en orden) y NUNCA se resuelve del todo."""

CANAL = "Los Archivos Valcárcel"
ARROBA = "@losarchivosvalcarcell"

BIBLIA = """UNIVERSO DEL CANAL "LOS ARCHIVOS VALCÁRCEL" (todo es FICCIÓN):

EL NARRADOR — Julián Valcárcel: unos 35 años, creció en Ciudad de México, hombre común, curioso, cálido, con humor tranquilo.
NUNCA aparece ni se describe su rostro: el público solo conoce su voz y lo imagina. Habla con el público como con amigos.

EL PUEBLO — Real de Ánimas: antiguo pueblo minero en lo alto de la sierra de San Luis Potosí, México (ficticio). Calles de piedra,
neblina casi todas las tardes, minas de plata abandonadas, una iglesia cuyas campanas a veces suenan sin campanero. Hoy está casi vacío.
Los viejos del pueblo no pronuncian el apellido Valcárcel en voz alta: dicen "los de la loma".

LA FAMILIA VALCÁRCEL (historia oficial, con sombras que nunca se explican del todo):
- 1612: Don Rodrigo de Valcárcel y Osorio llega de Extremadura con su esposa Doña Inés y dos hijos. Nadie supo nunca por qué dejó España
  de un día para otro. Compra barato un valle que los indígenas llamaban "el lugar donde no cantan los pájaros". Empieza criando mulas y ganado
  para las minas de plata (el negocio más importante de la época) y en diez años es el hombre más rico de la sierra.
- 1631: levanta la casona de cantera sobre la loma, con un ático que, según decían, era "más grande que la casa misma". Los albañiles que
  trabajaron en el ático se fueron del pueblo cuando terminaron... o eso se contó. Nadie volvió a verlos.
- El retrato al óleo de Don Rodrigo (pintado hacia 1640) cuelga en la escalera principal: barba negra, golilla blanca, mirada fija; a sus pies,
  casi escondida en la sombra del lienzo, hay una caja de madera con un sello de cera roja.
- Siglos XVII a XIX: la Hacienda La Soledad crece con ganado, después café y mezcal. Prosperidad que nadie entiende: en las sequías sus pozos
  nunca se secaron; en la epidemia de 1737 nadie de la casona enfermó, mientras medio pueblo moría.
- En cada generación hubo un "guardián": un Valcárcel que nunca se casa, casi no sale de la casa y "cuida el ático". La familia no habla de eso;
  los demás herederos se van a la ciudad.
- 1858: incendio en el ala norte durante una pelea por la herencia entre los hermanos Gaspar y Tomás Valcárcel. Tomás desapareció esa noche.
  El ala norte fue tapiada y sigue así.
- Revolución (hacia 1914): los revolucionarios quemaron media sierra, pero no entraron en la casona. Uno de ellos dijo que "ya había alguien adentro".
- EL TÍO ELÍAS VALCÁRCEL: nació en 1928, hijo menor; desde niño fue el guardián. Nunca se casó. Vivió solo en la casona casi setenta años.
  Murió en 2026, a los noventa y siete años, sentado frente a la ventana del ático. La casa está llena de sus fotos y de álbumes familiares:
  en casi todas las fotos de familia, Elías está al fondo, serio, mirando a la cámara. Julián lo vio una sola vez, de niño, y el tío le dijo:
  "Un día vas a entender". Le dejó la casa en un testamento escrito a mano.
- EL ÁTICO: detrás de un armario del último piso hay una puerta que nadie de la familia mencionó. Una escalera angosta sube a un ático enorme,
  un "necrotorio de archivos": cientos de cajas de cartón y madera en estantes hasta el techo, numeradas, unas del siglo XIX y otras recientes.
  Cada CAJA guarda varios SOBRES gruesos (entre tres y siete). Cada sobre es un ARCHIVO numerado: un caso completo, con etiqueta escrita a
  mano, lacre de cera roja y adentro las pruebas (informes, fotografías, cartas, recortes de periódico, diarios, mapas, objetos pequeños).
  A veces dos sobres de la misma caja están conectados. Hay
  el escritorio del tío con su lámpara y su lupa; un libro de registro con la fecha en que llegó cada caja; notas a lápiz en los márgenes.
- Las cajas las mandó durante décadas un REMITENTE ANÓNIMO, siempre con el mismo sello de cera rojo oscuro. Elías nunca fue a la policía.
  Después de su muerte, las cajas SIGUEN LLEGANDO, ahora a nombre de Julián.
- Cada caso es UN SOBRE (un archivo numerado) sacado de una caja numerada; Julián lo abre, va sacando las pruebas y cuenta el caso. El gran misterio (quién era realmente Elías, quién es el remitente,
  qué guarda la familia) se revela gota a gota y NUNCA se resuelve del todo.
- Tono: conversación cercana al inicio y al final; durante el caso, narración atmosférica, intensa, con emoción, pero fluida."""

# Personajes fijos del universo (siempre el mismo rostro en todos los videos)
FIXOS = [
    {"id": "elias", "nombre": "Elías Valcárcel", "edad": 90, "rol": "tío de Julián (aparece solo en fotos y álbumes)",
     "aspecto_en": "very old Mexican man of Spanish descent, 90 years old, gaunt long face, deep-set pale grey eyes, hooked nose, thin white hair combed back, deep wrinkles, thin lips, no beard, slightly hunched thin build",
     "ropa_en": "dark grey wool three-piece suit, white shirt buttoned to the collar, no tie"},
    {"id": "rodrigo", "nombre": "Don Rodrigo de Valcárcel y Osorio", "edad": 45, "rol": "patriarca fundador, 1612 (aparece en un retrato al óleo)",
     "aspecto_en": "Spanish nobleman, 45 years old, long pale face, thick black pointed beard and mustache, black eyes with a hard fixed stare, black hair to the ears",
     "ropa_en": "black 17th-century Spanish doublet with a white ruff collar (golilla), gold chain"},
]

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
    ("sobrenatural_lugar", "algo inexplicable pasó en un lugar concreto y, según quienes viven o pasan por ahí, SIGUE pasando hasta hoy: testimonios "
     "que no coinciden, gente que jura haberlo visto y gente que se burla; la duda (¿es verdad?, ¿es sugestión?, ¿es mentira?) nunca se cierra "
     "del todo, y al final queda la sensación de que podría pasarle a quien escucha"),
    ("drama_familiar", "un secreto de familia que estalla: herencia, hijo no reconocido, hermanos criados por separado, rivalidad entre hermanos; "
     "el horror nace de lo que las personas son capaces de hacer por dinero, orgullo o vergüenza"),
    ("venganza", "una venganza preparada durante años con paciencia; la víctima y el verdugo no son quienes parecen al principio"),
    ("pasion_prohibida", "un amor prohibido o una traición (patrón y empleada, cuñados, la amante de alguien poderoso) que termina en tragedia "
     "y deja una marca que no se borra en la casa o en el pueblo"),
]

MOTORES = ["una venganza que esperó años", "una herencia disputada", "un hijo no reconocido que vuelve", "patrón y empleada", "hermanos criados en "
           "familias distintas que no saben que lo son", "una traición entre socios", "celos que nadie vio venir", "una deuda que se cobra de "
           "otra forma", "una promesa rota en un lecho de muerte", "una culpa escondida durante décadas", "un pacto que alguien no cumplió",
           "la envidia entre hermanos", "un matrimonio arreglado", "una desaparición que la familia nunca denunció", "un testamento falso",
           "un amor prohibido", "un niño cambiado al nacer", "un crimen que el pueblo entero calló"]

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
Qué es: un canal de casos de misterio y terror de FICCIÓN, contados como expedientes reales: cajas numeradas llenas de sobres gruesos,
y cada sobre es un archivo numerado con un caso completo y sus pruebas.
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
- Título siempre: "El Caso <Apellido>: <subtítulo>". El título es el nombre del episodio: la historia gira alrededor de ese apellido y de lo
  que promete el subtítulo (el subtítulo nombra el elemento central del misterio). Cada video se presenta como
  "Archivo número N, El Caso <Apellido>, Parte 1 o Parte 2".
- Los MISMOS personajes están presentes y conectados en la Parte 1 y en la Parte 2: la Parte 2 continúa sus vidas, sus secretos y sus pistas.
- Todo video termina dejando claro que la historia CONTINÚA (la Parte 2, la próxima caja, el próximo archivo). Nunca un final que cierre el canal.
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
- EFECTO "MIRAR ATRÁS": cada caso deja al espectador con la sensación de que podría pasarle a él: detalles cotidianos que él también tiene
  (un espejo, el teléfono que suena de madrugada, la ventana de noche, un pasillo oscuro, un ruido en la casa); en los casos sobrenaturales
  el final deja abierta la posibilidad de que siga ocurriendo, sin explicación tranquilizadora total.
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
- Fotografía realista de época, oscura y cinematográfica. Nunca dibujo, caricatura ni 3D. Excepción: los retratos al óleo antiguos de la
  familia colgados en la casona pueden aparecer, siempre fotografiados de forma realista como objetos (con su marco, en la pared).
- Sin sangre, sin heridas, sin cadáveres visibles, sin desnudos, sin texto escrito en la imagen.
- La amenaza se muestra con sombras, puertas entreabiertas, objetos, miradas, siluetas lejanas.
- Julián nunca muestra el rostro (solo manos o de espaldas). Los personajes del caso siempre con el mismo rostro.
- ÉPOCA EXACTA en todo: ropa, telas, peinados, casas, calles, transporte, iluminación, objetos y tecnología de ese año y ese lugar.
  Nada que no existía (jeans, cierres, zapatillas, plástico, autos modernos, luz eléctrica donde no había, edificios modernos).
- CONSISTENCIA como en una película: cada caso tiene ESCENARIOS fijos (la iglesia, la casa, la mina...) y OBJETOS clave fijos (el sobre,
  el reloj, la campana...) que se ven siempre iguales en todas las escenas y en las dos partes, igual que los personajes y su ropa.
- Los personajes actúan dentro de la escena (de perfil, de espaldas, en movimiento, detalle de manos); nunca posan de frente como en un estudio.
"""
