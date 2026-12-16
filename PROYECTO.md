# Plaza de Bolívar (nombre de trabajo)

Rastreador de quién entra y quién sale del poder nacional en Colombia, y de los
**puentes** entre el Congreso y la Casa de Nariño. Inspirado en el modelo de
ccporg.org (entradas/salidas + red de vínculos), adaptado a Colombia.

## Decisiones tomadas (diciembre de 2026)

| Tema | Decisión |
|---|---|
| Instituciones | Solo **Congreso** y **Casa de Nariño**. Nada del Liévano ni de las cortes como edificio propio. |
| Ejecutivo | Todo el ejecutivo nacional: Presidencia (DAPRE), ministros, viceministros, superintendentes, departamentos administrativos, agencias, cúpula de Policía y embajadas. |
| Congreso | Entradas y salidas de curules (periodo 2026–2030, instalado el 20 jul 2026): posesiones, renuncias, reemplazos, silla vacía, pérdida de investidura, capturas. |
| Eje | **El puente**: congresistas, excongresistas y su entorno que reciben cargos en el ejecutivo. |
| Cuotas | Solo se publica un vínculo si una fuente lo afirma, y se enlaza. Nada de rumores. |
| Inicio | Desde el 7 de agosto de 2026 (ejecutivo) y el 20 de julio de 2026 (Congreso). Los hechos previos entran como *antecedente*. |
| Identidad | Por ahora @politicaparaelotro (va a cambiar). |
| Publicación | Privado y local hasta tener el gabinete completo y revisado. Luego GitHub. |
| Revisión jurídica | La hacen otras personas antes de publicar. |
| Tiempo de revisión | ~1 hora a la semana: Claude extrae y propone, César aprueba. |

## Reglas editoriales (no negociables)

1. **Cada fila tiene fuente.** Sin URL no entra.
2. **Salir no es caer.** Toda salida se marca como `rotacion` (renuncia, cambio,
   fin de encargo) o como proceso/sanción. Un proceso abierto **nunca** se
   presenta como condena.
3. **Proceso abierto ≠ sanción en firme.** Pérdida de investidura en primera
   instancia, captura o llamado a juicio = `proceso_abierto`. Solo un fallo
   ejecutoriado es `sancion_en_firme`. Si un caso se archiva o hay absolución,
   se actualiza el mismo día que se sepa.
4. **Vínculos solo con lo que dice la fuente.** Se copia la afirmación, se
   atribuye al medio y se enlaza. No se infieren parentescos por apellidos.
5. **Nada de datos personales sensibles.** No se publican cédulas, direcciones,
   teléfonos ni datos de familiares que no sean figuras públicas. La cédula de
   los decretos puede usarse en privado para distinguir homónimos, nunca se
   muestra.
6. **Niveles de evidencia de un vínculo:**
   - **A**: documento oficial (decreto, resolución, gaceta, acta).
   - **B**: medio de comunicación que lo afirma con nombre propio.
   - No existe nivel C: el rumor no entra.

## Cómo se trabaja (flujo semanal)

1. Claude busca movimientos nuevos y los agrega a `datos/*.csv` con
   `estado = pendiente`.
2. César abre los CSV (Excel los abre directo, separador `;`), revisa y cambia
   `estado` a `aprobado` o `rechazado`. Lo dudoso queda en `datos/REVISAR.md`.
3. `python herramientas/construir.py` valida los datos y regenera el visor.
4. Abrir `sitio/index.html` en el navegador.

## Carpetas

```
PROYECTO.md            este documento
datos/
  ESQUEMA.md           qué significa cada columna y cada valor
  personas.csv         una fila por persona
  eventos.csv          una fila por movimiento (entra / sale / proceso)
  vinculos.csv         una fila por vínculo con fuente
  REVISAR.md           dudas abiertas que hay que resolver
herramientas/
  construir.py         valida los CSV y genera sitio/datos.js
sitio/
  index.html           visor local (se abre con doble clic)
  datos.js             generado; no editar a mano
```

## Próximas fases

1. **Piloto (ahora):** gabinete, Presidencia y entidades nacionales desde el
   7 de agosto, más los movimientos de curules.
2. **Completar:** viceministros y superintendentes que faltan; posesiones
   confirmadas por decreto; lista de los 108 senadores y 188 representantes
   para poder medir el puente completo.
3. **Dinero:** contratos SECOP (reusar Contratos Brandi) y financiación de
   campañas (Cuentas Claras) como nuevas capas de vínculo.
4. **Plaza 3D** como gancho, antes de que arranque la Ley de Garantías
   (elecciones regionales de octubre de 2027).

## Actualizar el Congreso

```
python herramientas/actualizar_congreso.py
python herramientas/construir.py
```

El primer comando baja los directorios oficiales del Senado y de la Cámara, rehace `datos/curules.csv` y
descarga las fotos que falten en `sitio/fotos/`. El segundo valida todo y regenera el visor. El visor tiene
cuatro pestañas (Congreso, Casa de Nariño, Puentes y Movimientos). Se puede abrir directamente en una de ellas
con `index.html#senado`, `#camara`, `#casa`, `#puentes` o `#movimientos`.

## Edad y votación por municipio

`python herramientas/actualizar_perfiles.py --cache <carpeta>` y luego `python herramientas/construir.py`. La caché guarda los perfiles y el parquet descargados. Necesita pandas y pyarrow. Ver `datos/REVISAR.md` para los límites de la fuente.
