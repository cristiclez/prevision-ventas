"""python -m ventas: ejecuta el análisis completo y guarda la figura."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .consultas import MENSUAL, PARTICIPACION, RANKING, consultar
from .datos import generar
from .limpieza import limpiar
from .prevision import comparar

# Colores de la web: fondo oscuro, azul y amarillo.
ESTILO = {
    "figure.facecolor": "#0e1318", "axes.facecolor": "#0e1318", "savefig.facecolor": "#0e1318",
    "text.color": "#f2f5f7", "axes.labelcolor": "#a6b3bd", "axes.edgecolor": "#2d3841",
    "xtick.color": "#a6b3bd", "ytick.color": "#a6b3bd", "grid.color": "#2d3841",
    "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "legend.frameon": False,
}
BLANCO, AZUL, AMARILLO, GRIS = "#f2f5f7", "#93a4ff", "#ffd84a", "#a6b3bd"

TILDES = {"Alimentacion": "Alimentación", "Electronica": "Electrónica"}
ESTILOS = {
    "real": ("Real", BLANCO, "-"),
    "ultimo_mes": ("Repetir el último mes", GRIS, ":"),
    "regresion": ("Regresión (Ridge)", AMARILLO, "-"),
    "arbol": ("Árbol de decisión", AZUL, "--"),
}


def dibujar(previsiones, destino: Path) -> None:
    plt.rcParams.update(ESTILO)
    fig, ejes = plt.subplots(2, 3, figsize=(12, 6.2), layout="constrained")
    for eje, (categoria, grupo) in zip(ejes.flat, previsiones.groupby("categoria")):
        etiquetas = grupo["mes"].dt.strftime("%m/%y")
        for columna, (nombre, color, trazo) in ESTILOS.items():
            eje.plot(etiquetas, grupo[columna] / 1000, trazo, color=color, lw=2, label=nombre)
        eje.set_title(TILDES.get(categoria, categoria))
        eje.set_ylim(bottom=0)
    fig.supylabel("Ingresos del mes, en miles")
    fig.legend(
        *ejes.flat[0].get_legend_handles_labels(),
        loc="outside upper center",
        ncols=4,
    )
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino, dpi=130)
    plt.close(fig)


def main() -> None:
    opciones = argparse.ArgumentParser(description=__doc__)
    opciones.add_argument("--figura", type=Path, default=Path("figuras/prevision.png"))
    destino = opciones.parse_args().figura

    sucio = generar()
    limpio = limpiar(sucio)
    errores, previsiones = comparar(consultar(MENSUAL, limpio))
    print(f"Filas: {len(sucio)} con errores, {len(limpio)} limpias\n")
    print(
        "Peso de cada categoría\n", consultar(PARTICIPACION, limpio).round(1).to_string(index=False)
    )
    print(
        "\nProductos con más ingresos\n", consultar(RANKING, limpio).round(0).to_string(index=False)
    )
    print("\nError medio absoluto, últimos seis meses\n", errores.round(1).to_string())
    dibujar(previsiones, destino)
    print(f"\nFigura guardada en {destino}")


if __name__ == "__main__":
    main()
