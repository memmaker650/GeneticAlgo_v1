"""The window, used without showing it."""
import time
import tkinter as tk

import pytest

import gui
from evolution import BITS, VALUES


@pytest.fixture
def app():
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip('No hay pantalla')
    root.withdraw()
    errors = []
    root.report_callback_exception = lambda *error: errors.append(error)
    yield gui.GeneticApp(root)
    root.destroy()
    assert not errors


def wait_until(app, condition, seconds=20):
    limit = time.monotonic() + seconds
    while not condition():
        assert time.monotonic() < limit, 'La ventana no ha respondido'
        app.root.update()
        time.sleep(0.005)


def test_switch_changes_the_group(app):
    """El selector cambia entre los ejemplos de Bits 0/1 y de Pesos."""
    assert list(app.screen.buttons) == [1, 2, 3, 4, 5]
    app.screen.switch.choose(1)
    assert list(app.screen.buttons) == [6, 7, 8, 9, 10]
    assert app.screen.title.cget('text') == VALUES
    app.screen.switch.choose(0)
    assert app.screen.title.cget('text') == BITS


def test_pointing_explains_the_example(app):
    """Al señalar un ejemplo se pone azul y aparece su explicación."""
    app.screen.buttons[2].point()
    app.screen.buttons[3].point()
    blue = [n for n, button in app.screen.buttons.items() if button.blue]
    assert blue == [3]
    assert app.screen.description.cget('text') == gui.EXAMPLES[3].description


def test_click_opens_and_back_returns(app):
    """El clic abre el ejemplo y «Volver» regresa a su grupo."""
    app.screen.switch.choose(1)
    app.screen.buttons[7].press(True)
    app.screen.buttons[7].release()
    assert isinstance(app.screen, gui.ExecutionScreen)
    assert app.screen.number == 7
    app.show_selection(VALUES)
    assert list(app.screen.buttons) == [6, 7, 8, 9, 10]


def test_leaving_the_button_cancels_the_click(app):
    """Si se suelta el ratón fuera del botón, no se abre el ejemplo."""
    button = app.screen.buttons[1]
    button.press(True)
    button.press(False)  # The cursor leaves the button
    button.release()
    assert isinstance(app.screen, gui.SelectionScreen)


def test_run_example_in_the_window(app, monkeypatch):
    """«Iniciar» ejecuta el ejemplo y muestra iteraciones y solución."""
    monkeypatch.setattr(gui, 'ITERATIONS_PER_REFRESH', 50)
    app.show_execution(8)
    screen = app.screen
    screen.start_button.click()
    assert not screen.start_button.enabled
    wait_until(app, lambda: screen.start_button.enabled)
    assert screen.iteration_text.get() == 'Iteraciones: 200 de 200'
    assert screen.solution_text.get().startswith('Fila de cada reina')
    assert len(screen.scores) == 200
    assert len(screen.drawing.texts) == 8


def test_error_is_shown(app):
    """Si el algoritmo falla, la ventana muestra el error."""
    def fail(_):
        raise ValueError('fallo de prueba')

    app.show_execution(1)
    screen = app.screen
    screen.example = screen.example._replace(run=fail)
    screen.start_button.click()
    wait_until(app, lambda: screen.start_button.enabled)
    assert screen.iteration_text.get() == 'Error: fallo de prueba'
