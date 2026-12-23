"""Building blocks of the genetic algorithm (main.py)."""
import numpy as np

import main


def test_reference_has_half_ones():
    """La secuencia objetivo tiene la mitad de unos."""
    reference = main.create_reference_solution(75)
    assert len(reference) == 75
    assert reference.sum() == 37


def test_starting_population():
    """La población inicial tiene el tamaño pedido y solo ceros y unos."""
    population = main.create_starting_population(40, 10)
    assert population.shape == (40, 10)
    assert set(np.unique(population)) == {0, 1}


def test_fitness_counts_equal_genes():
    """La puntuación es el número de genes iguales al objetivo."""
    population = np.array([[1, 0, 1], [0, 1, 0], [1, 1, 1]])
    scores = main.calculate_fitness(np.array([1, 0, 1]), population)
    assert scores.tolist() == [3, 0, 2]


def test_tournament_best_wins(monkeypatch):
    """En el torneo gana el mejor; si empatan, el primero."""
    population = np.array([[0], [1], [2]])
    fighters = iter([0, 2, 2, 0, 1, 2])
    monkeypatch.setattr(main.random, 'randint', lambda *_: next(fighters))
    scores = [1, 5, 5]
    winners = [main.select_individual_by_tournament(population, scores)[0]
               for _ in range(3)]
    assert winners == [2, 2, 1]


def test_crossover_swaps_the_ends(monkeypatch):
    """El cruce corta por un punto e intercambia los finales."""
    monkeypatch.setattr(main.random, 'randint', lambda *_: 2)
    child_1, child_2 = main.breed_by_crossover(np.zeros(5), np.ones(5))
    assert child_1.tolist() == [0, 0, 1, 1, 1]
    assert child_2.tolist() == [1, 1, 0, 0, 0]


def test_mutation_limits():
    """Con probabilidad 0 no cambia nada; con 1 cambian todos los genes."""
    genes = main.create_starting_population(20, 10)
    # random() can return exactly 0, so use a number below it
    same = main.randomly_mutate_population(genes.copy(), -1)
    opposite = main.randomly_mutate_population(genes.copy(), 1)
    assert (same == genes).all()
    assert (opposite == 1 - genes).all()


def test_mutation_rate():
    """La mutación cambia la proporción de genes indicada."""
    mutated = main.randomly_mutate_population(np.zeros((500, 200)), 0.1)
    assert 0.09 < mutated.mean() < 0.11


def test_elite_is_a_copy_of_the_best():
    """La élite son los mejores y es una copia independiente."""
    population = np.array([[1], [2], [3], [4]])
    elite = main.select_elite(population, np.array([10, 40, 20, 30]), 2)
    assert elite.tolist() == [[2], [4]]
    elite[:] = 0
    assert population.tolist() == [[1], [2], [3], [4]]


def test_knapsack_quality():
    """Mochila: suma el valor, y si se pasa de peso resta el exceso."""
    weights, values = np.array([4, 5, 6]), np.array([10, 20, 30])
    population = np.array([[0, 0, 0], [1, 1, 0], [1, 0, 1], [1, 1, 1]])
    quality = main.calculate_quality(population, weights, values, 10)
    assert quality.tolist() == [0, 30, 40, -5]
