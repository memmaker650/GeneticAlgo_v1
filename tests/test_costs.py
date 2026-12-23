"""What each example tries to improve, checked with known answers."""
import numpy as np
import pytest

import examples
import examples_values as values


def test_partition_cost():
    """Reparto: el coste es la diferencia entre las dos sumas."""
    numbers = np.array([1, 2, 3])
    population = np.array([[1, 1, 0], [0, 0, 0], [1, 0, 0]])
    assert examples.partition_cost(population, numbers).tolist() == [0, 6, 4]


def test_decode_x():
    """Función: los genes se convierten en una x entre -1 y 2."""
    population = np.array([[0] * 22, [1] * 22])
    assert examples.decode_x(population).tolist() == [-1, 2]


def test_coverage_cost():
    """Cobertura: una antena cuesta 1 y una zona sin señal cuesta 2."""
    covers = np.array([[1, 1, 0], [0, 0, 1]])  # 2 antennas, 3 zones
    population = np.array([[1, 1], [1, 0], [0, 0]])
    assert examples.coverage_cost(population, covers).tolist() == [2, 3, 6]


def test_coverage_can_always_be_solved():
    """Cobertura: toda zona está al alcance de alguna antena."""
    covers = examples.create_coverage_problem()
    assert covers.shape == (75, 100)
    assert (covers.sum(axis=0) > 0).all()


def test_phrase_cost():
    """Frase: el coste es el número de letras incorrectas."""
    target = np.array([1, 2, 3])
    population = np.array([[1, 2, 3], [1, 0, 3], [0, 0, 0]])
    assert values.phrase_cost(population, target).tolist() == [0, 1, 3]


def test_map_cost():
    """Mapa: cuenta las fronteras con el mismo color a los dos lados."""
    one_color = np.zeros(len(values.REGIONS), dtype=int)
    only_galicia = one_color.copy()
    only_galicia[values.REGIONS.index('Galicia')] = 1
    borders = len(values.BORDERS)
    # Galicia has two borders: Asturias and Castilla y León
    assert values.map_cost(np.array([one_color, only_galicia])).tolist() \
        == [borders, borders - 2]


@pytest.mark.parametrize('rows, attacks', [
    ([3, 1, 6, 2, 5, 7, 4, 0], 0),   # A known solution
    ([0] * 8, 28),                   # All in the same row
    ([0, 1, 2, 3, 4, 5, 6, 7], 28),  # All in the same diagonal
])
def test_queens_cost(rows, attacks):
    """8 reinas: cuenta las parejas que se atacan."""
    assert values.queens_cost(np.array([rows])).tolist() == [attacks]


def test_rastrigin_minimum():
    """Rastrigin: la altura es 0 en el centro y mayor fuera."""
    heights = values.rastrigin_cost(np.array([[0.0] * 5, [1.0] * 5]))
    assert heights == pytest.approx([0, 5])


def test_route_cost_includes_the_way_back():
    """Viajante: la distancia incluye la vuelta a la primera ciudad."""
    cities = np.array([[0, 0], [0, 10], [10, 10], [10, 0]])
    distances = np.hypot(*(cities[:, None] - cities[None]).transpose(2, 0, 1))
    assert values.route_cost(np.array([[0, 1, 2, 3]]), distances) \
        == pytest.approx([40])


def test_routes_visit_every_city_once():
    """Viajante: crear, cruzar y mutar nunca repite ni olvida ciudades."""
    routes = values.create_routes(200, 20)
    children = np.array([child for first, second
                         in zip(routes[::2], routes[1::2])
                         for child in values.cross_routes(first, second)])
    everything = np.vstack((routes, children,
                            values.mutate_routes(children.copy())))
    assert (np.sort(everything, axis=1) == np.arange(20)).all()


def test_decimals_stay_inside_the_limits():
    """Rastrigin: ninguna coordenada se sale de los límites."""
    genes = values.create_decimals(200, 5)
    for _ in range(20):
        genes = values.mutate_decimals(genes)
    assert np.abs(genes).max() <= values.RASTRIGIN_LIMIT
