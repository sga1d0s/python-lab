import os
import sqlite3
from pathlib import Path


def informe_incidencias(ruta_db):
    # Abrimos en modo de solo lectura.
    # Si la base no existe, falla en vez de crear una vacía.
    conexion = sqlite3.connect(
        f"{ruta_db.as_uri()}?mode=ro",
        uri=True,
    )

    try:
        print("--- Top 3 categorías ---")

        # Agrupamos por categoría y contamos sus incidencias.
        # DESC coloca primero las cantidades mayores.
        # LIMIT 3 devuelve únicamente los tres primeros grupos.
        cursor = conexion.execute("""
            SELECT categoria, COUNT(*) AS cantidad
            FROM incidencias
            GROUP BY categoria
            ORDER BY cantidad DESC, categoria
            LIMIT 3
        """)

        for fila in cursor:
            print(fila)

        print("\n--- Media de horas (cerradas) ---")

        # Filtramos las cerradas antes de calcular la media.
        # AVG ignora los valores NULL.
        # ROUND redondea el resultado a dos decimales.
        resultado = conexion.execute("""
            SELECT ROUND(AVG(horas_resolucion), 2)
            FROM incidencias
            WHERE estado = ?
        """, ("Cerrada",)).fetchone()

        # fetchone() devuelve una fila; [0] obtiene su primera columna.
        media = resultado[0]

        if media is None:
            print("No hay horas de resolución registradas.")
        else:
            print(f"{media:.2f}")

        print("\n--- Por técnico ---")

        # Contamos las cerradas de cada técnico y sumamos sus horas.
        # Todos los cálculos los realiza SQL.
        cursor = conexion.execute("""
            SELECT
                tecnico,
                COUNT(*) AS cerradas,
                ROUND(SUM(horas_resolucion), 2) AS horas
            FROM incidencias
            WHERE estado = ?
            GROUP BY tecnico
            ORDER BY horas DESC, tecnico
        """, ("Cerrada",))

        # El bucle solo muestra resultados: no calcula los totales.
        for fila in cursor:
            print(fila)

    finally:
        conexion.close()


if __name__ == "__main__":
    # Usamos la misma base persistente del contenedor.
    ruta_db = Path(os.environ["DATABASE_PATH"]).resolve()

    informe_incidencias(ruta_db)