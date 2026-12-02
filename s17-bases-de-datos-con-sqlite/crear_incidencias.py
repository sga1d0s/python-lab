import os
import sqlite3
from pathlib import Path

# La variable del compose indica dónde está la base en el contenedor.
ruta_db = Path(os.environ["DATABASE_PATH"])


def crear_incidencias(ruta_db):
    # Abre la base de datos o crea el archivo si todavía no existe.
    conexion = sqlite3.connect(ruta_db)

    try:
        # IF NOT EXISTS evita intentar crear de nuevo una tabla existente.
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
        print("Tabla creada")

        # None se guardará como NULL en SQLite.
        # La incidencia abierta todavía no tiene horas de resolución.
        incidencias = [
            (
                "INC-9001",
                "2026-07-01",
                "Redes",
                "Alta",
                "Abierta",
                "ana.lopez",
                None,
            ),
            (
                "INC-9002",
                "2026-07-02",
                "Hardware",
                "Baja",
                "Cerrada",
                "borja.perez",
                1.5,
            ),
        ]

        # Los signos ? son parámetros: los valores se pasan aparte.
        # No construimos la consulta concatenando los datos.
        consulta = """
            INSERT INTO incidencias (
                id, fecha, categoria, prioridad,
                estado, tecnico, horas_resolucion
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """

        for incidencia in incidencias:
            conexion.execute(consulta, incidencia)

        # Confirmamos los cambios para que queden guardados.
        conexion.commit()
        print(f"Insertadas {len(incidencias)} incidencias")

        # Consultamos los datos para comprobar la inserción.
        cursor = conexion.execute("""
            SELECT id, categoria, estado, horas_resolucion
            FROM incidencias
            ORDER BY id
        """)

        for fila in cursor:
            print(fila)

    except Exception:
        # Si falla la operación, deshacemos los cambios pendientes.
        conexion.rollback()
        raise

    finally:
        # Cerramos la conexión tanto si funciona como si ocurre un error.
        conexion.close()


if __name__ == "__main__":
    crear_incidencias(ruta_db)