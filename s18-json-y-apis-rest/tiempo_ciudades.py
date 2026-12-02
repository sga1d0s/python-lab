import csv
import time
from pathlib import Path

# Reutilizamos la función de la kata 2.
# Su bloque principal no se ejecuta al importarla.
from tiempo import consulta_tiempo_actual


CIUDADES = [
    {"nombre": "Madrid", "latitud": 40.4168, "longitud": -3.7038},
    {"nombre": "Barcelona", "latitud": 41.3874, "longitud": 2.1686},
    {"nombre": "Bilbao", "latitud": 43.2630, "longitud": -2.9350},
]


def consulta_ciudades(ciudades):
    resultados = []

    for ciudad in ciudades:
        # Dejamos una pausa entre peticiones, salvo antes de la primera.
        if resultados:
            time.sleep(0.5)

        tiempo = consulta_tiempo_actual(
            ciudad["latitud"],
            ciudad["longitud"],
        )

        # Seleccionamos los datos que queremos incluir en el CSV.
        resultados.append({
            "ciudad": ciudad["nombre"],
            "temperatura_c": tiempo["temperature"],
            "viento_kmh": tiempo["windspeed"],
        })

    return resultados


def escribe_csv(resultados, destino):
    # Estos nombres serán la cabecera y el orden de las columnas.
    columnas = ["ciudad", "temperatura_c", "viento_kmh"]

    with destino.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as fichero:
        escritor = csv.DictWriter(
            fichero,
            fieldnames=columnas,
            delimiter=";",
        )

        # Escribimos primero la cabecera y después los diccionarios.
        escritor.writeheader()
        escritor.writerows(resultados)


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    destino = base / "tiempo_ciudades.csv"

    resultados = consulta_ciudades(CIUDADES)
    escribe_csv(resultados, destino)

    print(f"Informe generado en: {destino}")

    for resultado in resultados:
        print(resultado)