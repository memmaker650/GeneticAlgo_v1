import argparse
import logging
import random
import numpy as np

logger = logging.getLogger('GeneticAlgo.main')


def create_reference_solution(chromosome_length):
    number_of_ones = int(chromosome_length / 2)

    # Build an array with an equal mix of zero and ones
    reference = np.zeros(chromosome_length)
    reference[0: number_of_ones] = 1

    # Shuffle the array to mix the zeros and ones
    np.random.shuffle(reference)

    return reference


def create_starting_population(individuals, chromosome_length):
    # Set up an initial array of all zeros
    population = np.zeros((individuals, chromosome_length))
    # Loop through each row (individual)
    for i in range(individuals):
        # Choose a random number of ones to create
        ones = random.randint(0, chromosome_length)
        # Change the required number of zeros to ones
        population[i, 0:ones] = 1
        # Sfuffle row
        np.random.shuffle(population[i])

    return population


def calculate_fitness(reference, population):
    # Create an array of True/False compared to reference
    identical_to_reference = population == reference
    # Sum number of genes that are identical to the reference
    fitness_scores = identical_to_reference.sum(axis=1)

    return fitness_scores


def select_individual_by_tournament(population, scores):
    # Get population size
    population_size = len(scores)

    # Pick individuals for tournament
    fighter_1 = random.randint(0, population_size - 1)
    fighter_2 = random.randint(0, population_size - 1)

    # Get fitness score for each
    fighter_1_fitness = scores[fighter_1]
    fighter_2_fitness = scores[fighter_2]

    # Identify undividual with highest fitness
    # Fighter 1 will win if score are equal
    if fighter_1_fitness >= fighter_2_fitness:
        winner = fighter_1
    else:
        winner = fighter_2

    # Return the chromsome of the winner
    return population[winner, :]


def breed_by_crossover(parent_1, parent_2):
    # Get length of chromosome
    chromosome_length = len(parent_1)

    # Pick crossover point, avoding ends of chromsome
    crossover_point = random.randint(1, chromosome_length - 1)

    # Create children. np.hstack joins two arrays
    child_1 = np.hstack((parent_1[0:crossover_point],
                         parent_2[crossover_point:]))

    child_2 = np.hstack((parent_2[0:crossover_point],
                         parent_1[crossover_point:]))

    # Return children
    return child_1, child_2


def randomly_mutate_population(population, mutation_probability):
    # Apply random mutation
    random_mutation_array = np.random.random(
        size=(population.shape))

    random_mutation_boolean = \
        random_mutation_array <= mutation_probability

    population[random_mutation_boolean] = \
        np.logical_not(population[random_mutation_boolean])

    # Return mutation population
    return population


# *************************************
# ***** NEW METHODS (MODE 2) **********
# *************************************

def create_knapsack_problem(number_of_items):
    # Each item has a random weight and value. The knapsack can carry
    # half of the total weight. The best solution is NOT known.
    weights = np.random.randint(1, 51, size=number_of_items)
    values = np.random.randint(1, 101, size=number_of_items)
    capacity = int(weights.sum() / 2)

    return weights, values, capacity


def calculate_quality(population, weights, values, capacity):
    # Each gene says whether an item is packed (1) or not (0)
    total_weights = population @ weights
    total_values = population @ values

    # Quality is the value packed. Overweight solutions get a negative
    # score, so they are always worse than any valid solution
    return np.where(total_weights <= capacity,
                    total_values,
                    capacity - total_weights)


def select_elite(population, scores, elite_size):
    # Return a copy of the individuals with the highest scores
    best_first = np.argsort(scores)[::-1]
    return population[best_first[:elite_size]].copy()


# *************************************
# ******** MAIN ALGORITHM CODE ********
# *************************************

