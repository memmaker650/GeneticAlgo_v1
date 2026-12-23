"""Genetic algorithm shared by the examples, for any type of gene."""
import logging
import time
from collections import namedtuple

import numpy as np

import main

logger = logging.getLogger('GeneticAlgo.evolution')

BITS, VALUES = 'Bits 0/1', 'Pesos'

# draw(axes, solution) is optional: it draws the best solution
Example = namedtuple('Example',
                     'group title description run y_label y_scale draw',
                     defaults=[None])


class Cancelled(Exception):
    """Raised by on_generation to stop the algorithm."""


def run_example(number, example, on_generation=None):
    """Run an example and write its main data to the log."""
    name = f'{number}. {example.title}'
    logger.info('Inicio de la ejecución: %s', name)
    start = time.perf_counter()
    try:
        progress = example.run(on_generation)
    except Cancelled:
        logger.info('Ejecución cancelada: %s', name)
        raise
    except Exception:
        logger.exception('Error en la ejecución: %s', name)
        raise
    seconds = time.perf_counter() - start

    logger.info('%s: inicial %.8g, final %.8g (alcanzado en la generación '
                '%d)',
                example.y_label, progress[0], progress[-1],
                progress.index(progress[-1]))
    logger.info('Evolución: %s', ', '.join(
        f'gen. {generation} = {progress[generation]:.8g}'
        for generation in range(0, len(progress), 50)))
    logger.info('Fin de la ejecución: %s (%.2f s)', name, seconds)
    return progress


def evolve(calculate_cost, chromosome_length, population_size,
           on_generation=None, create=main.create_starting_population,
           crossover=main.breed_by_crossover, mutate=None, describe=None,
           solution=None):
    """Find the individual with the LOWEST cost, using elitism.

    By default genes are bits. For other genes, give the functions that
    create the population, cross two parents and mutate the children.

    Returns the best individual and the best cost of each generation.
    on_generation(done, total, best_cost) is called after each generation,
    with two more values if describe is given: describe(best_individual),
    a text, and solution(best_individual), the data needed to draw it.
    """
    maximum_generation = 200
    elite_size = 2
    if mutate is None:
        def mutate(children):  # About one gene per child
            return main.randomly_mutate_population(children,
                                                   1 / chromosome_length)

    logger.info('Parámetros: %d individuos, %d genes, %d generaciones, '
                'elitismo %d', population_size, chromosome_length,
                maximum_generation, elite_size)
    population = create(population_size, chromosome_length)
    # The tournament looks for high scores, so a low cost is a high score
    scores = -calculate_cost(population)
    progress = [-scores.max()]

    for generation in range(maximum_generation):
        elite = main.select_elite(population, scores, elite_size)

        children = []
        while len(children) < population_size - elite_size:
            parent_1 = main.select_individual_by_tournament(population, scores)
            parent_2 = main.select_individual_by_tournament(population, scores)
            children.extend(crossover(parent_1, parent_2))
        children = mutate(np.array(children[:population_size - elite_size]))

        population = np.vstack((elite, children))
        scores = -calculate_cost(population)
        progress.append(-scores.max())
        if on_generation:
            report = [generation + 1, maximum_generation, progress[-1]]
            if describe:
                best = population[np.argmax(scores)]
                report += [describe(best), solution(best) if solution else None]
            on_generation(*report)

    return population[np.argmax(scores)], progress
