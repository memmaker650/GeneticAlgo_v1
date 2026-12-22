# GeneticAlgo_v1

Ejemplos básicos de algoritmos genéticos en Python, con genes 0/1. Se pueden ejecutar desde una ventana o desde la consola.

## Instalación

Probado con Python 3.14. Desde la carpeta del repositorio:

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Uso

Con interfaz gráfica (Tkinter):

```bash
.venv/bin/python gui.py
```

1. En la primera pantalla, pasa el cursor por un ejemplo: el botón se pone azul y aparece su explicación.
2. Haz clic en el botón para entrar.
3. En la segunda pantalla, pulsa «Iniciar» para ver las iteraciones y la gráfica en directo.

Desde la consola, con el número del ejemplo (sin número se ejecuta el 1):

```bash
.venv/bin/python main.py 3
```

La consola muestra además el detalle de la solución encontrada y, al terminar, la gráfica.

## Ejemplos

| Número | Ejemplo | Qué busca | Cada gen indica |
|---|---|---|---|
| 1 | Secuencia objetivo | Igualar una secuencia de 75 bits ya conocida | Un bit de la secuencia |
| 2 | Mochila | El mayor valor sin pasarse de peso | Si un objeto se mete |
| 3 | Reparto equilibrado | Dos grupos de números con sumas parecidas | En qué grupo va un número |
| 4 | Máximo de una función | El punto más alto de x · sen(10πx) + 2 | Un bit del valor de x |
| 5 | Cobertura mínima | Cubrir todas las zonas con pocas antenas | Si se instala una antena |

En los ejemplos 3 y 5 se busca el valor más bajo, así que la línea de la gráfica baja.

## Cómo funciona

Todos los ejemplos parten de individuos al azar y los hacen evolucionar durante 200 generaciones. Usan 500 individuos de 75 genes, salvo el 4, que usa 50 individuos de 22 genes.

```mermaid
flowchart TD
    A[Crear el problema y la población inicial] --> B[Evaluar]
    B --> C[Selección por torneo]
    C --> D[Cruce]
    D --> E[Mutación]
    E --> F[Evaluar y guardar la mejor puntuación]
    F -->|Quedan generaciones| C
    F -->|200 generaciones| G[Mostrar resultado y gráfica]
```

- **Torneo:** se eligen dos individuos al azar y el de mejor puntuación será padre.
- **Cruce:** se cortan los dos padres por un punto al azar y se combinan en dos hijos.
- **Mutación:** cada gen puede invertirse con una probabilidad pequeña: un 0,2 % en los ejemplos 1 y 2, y de media un gen por hijo en los demás.
- **Elitismo:** en los ejemplos 2 a 5, los 2 mejores individuos pasan sin cambios a la siguiente generación.

## Diferencias entre los ejemplos 1 y 2

| | 1: Secuencia objetivo | 2: Mochila |
|---|---|---|
| Objetivo | Igualar una secuencia de 75 bits ya conocida | Llenar una mochila con el mayor valor posible |
| Puntuación | Porcentaje de genes iguales al objetivo | Valor de los objetos elegidos |
| ¿Conoce la solución? | Sí | No |
| Mejor individuo | Puede perderse entre generaciones | Los 2 mejores pasan sin cambios (elitismo) |
| Resultado final | El mejor de la última generación | El mejor de toda la ejecución |

### La mochila

Hay 75 objetos con peso y valor al azar, y la mochila admite la mitad del peso total. Cada gen indica si un objeto se mete (1) o no (0). Las combinaciones que se pasan de peso reciben una puntuación negativa.

En 8 pruebas, el resultado estuvo entre el 98,9 % y el 100 % del óptimo exacto, y lo alcanzó en 2 de ellas. El algoritmo encuentra soluciones muy buenas, pero no garantiza la mejor.

## Añadir otro ejemplo

En `examples.py`:

1. Escribe una función que calcule el coste de cada individuo; cuanto más bajo, mejor.
2. Escribe una función `run_...` que llame a `evolve` con ese coste.
3. Añade el ejemplo a `EXAMPLES`. Aparecerá solo en la ventana y en la consola.

## Diagramas

Describen el ejemplo 1:

- [Flujo general](doc/01_flujo_general.pdf)
- [Operadores genéticos](doc/02_operadores_geneticos.pdf)
