# Esquema de datos

Tres archivos CSV separados por **punto y coma** (`;`), en UTF-8. Excel en
español los abre directamente. No usar `;` dentro de un campo de texto.

Fechas: `AAAA-MM-DD`. Si la fuente solo da el mes: `AAAA-MM`.

---

## personas.csv

| Columna | Qué es |
|---|---|
| `id` | Identificador corto, en minúsculas y con guiones: `rodrigo-lara-restrepo`. No cambia nunca. |
| `nombre` | Nombre completo tal como lo trae la fuente más formal (decreto si lo hay). |
| `institucion` | `ejecutivo`, `congreso` o `externo` (quien aparece en un vínculo sin ocupar cargo rastreado). El presidente va como `ejecutivo`. |
| `cargo_actual` | Último cargo conocido. Vacío si salió. |
| `entidad_actual` | Entidad de ese cargo. |
| `nivel` | Ejecutivo: `presidente`, `gabinete`, `presidencia`, `viceministerio`, `entidad`, `fuerza_publica`, `diplomatico`. Congreso: `senado`, `camara`. Externo: vacío. |
| `partido` | Solo si una fuente lo dice. |
| `nota` | Libre, breve. |

## eventos.csv

| Columna | Qué es |
|---|---|
| `id` | `E0001`, `E0002`… |
| `fecha` | Fecha del hecho (no de la nota de prensa), si se conoce. |
| `persona_id` | Debe existir en personas.csv. |
| `institucion` | `ejecutivo` o `congreso`. |
| `tipo` | Ver tabla abajo. |
| `direccion` | `entra`, `sale` o `proceso`. |
| `naturaleza` | Solo para `sale` y `proceso`: `rotacion`, `proceso_abierto` o `sancion_en_firme`. |
| `entidad` | Entidad o corporación. |
| `cargo` | Cargo que asume, deja o en el que está. |
| `cargo_anterior` | Lo que hacía antes, si la fuente lo dice. |
| `acto` | Decreto o resolución (`Decreto 1259 de 2026`). Vacío si la fuente no lo cita. |
| `fuente_url` | Obligatoria. |
| `fuente_medio` | Nombre del medio o entidad. |
| `antecedente` | `si` si ocurrió antes del inicio del rastreo (7 ago / 20 jul 2026) pero explica algo posterior. |
| `estado` | `pendiente`, `aprobado` o `rechazado`. Lo cambia César. |
| `nota` | Libre, breve. |

### Tipos de evento

| `tipo` | `direccion` | `naturaleza` típica |
|---|---|---|
| `designacion_anunciada` | entra | — |
| `nombramiento` | entra | — |
| `posesion` | entra | — |
| `encargo` | entra | — |
| `asume_curul` | entra | — |
| `renuncia` | sale | rotacion |
| `salida` | sale | rotacion |
| `fin_encargo` | sale | rotacion |
| `insubsistencia` | sale | rotacion |
| `renuncia_curul` | sale | rotacion |
| `silla_vacia` | proceso | proceso_abierto |
| `captura` | proceso | proceso_abierto |
| `llamado_juicio` | proceso | proceso_abierto |
| `perdida_investidura_1a` | proceso | proceso_abierto |
| `perdida_investidura_firme` | sale | sancion_en_firme |
| `suspension` | proceso | proceso_abierto |
| `otro` | proceso | — |

## vinculos.csv

| Columna | Qué es |
|---|---|
| `id` | `V0001`… |
| `persona_a` | Persona del ejecutivo (o la que recibe el cargo). |
| `persona_b` | Otra persona, **o** `@congreso` si el vínculo es con la institución (fue congresista, trabajó en una UTL, fue candidato). |
| `tipo` | `excongresista`, `congresista_electo`, `candidato_congreso`, `utl`, `familiar`, `socio_profesional`, `cofundador_partido`, `apoyo_campana`, `colaborador_cercano`, `operador_politico`. |
| `es_puente` | `si` si conecta Congreso ↔ Casa de Nariño. |
| `afirmacion` | Lo que dice la fuente, parafraseado y atribuido. |
| `evidencia` | `A` (documento oficial) o `B` (medio con nombre propio). |
| `fuente_url` | Obligatoria. |
| `fuente_medio` | |
| `estado` | `pendiente`, `aprobado` o `rechazado`. |

## curules.csv

Una fila por curul del Congreso 2026–2030. La genera `python herramientas/actualizar_congreso.py`
desde los directorios oficiales del Senado y de la Cámara (evidencia A). No se edita a mano, salvo las
filas con `origen=manual`, que el script conserva.

| Columna | Qué es |
|---|---|
| id | `sen-` o `rep-` + nombre en minúsculas sin tildes |
| camara | `senado` o `camara` |
| nombre | Nombre completo (en el Senado, tal como lo publica el CNE) |
| partido | Partido o lista que publica el directorio oficial |
| bancada | Grupo para colorear el hemiciclo (lo calcula el script) |
| circunscripcion | Nacional, departamento, CITREP, Indígenas, Negritudes, Exterior u Oposición |
| foto | Ruta local `fotos/<id>.jpg` (vacía si el directorio no publica foto) |
| foto_url, perfil_url, fuente_url | Enlaces oficiales |
| persona_id | Enlace a `personas.csv` cuando el congresista ya tiene ficha |
| estado_curul | `ocupada`, `silla_vacia` o `revisar` |
| origen | `directorio` (lo escribe el script) o `manual` (se conserva) |
| nota | Aclaración corta |

`referencia_cne_senado.csv` guarda la lista de senadores confirmada por el CNE (vía El Universal) y sirve
para poner el nombre completo de cada senador y detectar quién falta en el directorio.

## perfiles_congreso.csv

Lo genera `herramientas/actualizar_perfiles.py`. Una fila por curul (mismo `id` que `curules.csv`).

| Columna | Qué guarda |
|---|---|
| `fecha_nacimiento` | AAAA-MM-DD. La edad se calcula en el visor al día de hoy. |
| `nacimiento_aprox` | `si` cuando la fuente da el 1 de enero (puede que solo se conozca el año); el visor muestra «≈». |
| `nacimiento_fuente_url`, `nacimiento_fuente_medio` | Perfil oficial de la Cámara si la biografía trae la fecha; si no, Congreso Visible (Uniandes). |
| `nacimiento_nota` | Desacuerdos entre fuentes. |
| `votos_tipo` | `candidato` (voto preferente propio), `lista` (lista cerrada: votos de la lista) o `sin_datos`. |
| `votos_lista`, `votos_total` | Lista y total de votos sobre el que se calcula el porcentaje (Senado: país + exterior; Cámara: su circunscripción). |
| `mun1..3`, `dep1..3`, `votos1..3`, `pct1..3` | Los tres municipios con más votos y su porcentaje sobre `votos_total`. |
| `votos_fuente_url`, `votos_fuente_medio`, `votos_nota` | Fuente y explicación (lista cerrada, CITREP, exterior, circunscripción especial). |

## fotos_personas.csv

Fotos de personas que no están en `curules.csv` (Gobierno). Columnas: `persona_id;foto;foto_url;fuente_url;credito;licencia`. `foto` es la ruta dentro de `sitio/` (160×160 JPG). Toda foto lleva crédito y fuente; el visor los muestra en la ficha.
