import re
from pathlib import Path


# Un único patrón captura todos los campos pedidos.
# Los textos contiguos se unen para formar la expresión completa.
PATRON_APACHE = re.compile(
    r'^(?P<ip>\d{1,3}(?:\.\d{1,3}){3}) - - '
    r'\[\d{2}/[A-Za-z]{3}/\d{4}:'
    r'(?P<hora>\d{2}):\d{2}:\d{2} [+-]\d{4}\] '
    r'"(?P<metodo>\S+) (?P<ruta>\S+) HTTP/[\d.]+" '
    r'(?P<estado>\d{3}) (?P<tamano>\d+|-)$'
)


def franja_horaria(hora):
    # Clasificamos la hora usando los intervalos del ejercicio.
    if hora < 6:
        return "madrugada (00-05)"
    if hora < 12:
        return "mañana (06-11)"
    if hora < 20:
        return "tarde (12-19)"
    return "noche (20-23)"


def analiza_apache(ruta):
    por_ip = {}
    por_estado = {}

    # Inicializamos las cuatro franjas para mostrar también las de cero.
    por_franja = {
        "madrugada (00-05)": 0,
        "mañana (06-11)": 0,
        "tarde (12-19)": 0,
        "noche (20-23)": 0,
    }

    descartadas = 0

    with ruta.open(encoding="utf-8") as fichero:
        for linea in fichero:
            # Quitamos el salto de línea antes de aplicar el patrón.
            coincidencia = PATRON_APACHE.search(linea.strip())

            if coincidencia is None:
                descartadas += 1
                continue

            # groupdict() devuelve todos los grupos con sus nombres.
            datos = coincidencia.groupdict()

            ip = datos["ip"]
            hora = int(datos["hora"])
            estado = datos["estado"]

            # Método, ruta y tamaño también quedan extraídos en datos.
            # El tamaño "-" significa que no se indica un valor.
            # Para este informe solo necesitamos IP, hora y estado.

            por_ip[ip] = por_ip.get(ip, 0) + 1
            por_estado[estado] = por_estado.get(estado, 0) + 1

            franja = franja_horaria(hora)
            por_franja[franja] += 1

    return por_ip, por_estado, por_franja, descartadas


if __name__ == "__main__":
    ruta = Path(__file__).resolve().parent / "datos" / "access_apache.log"

    por_ip, por_estado, por_franja, descartadas = analiza_apache(ruta)

    # Ordenamos por número de peticiones y seleccionamos las cinco primeras.
    top_ips = sorted(por_ip, key=por_ip.get, reverse=True)[:5]

    print("Top 5 IPs con más peticiones:")
    for ip in top_ips:
        print(f"  {ip}: {por_ip[ip]} peticiones")

    print("\nPeticiones por código de estado:")
    for estado in sorted(por_estado):
        print(f"  {estado}: {por_estado[estado]}")

    print("\nPeticiones por franja horaria:")
    for franja, cantidad in por_franja.items():
        print(f"  {franja}: {cantidad}")

    # Permite detectar si el patrón está dejando líneas sin analizar.
    print(f"\nLíneas no reconocidas: {descartadas}")