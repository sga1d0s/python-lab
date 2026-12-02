import os
import sqlite3
from pathlib import Path

from openpyxl import load_workbook


def carga_excel(ruta_excel):
    # Leemos el Excel antes de modificar la base de datos.
    libro = load_workbook(ruta_excel, read_only=True, data_only=True)

    try:
        hoja = libro["incidencias"]
        incidencias = []

        # Saltamos la cabecera y obtenemos los valores de cada fila.
        for fila in hoja.iter_rows(min_row=2, values_only=True):
            if fila[0] is None:
                continue

            # Seleccionamos las siete columnas de nuestra tabla.
            # Las horas vacías conservan el valor None.
            incidencias.append((
                fila[0],  # id
                fila[1],  # fecha
                fila[2],  # categoria
                fila[4],  # prioridad
                fila[5],  # estado
                fila[6],  # tecnico
                fila[8],  # horas_resolucion
            ))

        # Evitamos vaciar la tabla si el Excel no contiene datos.
        if not incidencias:
            raise ValueError("El Excel no contiene incidencias.")

        return incidencias

    finally:
        libro.close()


def crear_incidencias(ruta_db, incidencias):
    conexion = sqlite3.connect(ruta_db)

    try:
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS incidencias (
                id TEXT PRIMARY KEY NOT NULL,
                fecha TEXT NOT NULL,
                categoria TEXT NOT NULL,
                prioridad TEXT NOT NULL,
                estado TEXT NOT NULL,
                tecnico TEXT NOT NULL,
                horas_resolucion REAL
            )
        """)

        # Sustituimos el contenido de la tabla en cada carga.
        # Esto elimina las dos pruebas y evita duplicados al repetir.
        conexion.execute("DELETE FROM incidencias")

        consulta = """
            INSERT INTO incidencias (
                id, fecha, categoria, prioridad,
                estado, tecnico, horas_resolucion
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """

        # Ejecuta el INSERT para cada tupla de la lista.
        conexion.executemany(consulta, incidencias)

        # Confirmamos el borrado y las inserciones juntos.
        conexion.commit()
        print(f"Incidencias cargadas: {len(incidencias)}")

        # COUNT(*) cuenta las filas directamente en SQL.
        total = conexion.execute(
            "SELECT COUNT(*) FROM incidencias"
        ).fetchone()[0]

        print(f"Total en la base de datos: {total}")

        # GROUP BY reúne las incidencias del mismo estado.
        cursor = conexion.execute("""
            SELECT estado, COUNT(*)
            FROM incidencias
            GROUP BY estado
            ORDER BY estado
        """)

        for fila in cursor:
            print(fila)

    except Exception:
        # Si falla una inserción, también deshacemos el DELETE.
        conexion.rollback()
        raise

    finally:
        conexion.close()


if __name__ == "__main__":
    base = Path(__file__).resolve().parent

    # Dentro del contenedor será /app/datos/incidencias_it.xlsx.
    ruta_excel = base / "datos" / "incidencias_it.xlsx"

    # Usamos la base persistente del NAS indicada en el compose.
    ruta_db = Path(os.environ["DATABASE_PATH"])

    incidencias = carga_excel(ruta_excel)
    crear_incidencias(ruta_db, incidencias)