def run_original_algorithm(on_generation=None):
    # on_generation(done, total, best_score) is called after each generation
    # Set general parameters
    chromosome_length = 75
    population_size = 500
    maximum_generation = 200
    best_score_progress = []  # Tracks progress

    logger.info('Parámetros: %d individuos, %d genes, %d generaciones, '
                'sin elitismo', population_size, chromosome_length,
                maximum_generation)

    # Create reference solution
    # (this is used just to illustrate GAs)
    reference = create_reference_solution(chromosome_length)

    # Create starting population
    population = create_starting_population(population_size, chromosome_length)

    # Display best score in starting population
    scores = calculate_fitness(reference, population)
    best_score = np.max(scores) / chromosome_length * 100
    print('Starting best score, % target: ', best_score)

    # Add starting best score to progress tracker
    best_score_progress.append(best_score)

    # Now we'll go through the generations of genetic algorithm
    for generation in range(maximum_generation):
        # Create an empty list for new population
        new_population = []

        # Create new popualtion generating two children at a time
        for i in range(int(population_size / 2)):
            parent_1 = select_individual_by_tournament(population, scores)
            parent_2 = select_individual_by_tournament(population, scores)
            child_1, child_2 = breed_by_crossover(parent_1, parent_2)
            new_population.append(child_1)
            new_population.append(child_2)

        # Replace the old population with the new one
        population = np.array(new_population)

        # Apply mutation
        mutation_rate = 0.002
        population = randomly_mutate_population(population, mutation_rate)

        # Score best solution, and add to tracker
        scores = calculate_fitness(reference, population)
        best_score = np.max(scores) / chromosome_length * 100
        best_score_progress.append(best_score)
        if on_generation:
            on_generation(generation + 1, maximum_generation, best_score)

    # GA has completed required generation
    print('End best score, % target: ', best_score)
    logger.info('Resultado: %d de %d genes iguales al objetivo',
                np.max(scores), chromosome_length)

    return best_score_progress


def run_improved_algorithm(on_generation=None):
    # on_generation(done, total, best_score) is called after each generation
    # Set general parameters
    chromosome_length = 75
    population_size = 500
    maximum_generation = 200
    mutation_rate = 0.002
    elite_size = 2  # Best individuals kept unchanged each generation
    best_score_progress = []  # Tracks progress

    logger.info('Parámetros: %d individuos, %d genes, %d generaciones, '
                'elitismo %d', population_size, chromosome_length,
                maximum_generation, elite_size)

    weights, values, capacity = create_knapsack_problem(chromosome_length)
    population = create_starting_population(population_size, chromosome_length)

    scores = calculate_quality(population, weights, values, capacity)
    best_score_progress.append(np.max(scores))
    print('Starting best value: ', np.max(scores))

    for generation in range(maximum_generation):
        elite = select_elite(population, scores, elite_size)

        # Breed enough children to fill the places not taken by the elite
        children = []
        while len(children) < population_size - elite_size:
            parent_1 = select_individual_by_tournament(population, scores)
            parent_2 = select_individual_by_tournament(population, scores)
            children.extend(breed_by_crossover(parent_1, parent_2))
        children = np.array(children[:population_size - elite_size])

        # Only children mutate, so the best solution is never lost
        children = randomly_mutate_population(children, mutation_rate)
        population = np.vstack((elite, children))

        scores = calculate_quality(population, weights, values, capacity)
        best_score_progress.append(np.max(scores))
        if on_generation:
            on_generation(generation + 1, maximum_generation, np.max(scores))

    # Thanks to elitism, this is also the best solution ever found
    best_individual = population[np.argmax(scores)]
    print('End best value: ', np.max(scores))
    print('Weight used: ', int(best_individual @ weights), 'of', capacity)
    print('Items packed: ', np.flatnonzero(best_individual).tolist())
    logger.info('Resultado: valor %d, peso %d de %d, objetos %s',
                np.max(scores), best_individual @ weights, capacity,
                np.flatnonzero(best_individual).tolist())

    return best_score_progress


def plot_progress(best_score_progress, y_label, y_scale='linear'):
    import matplotlib.pyplot as plt

    plt.plot(best_score_progress)
    plt.xlabel('Generation')
    plt.ylabel(y_label)
    plt.yscale(y_scale)
    plt.show()


if __name__ == '__main__':
    # Imported here because examples.py uses the functions of this file
    from app_log import setup_logging
    from evolution import run_example
    from examples import EXAMPLES

    parser = argparse.ArgumentParser(description='Genetic algorithm')
    parser.add_argument(
        'mode', type=int, choices=list(EXAMPLES), nargs='?', default=1,
        help='; '.join(f'{number} = {example.title}'
                       for number, example in EXAMPLES.items()))
    arguments = parser.parse_args()

    setup_logging()
    selected = EXAMPLES[arguments.mode]
    logger.info('Ejemplo seleccionado en la consola: %d. %s (%s)',
                arguments.mode, selected.title, selected.group)
    plot_progress(run_example(arguments.mode, selected),
                  selected.y_label, selected.y_scale)
