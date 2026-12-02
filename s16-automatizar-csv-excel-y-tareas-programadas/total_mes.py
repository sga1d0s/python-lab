import csv
from pathlib import Path


def convierte_precio(texto):
    # float() necesita un punto como separador decimal.
    # Por ejemplo: "129,00" -> "129.00" -> 129.0.
    return float(texto.replace(",", "."))


def calcula_total_mes(ruta):
    total = 0.0
    lineas = 0

    # newline="" permite que csv gestione los saltos de línea.
    # utf-8-sig también admite archivos UTF-8 que lleven una marca BOM.
    with ruta.open(encoding="utf-8-sig", newline="") as fichero:
        # El CSV usa punto y coma como separador de columnas.
        lector = csv.reader(fichero, delimiter=";")

        # La primera fila contiene nombres de columnas, no una venta.
        cabecera = next(lector)
        print(f"Columnas: {cabecera}")

        for fila in lector:
            # Ignoramos posibles líneas completamente vacías.
            if not fila:
                continue

            # Cada fila es una lista:
            # 0: fecha, 1: producto, 2: unidades,
            # 3: precio_unitario, 4: comercial.
            unidades = int(fila[2])
            precio = convierte_precio(fila[3])

            # Calculamos el importe de esta venta y lo acumulamos.
            importe = unidades * precio
            total += importe
            lineas += 1

    return total, lineas


if __name__ == "__main__":
    base = Path(__file__).resolve().parent

    # Tus CSV están directamente en datos/, sin subcarpeta ventas/.
    ruta = base / "datos" / "ventas_2026_01.csv"

    total, lineas = calcula_total_mes(ruta)

    print(f"Líneas procesadas: {lineas}")

    # .2f muestra siempre dos cifras decimales.
    print(f"Total facturado en enero: {total:.2f} EUR")