# Dudas abiertas

Cosas que no quedaron confirmadas en la primera carga (15 dic 2026). Se
resuelven buscando el decreto o una segunda fuente. Al resolver una, se borra
de aquí y se corrige el CSV.

## Fuentes leídas solo por resumen de búsqueda (no abiertas completas)

Estas filas se apoyan en una página que no se leyó entera. Hay que abrirla
antes de aprobar:

- **E0001–E0018** (posesión de los 18 ministros, 7 ago): la nota de Infobae del
  8 ago. Los perfiles sí salen de la nota del 3 ago, que se leyó completa.
- **Renuncia de Viviane Morales** (Bloomberg Línea) y **designación de Ilva
  Myriam Hoyos** (Portafolio): fechas distintas según el medio (31 ago, 2 sep,
  efectiva 7 sep).
- **Silla vacía de Wadith Manzur** (Vanguardia, 29 jul).

## Por verificar

- **Ilva Myriam Hoyos:** ¿se posesionó? ¿En qué fecha y con qué decreto?
- **Viviane Morales:** Noticias RCN y Portafolio dicen que volvió como
  *consejera comisionada de paz*. Falta fecha y acto. Si se confirma, es una
  salida de rotación seguida de una nueva entrada (puerta giratoria interna).
- **Alejandro Ordóñez:** El Espectador habría citado el Decreto 1630 de 2026.
  Confirmarlo en el decreto.
- **Arnaud Penent / Arnaud Francois Gerard (Aerocivil):** dos nombres según el
  medio. Ver el Decreto 1173 de 2026.
- **Natalia López Fuentes:** un resumen de búsqueda dice que también fue
  encargada de la Superintendencia de Subsidio Familiar. Sin fuente leída.
- **DNP:** Publimetro dice que Julián Buitrago llega tras la salida de Carlos
  Sepúlveda, a quien el Gobierno habría desnombrado. Confirmar los dos eventos.
- **Policía:** no hay fuente leída sobre la salida formal del director William
  Oswaldo Rincón Zambrano ni del subdirector Arnulfo Rosemberg Novoa Piñeros.
- **Superintendencias y entidades del 25 ago (Blu Radio):** la nota no detalla
  cargos ni números de decreto. Hay que buscar cada decreto.
- **Enrique Gómez Martínez:** confirmar que se posesionó como senador el
  20 jul 2026. Es la pieza más fuerte del puente (su hijo es jefe de despacho
  del presidente).
- **Karen Manrique:** ¿se aplicó silla vacía a su curul de paz?
- **Martha Peralta:** ¿fue reelegida para 2026–2030? Si no, su captura es solo
  antecedente.
- **Iván Name:** ¿se resolvió la apelación de la pérdida de investidura?
- **Paola Holguín:** ¿se aceptó la renuncia a la curul y en qué fecha?

## Omitidos a propósito en esta carga

- Junta directiva de Colpensiones (Diana Margarita Ojeda Visbal, Nicolás Farfán
  Namen), cónsul en Nueva York (Camilo Naman Louis Castaño) y Hospital San Juan
  de Dios (José Fernando Martínez Lopera): cargos menores para el piloto.
- David Vélez (asesor de IA según Emol): no está claro que tenga cargo formal.
- Decreto 1281 de 2026: deja sin efecto los representantes presidenciales en
  26 CAR. No nombra personas.

## Lo que falta para medir el puente completo

La lista oficial de los 108 senadores y 188 representantes 2026–2030. Con ella
se puede cruzar quién del Congreso tiene familiares, exasesores o copartidarios
en el ejecutivo, siempre con una fuente por vínculo.

## Congreso (curules y fotos, 15 dic 2026)

- El directorio del Senado tiene 102 senadores; la lista del CNE, 103. El que falta es Wadith Manzur, que figura como silla vacía. Hay que confirmar la fecha y el acto de la silla vacía.
- El directorio de la Cámara tiene 181 representantes, mientras que varios medios hablan de 183. Faltan por identificar las dos curules de diferencia.
- Tres representantes no tienen foto en el directorio: Nataly Vélez Lopera, Manuel Alexánder Pérez y Santiago Castro Gómez.
- Las bancadas se calculan a partir del texto del partido. Hay que revisar las coaliciones regionales que quedaron en «Otros partidos y coaliciones» (7 en la Cámara).
- Iván Cepeda (Senado) y Aída Quilcué (Cámara) están en «Estatuto de la Oposición» y no en la bancada de su partido.
- Antes de publicar, decidir el crédito de las fotos oficiales (por ahora: «Fotos: Senado de la República / Cámara de Representantes»).

## Postura frente al Gobierno (posturas.csv)

