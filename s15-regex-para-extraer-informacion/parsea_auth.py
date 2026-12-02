import re
from pathlib import Path


# Compilamos el patrón una sola vez, fuera del recorrido del archivo.
PATRON_FALLO = re.compile(
    r"Failed password for "
    r"(?:invalid user )?"
    r"(?P<usuario>\S+) from "
    r"(?P<ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"
)


def analiza_auth(ruta):
    # Cada diccionario guarda un elemento y su número de intentos.
    intentos_por_ip = {}
    intentos_por_usuario = {}

    # Leemos línea a línea sin cargar todo el archivo en memoria.
    with ruta.open(encoding="utf-8") as fichero:
        for linea in fichero:
            coincidencia = PATRON_FALLO.search(linea)

            # search devuelve None cuando la línea no encaja.
            # Ignoramos esas líneas y seguimos con la siguiente.
            if coincidencia is None:
                continue

            # Recuperamos los valores mediante los nombres de los grupos.
            ip = coincidencia.group("ip")
            usuario = coincidencia.group("usuario")

            # Sumamos un intento a cada contador.
            intentos_por_ip[ip] = intentos_por_ip.get(ip, 0) + 1
            intentos_por_usuario[usuario] = (
                intentos_por_usuario.get(usuario, 0) + 1
            )

    # Devolvemos los dos diccionarios para poder reutilizarlos.
    return intentos_por_ip, intentos_por_usuario


if __name__ == "__main__":
    ruta = Path(__file__).resolve().parent / "datos" / "auth.log"

    # Desempaquetamos los dos resultados de la función.
    por_ip, por_usuario = analiza_auth(ruta)

    # Ordenamos las claves según su contador, de mayor a menor.
    # [:5] selecciona únicamente los cinco primeros elementos.
    top_ips = sorted(por_ip, key=por_ip.get, reverse=True)[:5]
    top_usuarios = sorted(
        por_usuario,
        key=por_usuario.get,
        reverse=True,
    )[:5]

    print("Top 5 IPs con más intentos fallidos:")
    for ip in top_ips:
        print(f"  {ip}: {por_ip[ip]} intentos")

    print("\nTop 5 usuarios más probados:")
    for usuario in top_usuarios:
        print(f"  {usuario}: {por_usuario[usuario]} intentos")