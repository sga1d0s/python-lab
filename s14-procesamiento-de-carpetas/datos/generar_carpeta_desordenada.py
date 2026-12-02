"""Genera una carpeta 'descargas_desordenadas/' con ~120 ficheros mezclados.

Es el material de la práctica del organizador automático (S15). Cada alumno
la genera en su equipo:  python generar_carpeta_desordenada.py
"""

import random
from pathlib import Path

random.seed(7)

DESTINO = Path(__file__).parent / "descargas_desordenadas"

NOMBRES = ["informe", "factura", "foto_vacaciones", "captura", "manual", "backup",
           "presupuesto", "cancion", "video_tutorial", "instalador", "notas", "logo"]
EXTENSIONES = [".pdf", ".pdf", ".docx", ".xlsx", ".jpg", ".jpg", ".png", ".mp3",
               ".mp4", ".zip", ".txt", ".exe", ".iso", ".csv"]


def main():
    DESTINO.mkdir(exist_ok=True)
    for _ in range(120):
        nombre = f"{random.choice(NOMBRES)}_{random.randint(1, 999):03d}{random.choice(EXTENSIONES)}"
        ruta = DESTINO / nombre
        # Contenido de relleno de tamaño variable (1 KB – 2 MB)
        ruta.write_bytes(b"X" * random.randint(1_000, 2_000_000))
    print(f"{len(list(DESTINO.iterdir()))} ficheros en {DESTINO}")


if __name__ == "__main__":
    main()
