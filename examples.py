"""Genetic algorithm examples whose genes are 0 or 1."""
from collections import namedtuple

import numpy as np

import main


def evolve(calculate_cost, chromosome_length, population_size,
           on_generation=None):
    """Find the individual with the LOWEST cost, using elitism.

    Returns the best individual and the best cost of each generation.
    on_generation(done, total, best_cost) is called after each generation.
    """
    maximum_generation = 200
    mutation_rate = 1 / chromosome_length  # About one gene per child
    elite_size = 2

    population = main.create_starting_population(population_size,
                                                 chromosome_length)
    # The tournament looks for high scores, so a low cost is a high score
    scores = -calculate_cost(population)
    progress = [-scores.max()]

    for generation in range(maximum_generation):
        elite = main.select_elite(population, scores, elite_size)

        children = []
        while len(children) < population_size - elite_size:
            parent_1 = main.select_individual_by_tournament(population, scores)
            parent_2 = main.select_individual_by_tournament(population, scores)
            children.extend(main.breed_by_crossover(parent_1, parent_2))
        children = np.array(children[:population_size - elite_size])
        children = main.randomly_mutate_population(children, mutation_rate)

        population = np.vstack((elite, children))
        scores = -calculate_cost(population)
        progress.append(-scores.max())
        if on_generation:
            on_generation(generation + 1, maximum_generation, progress[-1])

    return population[np.argmax(scores)], progress


# ***** Balanced partition *****

def partition_cost(population, numbers):
    # Gene 1 = group A, gene 0 = group B. Cost: difference between sums
    group_a = population @ numbers
    return np.abs(numbers.sum() - 2 * group_a)


def run_partition(on_generation=None):
    numbers = np.random.randint(1, 1_000_001, size=75)
    best, progress = evolve(lambda p: partition_cost(p, numbers),
                            len(numbers), 500, on_generation)

    group_a = int(best @ numbers)
    print('Sum of group A: ', group_a)
    print('Sum of group B: ', int(numbers.sum()) - group_a)
    print('Difference: ', int(progress[-1]))
    return progress


# ***** Maximum of a function *****

X_MIN, X_MAX = -1, 2


def curve(x):
    return x * np.sin(10 * np.pi * x) + 2


def decode_x(population):
    # Read the genes as a binary number and scale it to X_MIN..X_MAX
    bits = population.shape[-1]
    number = population @ (2.0 ** np.arange(bits)[::-1])
    return X_MIN + number * (X_MAX - X_MIN) / (2 ** bits - 1)


def run_function_maximum(on_generation=None):
    # evolve() minimises, so the sign is changed on the way in and out
    report = None
    if on_generation:
        def report(done, total, cost):
            on_generation(done, total, -cost)

    best, progress = evolve(lambda p: -curve(decode_x(p)), 22, 50, report)

    print('Best x: ', float(decode_x(best)))
    print('Highest value: ', float(-progress[-1]))
    return [-cost for cost in progress]


# ***** Minimum coverage *****

def create_coverage_problem(antennas=75, zones=100, radius=0.18):
    # covers[a, z] is 1 when antenna a reaches zone z on a 1 x 1 map
    antenna_places = np.random.random((antennas, 2))
    # Each zone is placed inside the reach of some antenna, so that
    # covering all of them is always possible
    owner = np.random.randint(0, antennas, size=zones)
    angle = np.random.random(zones) * 2 * np.pi
    distance = np.random.random(zones) * radius * 0.99
    offset = np.column_stack((np.cos(angle), np.sin(angle)))
    zone_places = antenna_places[owner] + offset * distance[:, None]

    gaps = antenna_places[:, None, :] - zone_places[None, :, :]
    return (np.hypot(gaps[..., 0], gaps[..., 1]) <= radius).astype(int)


def coverage_cost(population, covers):
    # An uncovered zone costs more than the antenna that would cover it
    uncovered = (population @ covers == 0).sum(axis=1)
    return population.sum(axis=1) + 2 * uncovered


def run_coverage(on_generation=None):
    covers = create_coverage_problem()
    best, progress = evolve(lambda p: coverage_cost(p, covers),
                            len(covers), 500, on_generation)

    print('Antennas used: ', int(best.sum()), 'of', len(best))
    print('Uncovered zones: ', int((best @ covers == 0).sum()))
    print('Antennas: ', np.flatnonzero(best).tolist())
    return progress


# ***** List of examples: mode number -> example *****

Example = namedtuple('Example', 'title description run y_label y_scale')

EXAMPLES = {
    1: Example(
        'Secuencia objetivo',
        'Parte de secuencias de 75 ceros y unos al azar y las hace '
        'evolucionar hasta igualar una secuencia objetivo. La puntuación es '
        'el porcentaje de genes que coinciden. Es una demostración: el '
        'programa ya conoce la solución, y así es fácil ver cómo actúan la '
        'selección, el cruce y la mutación.',
        main.run_original_algorithm,
        'Mejor puntuación (% del objetivo)', 'linear'),
    2: Example(
        'Mochila',
        'Hay 75 objetos con un peso y un valor, y una mochila que solo '
        'aguanta la mitad del peso total. Cada gen indica si un objeto se '
        'mete (1) o se queda fuera (0). El algoritmo busca la combinación '
        'más valiosa sin pasarse de peso y conserva siempre a los dos '
        'mejores individuos.',
        main.run_improved_algorithm,
        'Mejor valor', 'linear'),
    3: Example(
        'Reparto equilibrado',
        'Reparte 75 números grandes en dos grupos para que sus sumas sean lo '
        'más parecidas posible. Cada gen indica el grupo de un número: 1 para '
        'el A y 0 para el B. La gráfica muestra la diferencia entre las dos '
        'sumas, así que aquí la línea baja: cuanto más cerca de cero, mejor '
        'es el reparto.',
        run_partition,
        'Diferencia entre grupos', 'symlog'),
    4: Example(
        'Máximo de una función',
        'Busca el punto más alto de la curva x · sen(10πx) + 2, con x entre '
        '-1 y 2. La curva tiene muchos picos y es fácil quedarse en uno que '
        'no es el mayor. Los 22 genes forman un número binario que se '
        'convierte en el valor de x. La gráfica muestra la altura máxima '
        'encontrada.',
        run_function_maximum,
        'Altura máxima', 'linear'),
    5: Example(
        'Cobertura mínima',
        'Hay 75 lugares donde poner antenas y 100 zonas que necesitan señal. '
        'Cada gen indica si se instala una antena (1) o no (0). El algoritmo '
        'intenta cubrir todas las zonas con las menos antenas posibles. Cada '
        'zona sin señal suma 2 puntos de penalización, por lo que la línea '
        'debe bajar.',
        run_coverage,
        'Antenas + penalización', 'linear'),
}
