"""Run the tests and open the HTML report in the browser.

Extra arguments go to pytest: python run_tests.py -k mochila
"""
import subprocess
import sys
import webbrowser
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
REPORT = FOLDER / 'reports' / 'informe_tests.html'

if __name__ == '__main__':
    REPORT.unlink(missing_ok=True)  # Never show the report of another run
    result = subprocess.run([sys.executable, '-m', 'pytest', *sys.argv[1:]],
                            cwd=FOLDER)
    if REPORT.exists():
        webbrowser.open(REPORT.as_uri())
    sys.exit(result.returncode)
