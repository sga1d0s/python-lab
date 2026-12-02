import os

import requests


def consulta():
    # Leemos el token del entorno, sin escribirlo en el código.
    token = os.environ.get("API_TOKEN", "").strip()

    # Terminamos antes de hacer la petición si falta el token.
    if not token:
        print("Falta API_TOKEN. Define la variable de entorno.")
        return

    # Por defecto consultamos los festivos.
    # Podemos cambiar la URL desde el entorno para probar errores.
    url = os.environ.get(
        "API_URL",
        "https://date.nager.at/api/v3/NextPublicHolidays/ES",
    )

    cabeceras = {
        "Authorization": f"Bearer {token}",
    }

    try:
        respuesta = requests.get(
            url,
            headers=cabeceras,
            timeout=10,
        )
    except requests.exceptions.Timeout:
        print("Tiempo de espera agotado.")
        return
    except requests.exceptions.ConnectionError:
        print("Error de red: no se pudo conectar con el servicio.")
        return
    except requests.exceptions.RequestException:
        print("No se pudo completar la petición.")
        return

    print(f"Código de estado: {respuesta.status_code}")

    # Aquí hubo respuesta del servidor: no es un fallo de conexión.
    if respuesta.status_code == 401:
        print("No autorizado: falta un token válido.")
        return

    if respuesta.status_code != 200:
        print(f"Error HTTP: {respuesta.status_code}")
        return

    try:
        datos = respuesta.json()
    except requests.exceptions.JSONDecodeError:
        print("La respuesta no contiene JSON válido.")
        return

    # La API de festivos devuelve una lista.
    if isinstance(datos, list):
        for festivo in datos[:3]:
            ambito = (
                "nacional" if festivo["global"]
                else "autonómico/local"
            )
            print(
                f"{festivo['date']} - "
                f"{festivo['localName']} ({ambito})"
            )
    else:
        # Las pruebas de autenticación pueden devolver un diccionario.
        print("Consulta completada; JSON recibido correctamente.")


if __name__ == "__main__":
    consulta()


# Una variable de entorno mantiene el token fuera del código:
# evita incluirlo accidentalmente al entregar el script o subirlo a Git
# y permite cambiarlo sin modificar el programa.
# No lo cifra ni lo protege por sí sola; tampoco debemos imprimirlo.