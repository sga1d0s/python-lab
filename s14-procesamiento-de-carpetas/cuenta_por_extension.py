# Path permite trabajar con rutas de archivos y carpetas.
from pathlib import Path


def cuenta_por_extension(carpeta):
    # Guardaremos cada extensión y su cantidad: {".pdf": 3, ".txt": 2}.
    conteo = {}

    # Recorremos el contenido directo de la carpeta, sin entrar en subcarpetas.
    for ruta in carpeta.glob("*"):
        # Contamos únicamente archivos, ignorando las carpetas.
        if ruta.is_file():
            # Obtenemos la extensión en minúsculas: ".PDF" pasa a ".pdf".
            extension = ruta.suffix.lower()

            # Consultamos el contador y sumamos uno.
            # Si la extensión aún no existe en el diccionario, partimos de 0.
            conteo[extension] = conteo.get(extension, 0) + 1

    # Devolvemos el diccionario después de recorrer todos los archivos.
    return conteo


# Este bloque solo se ejecuta al lanzar este script directamente.
# No se ejecuta si otro script importa nuestra función.
if __name__ == "__main__":
    # __file__ es la ruta de este script.
    # resolve() la convierte en absoluta y parent obtiene su carpeta.
    # Con / añadimos las carpetas donde están los archivos de prueba.
    carpeta = Path(__file__).resolve().parent / "datos" / "descargas_desordenadas"

    # Llamamos a la función y guardamos el diccionario que devuelve.
    resultado = cuenta_por_extension(carpeta)

    # items() proporciona parejas (extensión, cantidad).
    # sorted() las ordena alfabéticamente por extensión.
    for extension, cantidad in sorted(resultado.items()):
        # Si la extensión está vacía, mostramos una etiqueta descriptiva.
        etiqueta = extension or "(sin extensión)"

        # <16 alinea el texto a la izquierda en un espacio de 16 caracteres.
        # >3 alinea el número a la derecha en un espacio de 3 caracteres.
        print(f"{etiqueta:<16} {cantidad:>3} ficheros")
