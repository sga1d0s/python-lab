import logging
import shutil
from pathlib import Path


# Volvemos a simular porque vamos a añadir operaciones nuevas.
SIMULACION = True

# Logger propio para los mensajes de este módulo.
logger = logging.getLogger(__name__)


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
            logger.warning(
                "Omitido %s: ya existe %s",
                archivo.name,
                ruta_destino,
            )
            continue

        if simulacion:
            # Registramos el movimiento previsto sin crear carpetas ni mover.
            logger.info(
                "[SIMULACIÓN] movería %s -> %s/",
                archivo.name,
                categoria,
            )
        else:
            # Creamos la subcarpeta únicamente en modo real.
            carpeta_categoria.mkdir(parents=True, exist_ok=True)

            # Movemos el archivo conservando su nombre.
            shutil.move(str(archivo), str(ruta_destino))

            logger.info(
                "Movido %s -> %s/",
                archivo.name,
                categoria,
            )

        # Contamos los archivos simulados o movidos correctamente.
        total += 1

    logger.info("Total ficheros procesados: %s", total)
    return total


def borrar_instaladores(destino, simulacion=True):
    # Solo revisamos la subcarpeta de instaladores.
    carpeta = destino / "instaladores"
    total = 0

    for archivo in sorted(carpeta.glob("*")):
        # Ignoramos posibles subcarpetas.
        if not archivo.is_file():
            continue

        if simulacion:
            # Mostramos lo previsto sin borrar nada.
            logger.info("[SIMULACIÓN] borraría %s", archivo)
        else:
            # unlink() elimina un archivo.
            archivo.unlink()
            logger.info("Borrado %s", archivo)

        total += 1

    logger.info("Total instaladores procesados: %s", total)
    return total


def comprimir(destino, simulacion=True):
    # El ZIP queda junto a la carpeta organizada, fuera de ella.
    ruta_zip = destino.parent / f"{destino.name}.zip"

    # Evitamos sustituir una copia anterior por accidente.
    if ruta_zip.exists():
        logger.warning("Omitida compresión: ya existe %s", ruta_zip)
        return

    if simulacion:
        # No creamos ningún ZIP durante la simulación.
        logger.info(
            "[SIMULACIÓN] comprimiría %s -> %s",
            destino,
            ruta_zip,
        )
    else:
        if not destino.is_dir():
            raise NotADirectoryError(f"No existe la carpeta: {destino}")

        # make_archive añade ".zip", por eso quitamos antes el sufijo.
        # root_dir indica la carpeta cuyo contenido queremos comprimir.
        resultado = shutil.make_archive(
            str(ruta_zip.with_suffix("")),
            "zip",
            root_dir=str(destino),
        )
        logger.info("Comprimido en %s", resultado)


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

    # Los tres pasos respetan la misma variable de simulación.
    organizar(ORIGEN, DESTINO, simulacion=SIMULACION)
    borrar_instaladores(DESTINO, simulacion=SIMULACION)
    comprimir(DESTINO, simulacion=SIMULACION)
