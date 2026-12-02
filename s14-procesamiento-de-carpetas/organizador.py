from pathlib import Path
import logging
import shutil


# Primero revisaremos la simulación antes de mover archivos.
SIMULACION = True

# Construimos las rutas desde la ubicación de este script.
BASE = Path(__file__).resolve().parent
ORIGEN = BASE / "datos" / "descargas_desordenadas"
DESTINO = BASE / "datos" / "descargas_organizadas"

# Cada extensión indica la subcarpeta que le corresponde.
CATEGORIAS = {
    ".pdf": "documentos",
    ".docx": "documentos",
    ".txt": "documentos",
    ".xlsx": "documentos",
    ".jpg": "imagenes",
    ".jpeg": "imagenes",
    ".png": "imagenes",
    ".mp3": "audio",
    ".wav": "audio",
    ".mp4": "video",
    ".avi": "video",
    ".zip": "comprimidos",
    ".rar": "comprimidos",
    ".iso": "comprimidos",
    ".exe": "instaladores",
    ".msi": "instaladores",
    ".csv": "datos",
}


def organizar(origen, destino, simulacion=True):
    # Evitamos que una ruta incorrecta parezca una carpeta vacía.
    if not origen.is_dir():
        raise NotADirectoryError(f"No existe la carpeta: {origen}")

    total = 0

    # Solo recorremos el contenido directo de la carpeta de origen.
    for archivo in sorted(origen.glob("*")):
        if not archivo.is_file():
            continue

        extension = archivo.suffix.lower()

        # Las extensiones que no estén en el diccionario van a "otros".
        categoria = CATEGORIAS.get(extension, "otros")

        carpeta_categoria = destino / categoria
        ruta_destino = carpeta_categoria / archivo.name

        # No sobrescribimos un archivo que ya exista en el destino.
        if ruta_destino.exists():
            logging.warning(
                "Omitido %s: ya existe %s",
                archivo.name,
                ruta_destino,
            )
            continue

        if simulacion:
            # Registramos el movimiento previsto sin crear carpetas ni mover.
            logging.info(
                "[SIMULACIÓN] movería %s -> %s/",
                archivo.name,
                categoria,
            )
        else:
            # Creamos la subcarpeta únicamente en modo real.
            carpeta_categoria.mkdir(parents=True, exist_ok=True)

            # Movemos el archivo conservando su nombre.
            shutil.move(str(archivo), str(ruta_destino))

            logging.info(
                "Movido %s -> %s/",
                archivo.name,
                categoria,
            )

        # Contamos los archivos simulados o movidos correctamente.
        total += 1

    logging.info("Total ficheros procesados: %s", total)
    return total


if __name__ == "__main__":
    # Enviamos los mensajes tanto al archivo de log como a la terminal.
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s",
        handlers=[
            logging.FileHandler(
                BASE / "organizador.log",
                encoding="utf-8",
            ),
            logging.StreamHandler(),
        ],
    )

    organizar(ORIGEN, DESTINO, simulacion=SIMULACION)
