import queue
import threading
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import main

# Mode number: (button text, algorithm, chart label)
MODES = {
    1: ('1: Original', main.run_original_algorithm,
        'Mejor puntuación (% del objetivo)'),
    2: ('2: Mejorado (mochila)', main.run_improved_algorithm,
        'Mejor valor'),
}
REFRESH_MS = 50


class GeneticApp:
    def __init__(self, root):
        self.root = root
        self.messages = queue.Queue()
        self.scores = []
        root.title('Algoritmo genético')
        root.minsize(560, 460)

        controls = ttk.Frame(root, padding=12)
        controls.pack(fill='x')

        self.mode = tk.IntVar(value=1)
        ttk.Label(controls, text='Modo:').pack(side='left')
        self.mode_buttons = []
        for number, (text, _, _) in MODES.items():
            button = ttk.Radiobutton(controls, text=text, value=number,
                                     variable=self.mode)
            button.pack(side='left', padx=(8, 0))
            self.mode_buttons.append(button)

        self.start_button = ttk.Button(controls, text='Iniciar',
                                       command=self.start)
        self.start_button.pack(side='right')

        self.iteration_text = tk.StringVar(value='Iteraciones: 0')
        ttk.Label(root, textvariable=self.iteration_text, padding=(12, 0),
                  font=('TkDefaultFont', 16)).pack(anchor='w')

        figure = Figure(figsize=(6, 4), layout='constrained')
        self.axes = figure.add_subplot()
        self.canvas = FigureCanvasTkAgg(figure, master=root)
        self.canvas.get_tk_widget().pack(fill='both', expand=True,
                                         padx=12, pady=12)
        self.draw_chart()

    def start(self):
        self.set_controls('disabled')
        self.scores = []
        self.iteration_text.set('Iteraciones: 0')
        self.draw_chart()

        # The algorithm runs in its own thread so the window never freezes.
        # Only the main thread touches the window: they talk via the queue
        algorithm = MODES[self.mode.get()][1]
        threading.Thread(target=self.run_algorithm, args=(algorithm,),
                         daemon=True).start()
        self.root.after(REFRESH_MS, self.read_messages)

    def run_algorithm(self, algorithm):
        try:
            algorithm(lambda *progress: self.messages.put(progress))
            self.messages.put('end')
        except Exception as error:
            self.messages.put(error)

    def read_messages(self):
        finished = False
        while not self.messages.empty():
            message = self.messages.get()
            if message == 'end':
                finished = True
            elif isinstance(message, Exception):
                self.iteration_text.set(f'Error: {message}')
                finished = True
            else:
                done, total, best_score = message
                self.scores.append(best_score)
                self.iteration_text.set(f'Iteraciones: {done} de {total}')

        self.draw_chart()
        if finished:
            self.set_controls('normal')
        else:
            self.root.after(REFRESH_MS, self.read_messages)

    def draw_chart(self):
        self.axes.clear()
        self.axes.plot(range(1, len(self.scores) + 1), self.scores)
        self.axes.set_xlabel('Iteración')
        self.axes.set_ylabel(MODES[self.mode.get()][2])
        self.canvas.draw_idle()

    def set_controls(self, state):
        for widget in (*self.mode_buttons, self.start_button):
            widget.configure(state=state)


if __name__ == '__main__':
    window = tk.Tk()
    GeneticApp(window)
    window.mainloop()
