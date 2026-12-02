import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

# Reutilizamos la conversión de precios de la kata 1.
# Al importar, su bloque principal no se ejecuta.
from total_mes import convierte_precio


def calcula_totales_producto(ruta):
    totales = {}

    with ruta.open(encoding="utf-8-sig", newline="") as fichero:
        # DictReader usa la primera fila como nombres de las columnas.
        # Cada venta será un diccionario, en lugar de una lista.
        lector = csv.DictReader(fichero, delimiter=";")

        for fila in lector:
            producto = fila["producto"]
            unidades = int(fila["unidades"])
            precio = convierte_precio(fila["precio_unitario"])

            importe = unidades * precio

            # Acumulamos el importe de las ventas del mismo producto.
            totales[producto] = totales.get(producto, 0.0) + importe

    return totales


def crea_excel(totales, destino):
    # Workbook crea un libro nuevo con una hoja inicial.
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Totales enero"

    # append añade una fila al final de la hoja.
    hoja.append(["Producto", "Total facturado (EUR)"])

    # hoja[1] contiene las celdas de la primera fila.
    for celda in hoja[1]:
        celda.font = Font(bold=True)

    # Añadimos una fila por producto, ordenados alfabéticamente.
    for producto, importe in sorted(totales.items()):
        hoja.append([producto, round(importe, 2)])

    # Mostramos los importes con dos decimales.
    # Esto cambia su presentación, manteniendo el valor numérico.
    for fila in hoja.iter_rows(min_row=2, min_col=2, max_col=2):
        fila[0].number_format = "#,##0.00"

    # Damos espacio suficiente a los nombres y a la cabecera.
    hoja.column_dimensions["A"].width = 30
    hoja.column_dimensions["B"].width = 25

    # Creamos la carpeta de salida si todavía no existe.
    destino.parent.mkdir(parents=True, exist_ok=True)

    libro.save(destino)
    libro.close()


if __name__ == "__main__":
    base = Path(__file__).resolve().parent

    origen = base / "datos" / "ventas_2026_01.csv"
    destino = base / "salida" / "resumen_enero.xlsx"

    totales = calcula_totales_producto(origen)
    crea_excel(totales, destino)

    print(f"Productos distintos: {len(totales)}")
    print(f"Total facturado: {sum(totales.values()):.2f} EUR")
    print(f"Excel generado en: {destino}")