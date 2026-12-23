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

ESTILOS = {
    "real": ("Real", "#1b1f24", "-"),
    "ultimo_mes": ("Repetir el último mes", "#8a929c", ":"),
    "regresion": ("Regresión (Ridge)", "#c2570c", "--"),
    "arbol": ("Árbol de decisión", "#2436e0", "--"),
}


def dibujar(previsiones, destino: Path) -> None:
    fig, ejes = plt.subplots(2, 3, figsize=(12, 6.2), layout="constrained")
    for eje, (categoria, grupo) in zip(ejes.flat, previsiones.groupby("categoria")):
        etiquetas = grupo["mes"].dt.strftime("%m/%y")
        for columna, (nombre, color, trazo) in ESTILOS.items():
            eje.plot(etiquetas, grupo[columna] / 1000, trazo, color=color, lw=2, label=nombre)
        eje.set_title(categoria, loc="left", fontweight="bold")
        eje.set_ylim(bottom=0)
        eje.spines[["top", "right"]].set_visible(False)
        eje.grid(axis="y", color="#e3e6ea")
    fig.supylabel("Ingresos del mes, en miles")
    fig.legend(
        *ejes.flat[0].get_legend_handles_labels(),
        loc="outside upper center",
        ncols=4,
        frameon=False,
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
