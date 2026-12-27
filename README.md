# Libros de Python para ingeniería

Dos libros web hechos con [Quarto](https://quarto.org).

| Carpeta | Libro |
|---|---|
| `ml/` | Aprendizaje automático en Python |
| `opensees/` | Simulación vehículo–puente con OpenSeesPy |
| `site/` | Portada con los enlaces a los libros |

## Editar y publicar

1. Instalar Quarto 1.11 y las librerías del libro: `pip install -r ml/requirements.txt` o `pip install -r opensees/requirements.txt`.
2. Editar el capítulo (`.qmd`) y verlo en vivo: `quarto preview ml`.
3. Generar el libro: `quarto render ml --to live-html`. Solo se vuelven a ejecutar los capítulos que cambiaron.
4. Subir los cambios, incluida la carpeta `_freeze`, que guarda los resultados. GitHub Actions publica el sitio.

Si cambia `bp.py`, `opsfig.py` o un archivo de `_ctx/`, borre la carpeta del capítulo dentro de `_freeze` para que se ejecute de nuevo.

## Partes de un capítulo

- ` ```{python} `: código que se ejecuta al generar el libro; muestra su resultado.
- `#| code-fold: true`: código plegado de una figura.
- ` ```{pyodide} `: código editable que se ejecuta en el navegador.
- `bp.slider(...)`: figura con deslizador.
- `::: {.quiz answer="2"}`: pregunta; el número es la opción correcta y `.why` la explicación.

## Ajustes

- Usuario y repositorio de los botones de Colab: `_variables.yml` de cada libro y la primera celda de los cuadernos.
- Comentarios al final de cada página: instalar [giscus](https://giscus.app) en el repositorio, activar Discussions y quitar los `#` de `comments` en `_quarto.yml`.
