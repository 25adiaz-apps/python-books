# Instrucciones para Claude Code

Quiero publicar en GitHub Pages los dos libros de esta carpeta (`ml/` y `opensees/`).

1. Comprueba con `gh auth status` que estoy conectado a GitHub. Usa el nombre de repositorio `python-books`. Si mi usuario no es `25adiaz-apps` o prefiero otro nombre, reemplaza `25adiaz-apps/python-books` por el valor correcto en `ml/_variables.yml`, `opensees/_variables.yml`, `README.md` y en todos los cuadernos de `ml/notebooks/` y `opensees/notebooks/`. En la primera celda de los cuadernos cambia también la carpeta `/content/python-books` si el repositorio tiene otro nombre.
2. Inicia el repositorio con la rama `main` y haz el primer commit con todo el contenido, incluidas las carpetas `_freeze` y `_extensions`.
3. Antes de crear nada en GitHub, muéstrame el nombre del repositorio y pregúntame si será público. GitHub Pages en el plan gratuito y los botones de Colab necesitan que sea público.
4. Con mi aprobación, crea el repositorio con `gh repo create`, activa Pages con GitHub Actions como origen (`gh api -X POST repos/<usuario>/python-books/pages -f build_type=workflow`) y después sube la rama `main`.
5. Espera a que termine el flujo `Publish books`. Si falla, lee el registro, corrige la causa y vuelve a subir.
6. Abre el sitio publicado y comprueba: la portada, una figura interactiva de cada libro, el botón "Ejecutar" de `ml/03-pd.html` y un botón "Abrir en Colab". Dame la dirección del sitio y dime qué comprobaste.
