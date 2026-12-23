# GeneticAlgo_v1

Diez ejemplos básicos de algoritmos genéticos en Python: cinco con genes 0/1 y cinco con otros tipos de genes. Se pueden ejecutar desde una ventana o desde la consola.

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

1. Elige el grupo con el interruptor de arriba: «Bits 0/1» o «Pesos». Puedes hacer clic en un lado o arrastrarlo.
2. Pasa el cursor por un ejemplo: el botón se pone azul y aparece su explicación.
3. Haz clic en el botón para entrar.
4. En la segunda pantalla, pulsa «Iniciar» para ver las iteraciones y la gráfica. Los ejemplos de «Pesos» muestran además la mejor solución encontrada, y el mapa, las 8 reinas y el viajante la dibujan junto a la gráfica.

La ventana muestra las iteraciones poco a poco para poder seguirlas; el algoritmo tarda mucho menos.

Desde la consola, con el número del ejemplo (sin número se ejecuta el 1):

```bash
.venv/bin/python main.py 3
```

La consola muestra además el detalle de la solución encontrada y, al terminar, la gráfica.

## Tests

Con `pytest`. La primera vez hay que instalar las librerías de los tests:

```bash
.venv/bin/python -m pip install -r requirements-dev.txt
```

Ejecutarlos y abrir el informe en el navegador:

```bash
.venv/bin/python run_tests.py
```

El informe queda en `reports/informe_tests.html`: un solo fichero con el resultado, la descripción y la duración de cada test. Para ejecutar solo algunos: `run_tests.py -k mochila`. Con `python -m pytest` se genera el mismo informe sin abrirlo.

| Fichero | Qué comprueba |
|---|---|
| `tests/test_operators.py` | Selección, cruce, mutación, élite y puntuación |
| `tests/test_costs.py` | El cálculo del coste de cada ejemplo, con casos de resultado conocido |
| `tests/test_examples.py` | Los diez ejemplos completos y la calidad de su resultado |
| `tests/test_log.py` | Contenido del log, límite de 10 ficheros y cambio de día |
| `tests/test_gui.py` | Las dos pantallas, sin mostrarlas |

## Ficheros de log

Tanto la ventana como la consola guardan lo que ocurre en la carpeta `Logs`, en un fichero por día: `GeneticAlgo_AAAAMMDD.log`. Se conservan los 10 más recientes y los anteriores se borran solos.

Se anota el ejemplo seleccionado y, de cada ejecución: los parámetros, el valor inicial y el final, la generación en la que se alcanzó, la evolución cada 50 generaciones, la solución encontrada y el tiempo de cálculo. También se anotan las cancelaciones y los errores.

En la aplicación instalada desde el DMG, la carpeta es `~/Library/Logs/AlgoritmosGeneticos`.

## Ejemplos

### Bits 0/1

| Número | Ejemplo | Qué busca | Cada gen indica |
|---|---|---|---|
| 1 | Secuencia objetivo | Igualar una secuencia de 75 bits ya conocida | Un bit de la secuencia |
| 2 | Mochila | El mayor valor sin pasarse de peso | Si un objeto se mete |
| 3 | Reparto equilibrado | Dos grupos de números con sumas parecidas | En qué grupo va un número |
| 4 | Máximo de una función | El punto más alto de x · sen(10πx) + 2 | Un bit del valor de x |
| 5 | Cobertura mínima | Cubrir todas las zonas con pocas antenas | Si se instala una antena |

### Pesos

| Número | Ejemplo | Qué busca | Cada gen indica |
|---|---|---|---|
| 6 | Adivinar una frase | Llegar a «HOLA MUNDO» desde letras al azar | Una letra o un espacio |
| 7 | Colorear un mapa | Que dos comunidades vecinas no compartan color | El color de una comunidad |
| 8 | 8 reinas | Colocar 8 reinas sin que se ataquen | La fila de la reina de cada columna |
| 9 | Función de Rastrigin | El punto más bajo de una superficie llena de hoyos | Una coordenada decimal |
| 10 | Viajante (TSP) | La ruta más corta que visita 20 ciudades | Qué ciudad se visita en cada momento |

En los ejemplos 3 y 5 a 10 se busca el valor más bajo, así que la línea de la gráfica baja.

## Cómo funciona

Todos los ejemplos parten de individuos al azar y los hacen evolucionar durante 200 generaciones. El número de individuos y de genes cambia según el ejemplo; en los dos primeros son 500 individuos de 75 genes.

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
- **Mutación:** algunos genes cambian al azar. En los ejemplos 1 y 2, cada gen tiene una probabilidad del 0,2 %; en los demás cambia de media un gen por hijo.
- **Viajante:** usa un cruce y una mutación propios, que nunca repiten ni olvidan una ciudad. Muta uno de cada cinco hijos, invirtiendo un tramo de la ruta.
- **Elitismo:** en los ejemplos 2 a 10, los 2 mejores individuos pasan sin cambios a la siguiente generación.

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

Los ejemplos con genes 0/1 están en `examples.py` y los demás en `examples_values.py`. El algoritmo común es la función `evolve`, en `evolution.py`.

1. Escribe una función que calcule el coste de cada individuo; cuanto más bajo, mejor.
2. Escribe una función `run_...` que llame a `evolve` con ese coste. Si los genes no son bits, pásale también cómo crear, cruzar y mutar los individuos.
3. Añade el ejemplo a `EXAMPLES` (genes 0/1) o a `VALUE_EXAMPLES` (los demás). Aparecerá solo en la ventana y en la consola.

Para dibujar la solución, escribe una función en `drawings.py` y ponla como último dato del ejemplo.
En la llamada a `evolve`, el parámetro `describe` da el texto de la solución y `solution` los datos para dibujarla.

## Generar la aplicación para Mac (DMG)

### A mano

```bash
./build_dmg.sh v1.0.0
```

Crea `dist/AlgoritmosGeneticos-v1.0.0.dmg`. Si no indicas versión, usa el tag del commit actual o, si no tiene, `dev`. Necesita Python 3.14 con Tkinter.

### Automáticamente, con un tag

```bash
git tag v1.0.0
git push origin v1.0.0
```

Al subir el tag, GitHub genera el DMG y lo publica en la sección «Releases» con el tag como sufijo. El progreso se ve en la pestaña «Actions».

### Instalar

Abre el DMG y arrastra la aplicación a «Applications». Necesita macOS 14 o posterior y un procesador Apple Silicon (M1 o posterior).

La aplicación no está firmada con una cuenta de desarrollador de Apple, así que macOS la bloquea la primera vez que se abre tras descargarla. Para permitirla: Ajustes del Sistema → Privacidad y seguridad → «Abrir igualmente».

## Diagramas

Describen el ejemplo 1:

- [Flujo general](doc/01_flujo_general.pdf)
- [Operadores genéticos](doc/02_operadores_geneticos.pdf)
