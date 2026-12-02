import json


# Es texto JSON, todavía no es una lista de Python.
# Dentro del JSON los booleanos se escriben true y false.
TEXTO_JSON = """
[
    {"hostname": "srv-web01", "ram_gb": 16, "so": "Ubuntu 22.04", "activo": true},
    {"hostname": "srv-db01", "ram_gb": 64, "so": "Debian 12", "activo": true},
    {"hostname": "srv-backup", "ram_gb": 8, "so": "Ubuntu 20.04", "activo": false}
]
"""


def resume_inventario(servidores):
    activos = 0
    ram_total = 0

    # Cada servidor es un diccionario dentro de la lista.
    for servidor in servidores:
        ram_total += servidor["ram_gb"]

        # El valor ya es un booleano: True o False.
        if servidor["activo"]:
            activos += 1

    return {
        "total_servidores": len(servidores),
        "servidores_activos": activos,
        "ram_total_gb": ram_total,
    }


if __name__ == "__main__":
    # loads convierte texto JSON en estructuras de Python.
    servidores = json.loads(TEXTO_JSON)

    # Comprobamos el tipo de la colección y de su primer elemento.
    print(type(servidores))
    print(type(servidores[0]))

    resumen = resume_inventario(servidores)

    print(f"Servidores en el inventario: {resumen['total_servidores']}")
    print(f"Servidores activos: {resumen['servidores_activos']}")
    print(f"RAM total: {resumen['ram_total_gb']} GB")

    # dumps hace el camino contrario: de Python a texto JSON.
    # indent=2 añade sangría para facilitar la lectura.
    # ensure_ascii=False conserva las tildes y otros caracteres.
    texto_resumen = json.dumps(
        resumen,
        indent=2,
        ensure_ascii=False,
    )

    print(texto_resumen)