"""Shared by all the tests, plus the look of the HTML report."""
import html
import inspect
import random

import numpy as np
import pytest


@pytest.fixture(autouse=True)
def fixed_seed():
    # The same random numbers every time: a test cannot fail by bad luck
    random.seed(1)
    np.random.seed(1)


# ***** HTML report: show the description (docstring) of each test *****

def pytest_html_report_title(report):
    report.title = 'Informe de tests: algoritmos genéticos'


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item):
    report = yield
    report.description = inspect.getdoc(item.function) or ''
    return report


def pytest_html_results_table_header(cells):
    cells.insert(2, '<th>Descripción</th>')


def pytest_html_results_table_row(report, cells):
    description = html.escape(getattr(report, 'description', ''))
    cells.insert(2, f'<td>{description}</td>')
