# Plaza de Bolívar (nombre de trabajo)

Rastreador de quién entra y quién sale del poder nacional en Colombia (Congreso y Casa de Nariño) desde el 7 de agosto de 2026, y de los puentes entre los dos. Cada dato tiene fuente pública.

**Borrador en revisión.** Ver en línea: https://cesaraugustopardoacosta-design.github.io/plaza-de-bolivar/

Para abrirlo sin internet, descarga el repositorio (Code → Download ZIP) y haz doble clic en `index.html`.

## Cómo actualizarlo

```
python herramientas/construir.py
```

Valida los CSV de `datos/` y regenera `sitio/datos.js`. Al subir los cambios a GitHub, la página se actualiza sola en uno o dos minutos. Las reglas editoriales y el flujo de trabajo están en [PROYECTO.md](PROYECTO.md); las dudas abiertas, en [datos/REVISAR.md](datos/REVISAR.md).
