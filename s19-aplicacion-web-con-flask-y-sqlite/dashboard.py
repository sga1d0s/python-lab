import os
import sqlite3
from datetime import date
from pathlib import Path

from flask import Flask, redirect, request, url_for
from markupsafe import escape


# Creamos la aplicación web.
app = Flask(__name__)

# Usamos la base indicada por el compose del contenedor.
RUTA_DB = Path(os.environ["DATABASE_PATH"]).resolve()


# Asociamos la URL /estado con esta función.
# Por defecto, la ruta acepta peticiones GET.
@app.route("/estado")
def estado():
    # Abrimos la base existente en modo de solo lectura.
    conexion = sqlite3.connect(
        f"{RUTA_DB.as_uri()}?mode=ro",
        uri=True,
    )

    try:
        # Contamos todas las incidencias.
        total = conexion.execute(
            "SELECT COUNT(*) FROM incidencias"
        ).fetchone()[0]

        # Contamos únicamente las que tienen estado Abierta.
        abiertas = conexion.execute(
            "SELECT COUNT(*) FROM incidencias WHERE estado = ?",
            ("Abierta",),
        ).fetchone()[0]

        # Flask envía este texto como respuesta al navegador.
        return f"Incidencias: {total} (abiertas: {abiertas})\n"

    finally:
        # Cerramos la conexión en cada petición, incluso si falla.
        conexion.close()


@app.route("/buscar")
def buscar():
    # Leemos el parámetro de la URL: /buscar?tecnico=ana.lopez
    # Si no existe, usamos una cadena vacía.
    tecnico = request.args.get("tecnico", "").strip()

    # Devolvemos un mensaje y el estado HTTP 400 si falta el técnico.
    if not tecnico:
        return "Falta el parámetro tecnico.\n", 400

    conexion = sqlite3.connect(
        f"{RUTA_DB.as_uri()}?mode=ro",
        uri=True,
    )

    try:
        # El parámetro ? hace que el nombre se interprete como un dato.
        # Ordenamos por código y seleccionamos las tres primeras.
        cursor = conexion.execute("""
            SELECT id, categoria, estado
            FROM incidencias
            WHERE tecnico = ?
            ORDER BY id
            LIMIT 3
        """, (tecnico,))

        filas = cursor.fetchall()

        # Construimos el listado como texto.
        lineas = [f"Incidencias de {tecnico}:"]

        for fila in filas:
            lineas.append(str(fila))

        if not filas:
            lineas.append("No se encontraron incidencias.")

        texto = "\n".join(lineas)

        # <pre> conserva los saltos de línea.
        # escape evita interpretar los datos como etiquetas HTML.
        return f"<pre>{escape(texto)}</pre>"

    finally:
        conexion.close()


@app.route("/")
def formulario():
    # El navegador envía los campos a /nueva mediante POST.
    # name indica la clave que recibiremos en request.form.
    return """
    <!doctype html>
    <html lang="es">
    <head>
        <meta charset="utf-8">
        <title>Alta de incidencias</title>
    </head>
    <body>
        <h1>Nueva incidencia</h1>

        <form action="/nueva" method="post">
            <p>
                <label for="id">Código:</label>
                <input id="id" name="id" required>
            </p>

            <p>
                <label for="categoria">Categoría:</label>
                <select id="categoria" name="categoria" required>
                    <option value="">Selecciona una categoría</option>
                    <option value="Hardware">Hardware</option>
                    <option value="Software">Software</option>
                    <option value="Red">Red</option>
                    <option value="Accesos">Accesos</option>
                </select>
            </p>

            <p>
                <label for="tecnico">Técnico:</label>
                <input id="tecnico" name="tecnico" required>
            </p>

            <button type="submit">Guardar incidencia</button>
        </form>
    </body>
    </html>
    """


@app.route("/nueva", methods=["POST"])
def nueva():
    # Leemos los campos y quitamos espacios de los extremos.
    codigo = request.form.get("id", "").strip()
    categoria = request.form.get("categoria", "").strip()
    tecnico = request.form.get("tecnico", "").strip()

    # Validamos en el servidor, aunque el HTML tenga required.
    if not codigo or not categoria or not tecnico:
        return "Código, categoría y técnico son obligatorios.\n", 400

    categorias_validas = {"Hardware", "Software", "Red", "Accesos"}

    if categoria not in categorias_validas:
        return f"Categoría no válida: {escape(categoria)}\n", 400

    # mode=rw permite escribir, pero exige que la base ya exista.
    conexion = sqlite3.connect(
        f"{RUTA_DB.as_uri()}?mode=rw",
        uri=True,
    )

    try:
        # El formulario solo pide tres campos.
        # Completamos los obligatorios con la fecha actual,
        # prioridad Media y estado Abierta.
        conexion.execute("""
            INSERT INTO incidencias (
                id, fecha, categoria, prioridad,
                estado, tecnico, horas_resolucion
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            codigo,
            date.today().isoformat(),
            categoria,
            "Media",
            "Abierta",
            tecnico,
            None,
        ))

        conexion.commit()

        # Tras guardar, enviamos al navegador a /estado.
        # 303 indica que debe visitar el destino mediante GET.
        return redirect(url_for("estado"), code=303)

    except sqlite3.IntegrityError as error:
        conexion.rollback()

        # Identificamos el conflicto de clave primaria.
        if error.sqlite_errorname == "SQLITE_CONSTRAINT_PRIMARYKEY":
            return "Ese código ya existe.\n", 400

        return "Los datos incumplen las restricciones de la tabla.\n", 400

    except Exception:
        conexion.rollback()
        raise

    finally:
        # También se ejecuta cuando hacemos return o salta una excepción.
        conexion.close()


# La entrada ana.lopez' OR '1'='1 no devuelve incidencias:
# el parámetro ? trata toda la entrada como un nombre de técnico,
# no como instrucciones SQL.

if __name__ == "__main__":
    # 0.0.0.0 permite recibir peticiones desde fuera del contenedor.
    # Usamos el puerto 5000 que es el que tengo publicado en el docker del NAS.
    app.run(host="0.0.0.0", port=5000)

# Kata 4:
# POST con categoría Pastelería:
# HTTP 400 — Categoría no válida: Pastelería.
#
# POST con código INC-0001 ya existente:
# HTTP 400 — Ese código ya existe.
#
# El desplegable facilita elegir una categoría válida y evita errores
# al escribir. La validación del servidor sigue siendo necesaria porque
# se pueden enviar peticiones directamente, sin usar el formulario.