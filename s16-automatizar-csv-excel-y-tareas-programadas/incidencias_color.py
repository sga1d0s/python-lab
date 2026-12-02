from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill


def resume_incidencias(origen, destino):
    # Abrimos el libro existente, conservando sus hojas.
    libro = load_workbook(origen)
    hoja = libro["incidencias"]

    conteo = {}

    # Empezamos en la fila 2 para saltarnos la cabecera.
    # values_only=True devuelve valores, no objetos Cell.
    for fila in hoja.iter_rows(min_row=2, values_only=True):
        # La categoría ocupa la tercera columna: índice 2.
        categoria = fila[2]

        # Ignoramos filas que no tengan categoría.
        if categoria is None:
            continue

        conteo[categoria] = conteo.get(categoria, 0) + 1

    nombre_resumen = "Resumen categorías"

    # Si ya existe el resumen, lo sustituimos para no duplicarlo.
    if nombre_resumen in libro.sheetnames:
        libro.remove(libro[nombre_resumen])

    resumen = libro.create_sheet(title=nombre_resumen)
    resumen.append(["Categoría", "Número de incidencias"])

    # Definimos el fondo azul y el texto blanco en negrita.
    fondo = PatternFill(
        start_color="4472C4",
        end_color="4472C4",
        fill_type="solid",
    )
    fuente = Font(bold=True, color="FFFFFF")

    # Aplicamos ambos estilos a las celdas de la cabecera.
    for celda in resumen[1]:
        celda.fill = fondo
        celda.font = fuente

    # Escribimos las categorías ordenadas alfabéticamente.
    for categoria, cantidad in sorted(conteo.items()):
        resumen.append([categoria, cantidad])

    resumen.column_dimensions["A"].width = 22
    resumen.column_dimensions["B"].width = 26

    destino.parent.mkdir(parents=True, exist_ok=True)

    # Guardamos el libro completo, incluida la nueva hoja.
    # Usamos otra ruta para conservar el archivo original.
    libro.save(destino)
    libro.close()

    return conteo


if __name__ == "__main__":
    base = Path(__file__).resolve().parent

    origen = base / "datos" / "incidencias_it.xlsx"
    destino = base / "salida" / "incidencias_resumen.xlsx"

    conteo = resume_incidencias(origen, destino)

    print("Incidencias por categoría:")
    for categoria, cantidad in sorted(conteo.items()):
        print(f"  {categoria}: {cantidad}")

    print(f"\nTotal incidencias: {sum(conteo.values())}")
    print(f"Excel generado en: {destino}")