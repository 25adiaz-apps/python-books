# Libros de Python para ingeniería

Dos libros web hechos con [MyST](https://mystmd.org) (Jupyter Book 2). Sitio publicado: https://25adiaz-apps.github.io/python-books/

| Carpeta | Contenido |
|---|---|
| `ml/` | Aprendizaje automático en Python |
| `opensees/` | Simulación vehículo–puente con OpenSeesPy |
| `site/` | Portada con los enlaces a los libros |
| `_myst/` | Ajustes comunes de los dos libros: numeración, estilo, pie del menú y la extensión `es.mjs` |
| `binder/` | Librerías del botón de ejecutar en la página (mybinder.org) |

Cada capítulo es un cuaderno de Jupyter (`.ipynb`) con texto en MyST y celdas de código. Los cuadernos guardan sus resultados, así que GitHub Actions publica el sitio sin ejecutar Python. El orden de los capítulos está en el `myst.yml` de cada libro.

## Editar y publicar

1. Instalar las librerías del libro: `pip install -r ml/requirements.txt` o `pip install -r opensees/requirements.txt` (PyTorch, desde su índice: `pip install torch==2.16.0 --index-url https://download.pytorch.org/whl/cpu`).
2. Instalar MyST (requiere Node.js): `npm install -g mystmd@1.15.0`. Para el PDF, instalar también [Typst](https://typst.app) 0.14.2.
3. Editar el capítulo en Jupyter y ejecutarlo completo, para que guarde los resultados. Desde la terminal: `jupyter nbconvert --to notebook --execute --inplace ml/03-pd.ipynb`.
4. Ver el libro en vivo: `cd ml` y `myst start`. El PDF se genera con `myst build --pdf`.
5. Subir los cambios. GitHub Actions genera los dos libros, sus PDF y la portada, y publica el sitio.

Si cambia `bp.py`, `opsfig.py` o un archivo de `_ctx/`, hay que ejecutar de nuevo los capítulos que lo usan.

## Partes de un capítulo

- Etiquetas de celda (`metadata.tags`): `remove-cell` oculta la preparación de cada ejemplo, `hide-input` pliega el código de una figura y `no-pdf` deja la celda solo en la web.
- `#| label: fig-...` y `#| fig-cap: ...` al inicio de una celda: figura numerada con su pie. `#| label: lst-...` y `#| caption: ...`: listado numerado.
- `[%s](#fig-...)`: referencia que escribe el número de la figura, tabla, ecuación o listado.
- `bp.slider(...)`: figura interactiva con deslizador (Plotly).
- `::::{hint} Pregunta N` con `:::{dropdown} Respuesta`: pregunta de repaso con su respuesta plegada.
- Diagramas de flujo: `fig/*.mmd` (mermaid) dibujados como `fig/*.svg` con `mmdc -i eleccion.mmd -o eleccion.svg`, con `htmlLabels: false` para que Typst pueda dibujarlos.

## Ejecutar en la página

Con el botón de encendido de cada capítulo, la página se conecta a un servidor de mybinder.org con las librerías de `binder/requirements.txt` y todas las celdas se pueden editar y ejecutar. La primera vez tarda varios minutos en preparar el entorno. El botón "Abrir en Colab" abre el mismo cuaderno en Google Colab.
