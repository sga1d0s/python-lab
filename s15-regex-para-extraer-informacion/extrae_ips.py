# re es el módulo de expresiones regulares de Python.
import re


def extrae_ips(texto):
    # r indica una cadena cruda: conserva las barras del patrón.
    #
    # \d{1,3} representa entre uno y tres dígitos.
    # \. representa un punto literal.
    #
    # Repetimos esos elementos para reconocer los cuatro octetos.
    patron = r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}"

    # findall busca todas las coincidencias dentro del texto
    # y devuelve una lista con ellas.
    return re.findall(patron, texto)


if __name__ == "__main__":
    # Los textos contiguos entre paréntesis se unen automáticamente.
    linea = (
        "Jun 14 00:08:00 srv-web01 sshd[28504]: "
        "Failed password for invalid user postgres "
        "from 165.71.109.230 port 49560 ssh2"
    )

    ips = extrae_ips(linea)
    print(ips)