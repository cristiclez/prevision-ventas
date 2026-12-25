# Previsión de ventas

**[Pruébalo en mi web](https://cristinagonzalez.vercel.app/proyectos/ventas)**

**¿Se puede prever el mes siguiente mejor que repitiendo el último?**

Proyecto en Python que limpia ventas con errores, las analiza con SQL y compara dos modelos con una regla sencilla. **Los datos son sintéticos** y los errores están puestos a propósito.

![Ventas reales y previstas por categoría](figuras/prevision.png)

## Resultado

Error medio absoluto en los últimos seis meses. Cada mes se prevé solo con datos anteriores.

| Categoría | Repetir el último mes | Regresión (Ridge) | Árbol de decisión | Mejora |
|---|---|---|---|---|
| Deportes | 5.582 | **1.293** | 2.280 | 76,8 % |
| Alimentación | 1.120 | **458** | 1.395 | 59,2 % |
| Electrónica | 32.349 | **15.850** | 24.992 | 51,0 % |
| Ropa | 4.372 | **2.356** | 5.889 | 46,1 % |
| Hogar | 5.920 | **3.281** | 9.189 | 44,6 % |
| Juguetes | 2.691 | **1.958** | 5.443 | 27,2 % |

La regresión gana en las seis categorías. El árbol pierde contra la regla sencilla en cuatro.

## Cómo funciona

| Archivo | Qué hace |
|---|---|
| [`ventas/datos.py`](ventas/datos.py) | Genera dos años de ventas y añade ocho tipos de error |
| [`ventas/limpieza.py`](ventas/limpieza.py) | Corrige nombres, precios, fechas, signos y extremos. Quedan 55.130 filas de 55.667 |
| [`ventas/consultas.py`](ventas/consultas.py) | SQL con DuckDB: ventas por mes, peso de cada categoría y mejores productos |
| [`ventas/prevision.py`](ventas/prevision.py) | Entrena con el pasado, prevé el mes siguiente y compara |
| [`tests/`](tests/) | Comprueba la limpieza, las sumas y las cifras de este README |

## Ejecutar

```bash
pip install -r requirements.txt
python -m ventas
python -m pytest
```

## Límites

- Hay entre 14 y 19 meses para aprender y 14 variables. Por eso la regresión lleva penalización: sin ella, el resultado cambiaba según la versión de la librería.
- Seis meses son pocos para comparar modelos con seguridad.
- Los datos tienen una estacionalidad muy regular, que favorece a la regresión. En una tienda real sería más difícil.

La primera versión era un cuaderno de Jupyter. El paso a módulos de Python se hizo con ayuda de IA.