- Fuente principal: Infobae (8 sep 2026), que coincide con La Veintitrés: 11 partidos de gobierno, 6 independientes y 3 de oposición. Hay que contrastarlo con las comunicaciones oficiales ante el CNE.
- Solo El Colombiano trae a Creemos y Colombia Renaciente (gobierno) y a Unidad en Minga y Comunes (oposición), y lo hace en condicional. Confirmar.
- Un artículo de Infobae del 4 sep ponía a MIRA en gobierno y a AICO en oposición. Las fuentes posteriores dicen que ambos son independientes, y así quedaron.
- Quedan sin declaración: Dignidad & Compromiso (1 senador), Movimiento Libres (1 representante) y las 15 curules de paz, que no son partidos.
- Colombia Humana, Polo y UP se asignan a la postura del Pacto Histórico porque sus congresistas llegaron en esa lista. Confirmar si alguno declaró por separado.
- Ocho congresistas de Alianza Verde pedían ir a la oposición (Infobae), pero la herramienta muestra la postura del partido, no el voto de cada uno.

## Edad y municipios con mayor votación (perfiles_congreso.csv, 15 dic 2026)

- **Votos por municipio:** salen del archivo `elecciones_2026.parquet` del visor de La Silla Vacía (https://www.lasillavacia.com/silla-nacional/las-tripas-de-las-elecciones-al-congreso-y-consultas-2026/), hecho con datos de la Registraduría. No está confirmado si son de preconteo o de escrutinio. El archivo oficial mesa a mesa del Observatorio (MMV_CONGRESO_2026.zip) redirige a la portada y no se pudo bajar. Cuando esté disponible, conviene recalcular con él.
- **Listas cerradas (84 curules):** el voto es por la lista, no por persona. La ficha lo dice y muestra los municipios de la lista.
- **Sin municipios (23):** 16 curules de paz (la fuente no desagrega CITREP por municipio), exterior (Murcia), circunscripciones afro e indígenas (Benavides Angulo, Sandoval Ibáñez, Calvo Largo, Cuasapud, Peralta) y las dos curules del Estatuto de la Oposición (Cepeda, Quilcué).
- **Fechas en desacuerdo** (se usó el perfil oficial de la Cámara): Salamanca Torres (CV: 1979-12-15), Cuenca Chaux (CV: 1975-08-06), Calvo Largo (CV: 1985-09-15).
- **Sin fecha:** Espitia Cabrales y Riveros Páez (Congreso Visible tiene fechas imposibles en 2026).
- **Solo año (≈):** Toro Ramírez, Pizarro García, Valencia Caicedo.
- Congreso Visible lista a Karen Astrith Manrique Olarte en la Cámara, que no figura en el directorio oficial (ver los 181 vs 183).
- Se descartó Wikipedia/Wikidata para las fechas: confundía homónimos (p. ej., Miguel Ángel Pinto Rueda con Miguel Ángel Pinto Hernández).

## Fotos de la Casa de Nariño (fotos_personas.csv, 15 dic 2026)

- 34 de 80 funcionarios tienen foto: 18 de Wikimedia Commons (licencias CC0, CC BY, CC BY-SA o dominio público; autor en la ficha) y 16 oficiales, recortadas a mano. Las oficiales vienen de MinDeporte, MinMinas, DNP, MinTIC, MinAmbiente, MinJusticia, Invías, Aerocivil, UNGRD, ICBF, SIC, ADRES, MinCIT (viceministro de Turismo), Presidencia (Consejería para las Regiones), la Alcaldía de Cali (Nicolás Gómez Arenas) y El Dorado Radio de la Gobernación de Cundinamarca (Natalia López). **Para revisión jurídica:** ninguna de las 16 oficiales trae licencia explícita; se usan con crédito y con fines informativos.
- Ya está todo el gabinete. Solo se aceptó una imagen si el nombre de la persona figura en el archivo, en su descripción o en la noticia que la acompaña, y si la cara no deja dudas. La de Arjona sale de la pantalla gigante de una foto de la COP31 publicada por MinAmbiente.
- Sin foto todavía (46): casi todos los viceministros, la mayoría de directores de entidades, la Policía y las Fuerzas Militares, Tania Gilinski y parte de Presidencia (Carlos Ríos, María Fernanda Sandoval, Andrés Barreto, Carlos Andrés Caicedo). Algunos casos concretos:
  - Policía (policia.gov.co), UIAF (certificado no válido) y Cancillería (foto de posesión del director de Migración) no se dejaron descargar desde aquí.
  - La foto del viceministro Chavarro es de grupo y no permite saber cuál es él. Lo mismo pasa con la viceministra Foliaco (posesión con otras tres personas), con el superintendente Méndez Llach (foto con otro hombre, sin pie de foto) y con Sandra Suárez y Jensy Osorio (foto juntas de la posesión, sin decir quién es quién).
  - Supersociedades, la Contaduría, la ANH, el ICA y Superfinanciera no cargaron o no tienen foto del titular en la página.
  - Carmen Rocío Rangel figura en la ADRES como directora de Gestión de Recursos Financieros, encargada de la Dirección General (resolución del 26 ago 2026).
- Wikipedia confunde homónimos: «Carlos Ríos» llevaba a un poeta argentino y «María Fernanda Sandoval» a un monasterio. Solo se aceptan artículos que dicen que la persona es colombiana.
- El crédito de las fotos de Commons incluye a veces cuentas de usuario (p. ej., «Luisgocol»): se copió tal como aparece en Commons.
