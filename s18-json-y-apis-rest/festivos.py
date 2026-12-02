import requests


def consulta_festivos(pais="ES"):
    # El código del país forma parte de la ruta de la API.
    url = f"https://date.nager.at/api/v3/NextPublicHolidays/{pais}"

    respuesta = requests.get(url, timeout=10)

    # Mostramos el estado antes de procesar el contenido.
    print(f"Código de estado: {respuesta.status_code}")

    # Solo leemos el JSON cuando recibimos el código esperado.
    if respuesta.status_code != 200:
        print("No se han podido obtener los festivos.")
        return []

    # En esta API, el JSON contiene una lista de diccionarios.
    return respuesta.json()


if __name__ == "__main__":
    festivos = consulta_festivos("ES")

    # [:3] selecciona los tres primeros elementos de la lista.
    for festivo in festivos[:3]:
        fecha = festivo["date"]
        nombre = festivo["localName"]

        # "global" es un booleano: indica si es de ámbito nacional.
        if festivo["global"]:
            ambito = "nacional"
        else:
            ambito = "autonómico/local"

        print(f"{fecha} - {nombre} ({ambito})")