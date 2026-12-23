"""Genetic algorithm examples whose genes are letters, numbers or an order."""
import logging
import random

import numpy as np

from drawings import draw_board, draw_map, draw_route
from evolution import VALUES, Example, evolve

logger = logging.getLogger('GeneticAlgo.examples')


# ***** Genes with one of several values (letters, colors, positions) *****

def value_genes(number_of_values):
    """Return the functions that create and mutate genes 0..n-1."""
    def create(individuals, chromosome_length):
        return np.random.randint(0, number_of_values,
                                 size=(individuals, chromosome_length))

    def mutate(children):
        # About one gene per child gets a new random value
        chosen = np.random.random(children.shape) < 1 / children.shape[1]
        return np.where(chosen, create(*children.shape), children)

    return {'create': create, 'mutate': mutate}


# ***** Guess a phrase *****

PHRASE = 'HOLA MUNDO'
ALPHABET = 'ABCDEFGHIJKLMNÑOPQRSTUVWXYZ '


def phrase_cost(population, target):
    return (population != target).sum(axis=1)


def phrase_text(individual):
    return ''.join(ALPHABET[gene] for gene in individual)


def run_phrase(on_generation=None):
    target = np.array([ALPHABET.index(letter) for letter in PHRASE])
    best, progress = evolve(lambda p: phrase_cost(p, target),
                            len(target), 100, on_generation,
                            describe=phrase_text,
                            **value_genes(len(ALPHABET)))
    print('Phrase: ', phrase_text(best))
    logger.info('Resultado: «%s», objetivo «%s»', phrase_text(best), PHRASE)
    return progress


# ***** Color a map *****

COLORS = ('Rojo', 'Verde', 'Azul', 'Amarillo')
NEIGHBORS = {
    'Galicia': ('Asturias', 'Castilla y León'),
    'Asturias': ('Cantabria', 'Castilla y León'),
    'Cantabria': ('País Vasco', 'Castilla y León'),
    'País Vasco': ('Navarra', 'La Rioja', 'Castilla y León'),
    'Navarra': ('La Rioja', 'Aragón'),
    'La Rioja': ('Aragón', 'Castilla y León'),
    'Aragón': ('Cataluña', 'C. Valenciana', 'Castilla-La Mancha',
               'Castilla y León'),
    'Cataluña': ('C. Valenciana',),
    'Castilla y León': ('Madrid', 'Castilla-La Mancha', 'Extremadura'),
    'Madrid': ('Castilla-La Mancha',),
    'Castilla-La Mancha': ('C. Valenciana', 'Murcia', 'Andalucía',
                           'Extremadura'),
    'C. Valenciana': ('Murcia',),
    'Murcia': ('Andalucía',),
    'Andalucía': ('Extremadura',),
    'Extremadura': (),
}
REGIONS = list(NEIGHBORS)
# One row per border: the positions of its two regions
BORDERS = np.array([(REGIONS.index(region), REGIONS.index(neighbor))
                    for region, neighbors in NEIGHBORS.items()
                    for neighbor in neighbors])


def map_cost(population):
    # Borders with the same color on both sides
    return (population[:, BORDERS[:, 0]]
            == population[:, BORDERS[:, 1]]).sum(axis=1)


def map_text(individual):
    return ' · '.join(
        f'{color}: ' + ', '.join(region for region, gene
                                 in zip(REGIONS, individual) if gene == number)
        for number, color in enumerate(COLORS))


def run_map(on_generation=None):
    best, progress = evolve(map_cost, len(REGIONS), 20, on_generation,
                            describe=map_text,
                            solution=lambda best: dict(zip(REGIONS, best)),
                            **value_genes(len(COLORS)))
    print('Conflicts: ', int(progress[-1]))
    print(map_text(best))
    logger.info('Resultado: %d conflictos. %s', progress[-1], map_text(best))
    return progress


# ***** Eight queens *****

def queens_cost(population):
    # Gene i is the row of the queen in column i, so two queens never
    # share a column. Count the pairs that share a row or a diagonal
    size = population.shape[1]
    first, second = np.triu_indices(size, k=1)
    row_gap = np.abs(population[:, first] - population[:, second])
    return ((row_gap == 0) | (row_gap == second - first)).sum(axis=1)


def queens_text(individual):
    return 'Fila de cada reina, por columnas: ' + ' '.join(
        str(row + 1) for row in individual)


def run_queens(on_generation=None):
    best, progress = evolve(queens_cost, 8, 500, on_generation,
                            describe=queens_text, solution=np.copy,
                            **value_genes(8))
    print('Pairs of queens under attack: ', int(progress[-1]))
    print(queens_text(best))
    logger.info('Resultado: %d parejas que se atacan. %s',
                progress[-1], queens_text(best))
    return progress


# ***** Rastrigin function *****

RASTRIGIN_LIMIT = 5.12


def rastrigin_cost(population):
    return (10 + population ** 2
            - 10 * np.cos(2 * np.pi * population)).sum(axis=1)


def create_decimals(individuals, chromosome_length):
    return np.random.uniform(-RASTRIGIN_LIMIT, RASTRIGIN_LIMIT,
                             size=(individuals, chromosome_length))


