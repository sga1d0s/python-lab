import requests


def consulta_tiempo_actual(latitud, longitud):
    url = "https://api.open-meteo.com/v1/forecast"

    # requests construye los parámetros de la URL por nosotros.
    parametros = {
        "latitude": latitud,
        "longitude": longitud,
        "current_weather": True,
    }

    # Hacemos la petición con un tiempo de espera limitado.
    respuesta = requests.get(
        url,
        params=parametros,
        timeout=10,
    )

    print(f"Código de estado: {respuesta.status_code}")

    # Si hay un error HTTP, lanza una excepción antes de leer los datos.
    respuesta.raise_for_status()

    # Convertimos el texto JSON de la respuesta en un diccionario.
    datos = respuesta.json()

    # Devolvemos únicamente el diccionario con el tiempo actual.
    return datos["current_weather"]


if __name__ == "__main__":
    # Coordenadas de Madrid.
    tiempo = consulta_tiempo_actual(40.4168, -3.7038)

    print("Tiempo actual en Madrid:")
    print(f"  Temperatura: {tiempo['temperature']} °C")
    print(f"  Viento: {tiempo['windspeed']} km/h")