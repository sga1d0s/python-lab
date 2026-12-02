import re
from pathlib import Path

# Reutilizamos el patrón de fallos de la kata 2.
# Su bloque principal no se ejecuta al importarlo.
from parsea_auth import PATRON_FALLO


# Segundo patrón: identifica accesos aceptados mediante clave pública.
PATRON_ACEPTADO = re.compile(
    r"Accepted publickey for \S+ from "
    r"(?P<ip>\d{1,3}(?:\.\d{1,3}){3})"
)

# Una IP se considera sospechosa a partir de 15 fallos, inclusive.
UMBRAL = 15


def detecta_fuerza_bruta(ruta, umbral=UMBRAL):
    intentos_por_ip = {}

    # Un conjunto guarda cada IP aceptada una sola vez.
    ips_aceptadas = set()

    with ruta.open(encoding="utf-8") as fichero:
        for linea in fichero:
            fallo = PATRON_FALLO.search(linea)

            if fallo is not None:
                ip = fallo.group("ip")
                intentos_por_ip[ip] = intentos_por_ip.get(ip, 0) + 1

            aceptado = PATRON_ACEPTADO.search(linea)

            if aceptado is not None:
                ips_aceptadas.add(aceptado.group("ip"))

    sospechosas = {}

    # Conservamos únicamente las IPs que alcanzan el umbral.
    for ip, cantidad in intentos_por_ip.items():
        if cantidad >= umbral:
            sospechosas[ip] = cantidad

    return sospechosas, ips_aceptadas


def genera_informe(sospechosas, ips_aceptadas, umbral):
    # Construimos el informe como una lista de líneas.
    lineas = [
        "INFORME DE SEGURIDAD",
        f"Umbral: {umbral} o más intentos fallidos",
        f"IPs sospechosas: {len(sospechosas)}",
        "",
    ]

    # Mostramos primero las IPs con más intentos fallidos.
    ordenadas = sorted(
        sospechosas,
        key=sospechosas.get,
        reverse=True,
    )

    con_acceso = 0

    for ip in ordenadas:
        # Comprobamos si la misma IP tiene algún acceso aceptado.
        if ip in ips_aceptadas:
            estado = "ALERTA: también tiene Accepted publickey"
            con_acceso += 1
        else:
            estado = "sin acceso aceptado registrado"

        lineas.append(
            f"{ip}: {sospechosas[ip]} intentos — {estado}"
        )

    if not sospechosas:
        lineas.append("Ninguna IP alcanza el umbral.")

    lineas.extend([
        "",
        f"IPs sospechosas con acceso aceptado: {con_acceso}",
    ])

    # Unimos las líneas y añadimos un salto de línea final.
    return "\n".join(lineas) + "\n"


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    origen = base / "datos" / "auth.log"
    destino = base / "informe_seguridad.txt"

    sospechosas, ips_aceptadas = detecta_fuerza_bruta(origen)

    informe = genera_informe(
        sospechosas,
        ips_aceptadas,
        UMBRAL,
    )

    # Guardamos el informe y mostramos el mismo texto en la terminal.
    destino.write_text(informe, encoding="utf-8")
    print(informe, end="")
    print(f"\nInforme guardado en: {destino}")