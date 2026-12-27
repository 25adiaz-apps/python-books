# Instrucciones para Claude Code

Quiero publicar en GitHub Pages los dos libros de esta carpeta (`ml/` y `opensees/`), hechos con MyST.

1. Comprueba con `gh auth status` que estoy conectado a GitHub. Usa el nombre de repositorio `python-books`. Si mi usuario no es `25adiaz-apps` o prefiero otro nombre, reemplaza `25adiaz-apps/python-books` por el valor correcto en `_myst/common.yml`, `_myst/sidebar.md`, `site/`, `README.md`, `.github/workflows/publish.yml` (BASE_URL) y en todos los capítulos `.ipynb` de `ml/` y `opensees/`. En la primera celda de los capítulos cambia también la carpeta `/content/python-books` si el repositorio tiene otro nombre.
2. Inicia el repositorio con la rama `main` y haz el primer commit con todo el contenido, incluidos los capítulos con sus resultados guardados.
3. Antes de crear nada en GitHub, muéstrame el nombre del repositorio y pregúntame si será público. GitHub Pages en el plan gratuito, Binder y los botones de Colab necesitan que sea público.
4. Con mi aprobación, crea el repositorio con `gh repo create`, activa Pages con GitHub Actions como origen (`gh api -X POST repos/<usuario>/python-books/pages -f build_type=workflow`) y después sube la rama `main`.
5. Espera a que termine el flujo `Publish books`. Si falla, lee el registro, corrige la causa y vuelve a subir.
6. Abre el sitio publicado y comprueba: la portada, una figura interactiva de cada libro, el botón de ejecutar (Binder) de `ml/pd`, el PDF de cada libro y un botón "Abrir en Colab". Dame la dirección del sitio y dime qué comprobaste.
