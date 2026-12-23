"""Daily log files (app_log.py). They use a temporary folder."""
import logging
import time
from datetime import date

import pytest

import app_log
from evolution import Cancelled, run_example
from examples import EXAMPLES


@pytest.fixture
def folder(tmp_path):
    yield tmp_path / 'Logs'
    logger = logging.getLogger(app_log.LOGGER_NAME)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()
    logger.setLevel(logging.NOTSET)


def read_today(folder):
    return app_log.log_file(folder, date.today()).read_text(encoding='utf-8')


def daily_logs(folder):
    return sorted(path.name for path in folder.glob('GeneticAlgo_2*.log'))


def test_example_is_written_to_the_log(folder):
    """El log guarda los datos principales de la ejecución."""
    app_log.setup_logging(folder)
    run_example(6, EXAMPLES[6])
    text = read_today(folder)
    for expected in ('Inicio de la ejecución: 6. Adivinar una frase',
                     'Parámetros: 100 individuos, 10 genes, 200 generaciones',
                     'Resultado: «HOLA MUNDO»', 'Letras incorrectas: inicial',
                     'gen. 200 = 0', 'Fin de la ejecución: 6.'):
        assert expected in text


def test_errors_and_cancellations_are_logged(folder):
    """El log guarda los errores y las cancelaciones."""
    app_log.setup_logging(folder)
    for error in (ValueError('fallo de prueba'), Cancelled()):
        def fail(_, error=error):
            raise error
        with pytest.raises(type(error)):
            run_example(1, EXAMPLES[1]._replace(run=fail))
    text = read_today(folder)
    assert 'ERROR' in text and 'fallo de prueba' in text
    assert 'Ejecución cancelada: 1.' in text


def test_only_ten_files_are_kept(folder):
    """Quedan los 10 logs más recientes y no se tocan otros ficheros."""
    folder.mkdir()
    for day in range(1, 15):
        app_log.log_file(folder, date(2020, 1, day)).touch()
    others = [folder / 'otro.txt', folder / 'GeneticAlgo_notas.log']
    for other in others:
        other.touch()

    app_log.setup_logging(folder)
    logs = daily_logs(folder)
    assert len(logs) == 10
    assert logs[0] == 'GeneticAlgo_20200106.log'
    assert logs[-1] == app_log.log_file(folder, date.today()).name
    assert all(other.exists() for other in others)


def test_new_file_after_midnight(folder):
    """Si la aplicación sigue abierta otro día, cambia de fichero."""
    app_log.setup_logging(folder)
    logger = logging.getLogger('GeneticAlgo.test')
    record = logger.makeRecord(logger.name, logging.INFO, '', 0,
                               'otro día', (), None)
    record.created = time.time() + 2 * 24 * 60 * 60
    logger.handle(record)
    logs = daily_logs(folder)
    assert len(logs) == 2
    assert 'otro día' in (folder / logs[-1]).read_text(encoding='utf-8')


def test_works_without_a_log_file(tmp_path, folder):
    """Si no se puede crear el log, la aplicación sigue funcionando."""
    not_a_folder = tmp_path / 'fichero'
    not_a_folder.touch()
    app_log.setup_logging(not_a_folder / 'Logs')
    logging.getLogger('GeneticAlgo.test').info('no falla')