def mutate_decimals(children):
    # Steps of very different sizes: the big ones jump out of a hole and
    # the small ones reach its bottom
    chosen = np.random.random(children.shape) < 1 / children.shape[1]
    size = 10 ** np.random.uniform(-3, 0.5, size=children.shape)
    steps = np.random.normal(size=children.shape) * size
    return np.clip(children + chosen * steps,
                   -RASTRIGIN_LIMIT, RASTRIGIN_LIMIT)


def rastrigin_text(individual):
    return 'Coordenadas: ' + '  '.join(f'{gene:.3f}' for gene in individual)


def run_rastrigin(on_generation=None):
    best, progress = evolve(rastrigin_cost, 5, 200, on_generation,
                            create=create_decimals, mutate=mutate_decimals,
                            describe=rastrigin_text)
    print('Lowest height: ', float(progress[-1]))
    print(rastrigin_text(best))
    logger.info('Resultado: altura %.6g. %s',
                progress[-1], rastrigin_text(best))
    return progress


# ***** Travelling salesman *****

def create_routes(individuals, chromosome_length):
    # Each individual is the list of cities in a random order
    return np.array([np.random.permutation(chromosome_length)
                     for _ in range(individuals)])


def cross_routes(parent_1, parent_2):
    # Keep a stretch of one parent and fill the rest with the missing
    # cities, in the order of the other: no city is repeated or skipped
    start, end = sorted(random.sample(range(len(parent_1) + 1), 2))

    def child(keep, other):
        stretch = keep[start:end]
        missing = other[~np.isin(other, stretch)]
        return np.concatenate((missing[:start], stretch, missing[start:]))

    return child(parent_1, parent_2), child(parent_2, parent_1)


def mutate_routes(children):
    # Reverse a random stretch in one of every five children. Changing
    # more routes than that breaks the good ones too often
    for route in children:
        if random.random() < 0.2:
            start, end = sorted(random.sample(range(len(route) + 1), 2))
            route[start:end] = route[start:end][::-1].copy()
    return children


def route_cost(population, distances):
    # Includes the way back to the first city
    return distances[population, np.roll(population, -1, axis=1)].sum(axis=1)


def route_text(individual):
    # Start always at city 1, so that routes are easy to compare
    route = np.roll(individual, -int(np.argmin(individual)))
    return 'Ruta: ' + ' → '.join(str(city + 1) for city in route) + ' → 1'


def run_salesman(on_generation=None):
    cities = np.random.random((20, 2)) * 100  # Map of 100 x 100 km
    distances = np.hypot(*(cities[:, None] - cities[None]).transpose(2, 0, 1))
    best, progress = evolve(lambda p: route_cost(p, distances),
                            len(cities), 200, on_generation,
                            create=create_routes, crossover=cross_routes,
                            mutate=mutate_routes, describe=route_text,
                            solution=lambda best: (cities, best))
    print('Distance (km): ', float(progress[-1]))
    print(route_text(best))
    logger.info('Resultado: %.1f km. %s', progress[-1], route_text(best))
    return progress


VALUE_EXAMPLES = {
    6: Example(
        VALUES, 'Adivinar una frase',
        'Parte de letras al azar y las hace evolucionar hasta escribir «HOLA '
        'MUNDO». Cada gen es una letra o un espacio, y la mutación la cambia '
        'por otra cualquiera. La gráfica muestra cuántas letras están mal, '
        'así que la línea baja hasta cero. Fíjate en cómo la frase se va '
        'corrigiendo.',
        run_phrase, 'Letras incorrectas', 'linear'),
    7: Example(
        VALUES, 'Colorear un mapa',
        'Colorea las 15 comunidades autónomas de la península con solo 4 '
        'colores, sin que dos vecinas compartan color. Cada gen es el color '
        'de una comunidad. La gráfica cuenta los conflictos, es decir, las '
        'fronteras con el mismo color a los dos lados. Con cero conflictos, '
        'el mapa está resuelto.',
        run_map, 'Conflictos', 'linear', draw_map),
    8: Example(
        VALUES, '8 reinas',
        'Coloca 8 reinas en un tablero de ajedrez sin que ninguna ataque a '
        'otra. Hay una reina por columna y cada gen indica en qué fila está. '
        'La gráfica cuenta las parejas de reinas que se atacan en fila o en '
        'diagonal. Al llegar a cero, el tablero está resuelto.',
        run_queens, 'Parejas que se atacan', 'linear', draw_board),
    9: Example(
        VALUES, 'Función de Rastrigin',
        'Busca el punto más bajo de una superficie llena de hoyos, donde es '
        'fácil quedarse en uno que no es el más hondo. Los 5 genes son '
        'números decimales: las coordenadas del punto. La mutación mezcla '
        'saltos grandes, para salir de un hoyo, y pequeños, para afinar. El '
        'mínimo es cero.',
        run_rastrigin, 'Altura mínima', 'log'),
    10: Example(
        VALUES, 'Viajante (TSP)',
        'Busca la ruta más corta que visita 20 ciudades y vuelve al inicio. '
        'Los genes son el orden de las visitas, así que el cruce y la '
        'mutación son especiales: nunca repiten ni olvidan una ciudad. La '
        'gráfica muestra los kilómetros de la mejor ruta, que van bajando.',
        run_salesman, 'Distancia (km)', 'linear', draw_route),
}
