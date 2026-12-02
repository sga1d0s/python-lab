import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

from total_mes import convierte_precio


# Traducimos el número del mes que aparece en cada nombre de archivo.
MESES = {
    "01": "Enero",
    "02": "Febrero",
    "03": "Marzo",
    "04": "Abril",
    "05": "Mayo",
    "06": "Junio",
}


def carga_ventas(ruta_csv):
    ventas = []

    with ruta_csv.open(encoding="utf-8-sig", newline="") as fichero:
        lector = csv.DictReader(fichero, delimiter=";")

        for fila in lector:
            # Convertimos los textos del CSV a valores numéricos.
            unidades = int(fila["unidades"])
            precio = convierte_precio(fila["precio_unitario"])

            # Guardamos cada venta con el importe ya calculado.
            ventas.append({
                "fecha": fila["fecha"],
                "producto": fila["producto"],
                "unidades": unidades,
                "precio_unitario": precio,
                "comercial": fila["comercial"],
                "importe": round(unidades * precio, 2),
            })

    return ventas


def escribe_hoja_mes(libro, nombre_hoja, ventas):
    # Añadimos una hoja nueva para este mes.
    hoja = libro.create_sheet(title=nombre_hoja)

    hoja.append([
        "Fecha",
        "Producto",
        "Unidades",
        "Precio unitario (EUR)",
        "Comercial",
        "Importe (EUR)",
    ])

    for celda in hoja[1]:
        celda.font = Font(bold=True)

    for venta in ventas:
        hoja.append([
            venta["fecha"],
            venta["producto"],
            venta["unidades"],
            venta["precio_unitario"],
            venta["comercial"],
            venta["importe"],
        ])

    # Aplicamos dos decimales a precio e importe: columnas D y F.
    for fila in hoja.iter_rows(min_row=2):
        fila[3].number_format = "#,##0.00"
        fila[5].number_format = "#,##0.00"

    # Ajustamos los anchos según el contenido de cada columna.
    anchos = {
        "A": 14,
        "B": 30,
        "C": 12,
        "D": 24,
        "E": 20,
        "F": 20,
    }

    for columna, ancho in anchos.items():
        hoja.column_dimensions[columna].width = ancho


def escribe_totales(libro, totales):
    hoja = libro.create_sheet(title="Totales")
    hoja.append(["Mes", "Total facturado (EUR)"])

    for celda in hoja[1]:
        celda.font = Font(bold=True)

    for mes, importe in totales.items():
        hoja.append([mes, round(importe, 2)])

    # Añadimos el total de los seis meses.
    hoja.append(["TOTAL", round(sum(totales.values()), 2)])

    # Destacamos la última fila en negrita.
    for celda in hoja[hoja.max_row]:
        celda.font = Font(bold=True)

    for fila in hoja.iter_rows(min_row=2, min_col=2, max_col=2):
        fila[0].number_format = "#,##0.00"

    hoja.column_dimensions["A"].width = 18
    hoja.column_dimensions["B"].width = 25


def consolida(carpeta_datos, destino):
    # sorted mantiene el orden de enero a junio gracias a 01, 02...
    rutas = sorted(carpeta_datos.glob("ventas_2026_*.csv"))

    # Comprobamos que estén exactamente los seis meses esperados.
    nombres_esperados = {
        f"ventas_2026_{mes}.csv" for mes in MESES
    }
    nombres_encontrados = {ruta.name for ruta in rutas}

    if nombres_encontrados != nombres_esperados:
        raise ValueError(
            "Se necesitan los seis CSV de enero a junio de 2026."
        )

    libro = Workbook()

    # Quitamos la hoja vacía inicial antes de crear las nuestras.
    libro.remove(libro.active)

    totales = {}

    for ruta in rutas:
        # Por ejemplo: "ventas_2026_01" -> "01" -> "Enero".
        numero_mes = ruta.stem.split("_")[-1]
        nombre_mes = MESES[numero_mes]

        ventas = carga_ventas(ruta)
        escribe_hoja_mes(libro, nombre_mes, ventas)

        totales[nombre_mes] = sum(
            venta["importe"] for venta in ventas
        )

    escribe_totales(libro, totales)

    destino.parent.mkdir(parents=True, exist_ok=True)
    libro.save(destino)

    print(f"Excel consolidado generado en: {destino}")
    print(f"Hojas: {libro.sheetnames}")
    print(f"Total semestre: {sum(totales.values()):.2f} EUR")

    libro.close()


if __name__ == "__main__":
    base = Path(__file__).resolve().parent

    carpeta_datos = base / "datos"
    destino = base / "salida" / "ventas_consolidadas.xlsx"

    consolida(carpeta_datos, destino)

# Ejecutar cada lunes a las 07:00:
# 0 7 * * 1 /Users/sgaldos/PROJECTS/python-lab/.venv/bin/python /Users/sgaldos/PROJECTS/python-lab/s16-automatizar-csv-excel-y-tareas-programadas/consolidador.py >> /Users/sgaldos/PROJECTS/python-lab/s16-automatizar-csv-excel-y-tareas-programadas/consolidador.log 2>&1