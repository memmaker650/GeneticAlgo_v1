"""The ten examples, run from start to end."""
import numpy as np
import pytest
from matplotlib.figure import Figure

import main
from evolution import BITS, VALUES, Cancelled, evolve, run_example
from examples import EXAMPLES

# The best final value must be between these two. They are wider than what is
# normally reached, so they only fail if the algorithm gets worse
EXPECTED = {
    1: (98, 100),       # % of the target
    2: (2000, 5000),    # Value packed: depends on the random items
    3: (0, 5000),       # Difference between sums of about 19 million
    4: (3.84, 3.8503),  # Highest point: 3.85027
    5: (5, 25),         # Antennas
    6: (0, 0),          # Wrong letters
    7: (0, 0),          # Conflicts
    8: (0, 0),          # Queens under attack
    9: (0, 0.1),        # Height
    10: (250, 550),     # Kilometers
}


def test_list_of_examples():
    """Hay diez ejemplos: cinco de Bits 0/1 y cinco de Pesos."""
    assert list(EXAMPLES) == list(range(1, 11))
    groups = [example.group for example in EXAMPLES.values()]
    assert groups == [BITS] * 5 + [VALUES] * 5


@pytest.mark.parametrize('number', EXAMPLES, ids=lambda n: (
    f'{n}-{EXAMPLES[n].title}'))
def test_example(number):
    """El ejemplo hace 200 generaciones, mejora y llega a un buen valor."""
    example = EXAMPLES[number]
    reports = []
    progress = run_example(number, example,
                           lambda *report: reports.append(report))

    assert [report[0] for report in reports] == list(range(1, 201))
    assert [report[2] for report in reports] == list(progress[1:])

    low, high = EXPECTED[number]
    assert low <= progress[-1] <= high
    steps = np.diff(progress)
    if number == 1:  # Without elitism the best one can be lost
        assert progress[-1] > progress[0]
    elif number in (2, 4):
        assert (steps >= 0).all()
    else:
        assert (steps <= 0).all()

    if example.draw:
        axes = Figure().add_subplot()
        example.draw(axes, reports[-1][4])
        assert axes.texts


def test_knapsack_does_not_exceed_the_weight(monkeypatch, capsys):
    """Mochila: con un problema pequeño da el óptimo exacto."""
    weights = np.array([5, 4, 3, 2] + [100] * 71)
    values = np.array([10, 40, 30, 50] + [1] * 71)
    monkeypatch.setattr(main, 'create_knapsack_problem',
                        lambda _: (weights, values, 9))
    # The best is items 1, 2 and 3: weight 9, value 120
    assert main.run_improved_algorithm()[-1] == 120
    assert '[1, 2, 3]' in capsys.readouterr().out


def test_evolve_keeps_the_best():
    """El algoritmo común devuelve el mejor individuo que ha encontrado."""
    best, progress = evolve(lambda population: population.sum(axis=1), 20, 50)
    assert best.sum() == progress[-1] == min(progress) == 0


def test_example_can_be_cancelled():
    """Al cancelar, el algoritmo se detiene en esa generación."""
    done = []

    def stop_at_five(generation, *_):
        done.append(generation)
        if generation == 5:
            raise Cancelled

    with pytest.raises(Cancelled):
        run_example(6, EXAMPLES[6], stop_at_five)
    assert done == [1, 2, 3, 4, 5]
