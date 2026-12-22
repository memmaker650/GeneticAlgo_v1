# GeneticAlgo_v1

Algoritmo genético en Python con dos modos: el original, que es una demostración, y uno mejorado que resuelve el problema de la mochila.

## Instalación

Probado con Python 3.14. Desde la carpeta del repositorio:

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Uso

```bash
.venv/bin/python main.py 1   # algoritmo original
.venv/bin/python main.py 2   # algoritmo mejorado
```

Con interfaz gráfica (Tkinter):

```bash
.venv/bin/python gui.py
```

La ventana permite elegir el modo, muestra el número de iteraciones y dibuja la gráfica en directo.

En la consola, sin parámetro se ejecuta el modo 1. Al terminar, los dos modos muestran el resultado y una gráfica con el progreso.

## Cómo funciona

Los dos modos parten de 500 individuos al azar, con 75 genes (0 o 1) cada uno, y los hacen evolucionar durante 200 generaciones.

```mermaid
flowchart TD
    A[Crear el problema y la población inicial] --> B[Evaluar]
    B --> C[Selección por torneo]
    C --> D[Cruce]
    D --> E[Mutación: 0,2 % por gen]
    E --> F[Evaluar y guardar la mejor puntuación]
    F -->|Quedan generaciones| C
    F -->|200 generaciones| G[Mostrar resultado y gráfica]
```

- **Torneo:** se eligen dos individuos al azar y el de mejor puntuación será padre.
- **Cruce:** se cortan los dos padres por un punto al azar y se combinan en dos hijos.
- **Mutación:** cada gen puede invertirse con una probabilidad del 0,2 %.

## Diferencias entre los modos

| | Modo 1: original | Modo 2: mejorado |
|---|---|---|
| Objetivo | Igualar una secuencia de 75 bits ya conocida | Llenar una mochila con el mayor valor posible |
| Puntuación | Porcentaje de genes iguales al objetivo | Valor de los objetos elegidos |
| ¿Conoce la solución? | Sí | No |
| Mejor individuo | Puede perderse entre generaciones | Los 2 mejores pasan sin cambios (elitismo) |
| Resultado final | El mejor de la última generación | El mejor de toda la ejecución |

### La mochila del modo 2

Hay 75 objetos con peso y valor al azar, y la mochila admite la mitad del peso total. Cada gen indica si un objeto se mete (1) o no (0). Las combinaciones que se pasan de peso reciben una puntuación negativa.

En 8 pruebas, el resultado estuvo entre el 98,9 % y el 100 % del óptimo exacto, y lo alcanzó en 2 de ellas. El algoritmo encuentra soluciones muy buenas, pero no garantiza la mejor.

## Adaptarlo a otro problema

En `main.py`, cambia estas dos funciones y sus llamadas en `run_improved_algorithm`:

- `create_knapsack_problem`: define los datos del problema.
- `calculate_quality`: puntúa cada solución; cuanto más alta la puntuación, mejor.

## Diagramas

Describen el modo 1:

- [Flujo general](doc/01_flujo_general.pdf)
- [Operadores genéticos](doc/02_operadores_geneticos.pdf)
