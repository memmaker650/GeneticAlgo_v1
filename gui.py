import queue
import threading
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from examples import EXAMPLES

REFRESH_MS = 50

BLUE, BLUE_HOVER = '#1a6fd4', '#155cb0'
GRAY, GRAY_HOVER = '#e4e4e7', '#d4d4d8'
DARK_TEXT, WHITE_TEXT = '#1f1f23', '#ffffff'


class ColorButton(tk.Label):
    """Button that can turn blue: macOS ignores the color of normal ones."""

    def __init__(self, parent, text, command):
        super().__init__(parent, text=text, anchor='w', padx=16, pady=12,
                         font=('TkDefaultFont', 14), cursor='hand2',
                         takefocus=True)
        self.selected = False
        self.hover = False
        for event in ('<Button-1>', '<Return>', '<space>'):
            self.bind(event, lambda _: command())
        self.bind('<Enter>', lambda _: self.paint(hover=True))
        self.bind('<Leave>', lambda _: self.paint(hover=False))
        self.paint()

    def paint(self, selected=None, hover=None):
        if selected is not None:
            self.selected = selected
        if hover is not None:
            self.hover = hover
        if self.selected:
            color = BLUE_HOVER if self.hover else BLUE
        else:
            color = GRAY_HOVER if self.hover else GRAY
        self.configure(bg=color,
                       fg=WHITE_TEXT if self.selected else DARK_TEXT)


class SelectionScreen(ttk.Frame):
    """First screen: one click explains an example, a second one opens it."""

    def __init__(self, parent, open_example):
        super().__init__(parent, padding=24)
        self.open_example = open_example
        self.selected = None
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        ttk.Label(self, text='Elige un ejemplo',
                  font=('TkDefaultFont', 22, 'bold')
                  ).grid(row=0, column=0, columnspan=2, sticky='w',
                         pady=(0, 18))

        button_column = ttk.Frame(self)
        button_column.grid(row=1, column=0, sticky='n')
        self.buttons = {}
        for number, example in EXAMPLES.items():
            button = ColorButton(button_column, f'{number}. {example.title}',
                                 lambda n=number: self.press(n))
            button.pack(fill='x', pady=(0, 10))
            self.buttons[number] = button

        panel = ttk.Frame(self, padding=(28, 4, 0, 0))
        panel.grid(row=1, column=1, sticky='nsew')
        self.title = ttk.Label(panel, text='¿Qué hace cada ejemplo?',
                               font=('TkDefaultFont', 18, 'bold'))
        self.title.pack(anchor='w')
        self.description = ttk.Label(
            panel, font=('TkDefaultFont', 14), justify='left',
            text='Pulsa un ejemplo para leer su explicación.')
        self.description.pack(anchor='w', fill='x', pady=(10, 16))
        self.hint = ttk.Label(panel, font=('TkDefaultFont', 13, 'bold'))
        self.hint.pack(anchor='w')
        # Fit the lines to the width of the panel
        self.description.bind(
            '<Configure>',
            lambda e: self.description.configure(wraplength=e.width - 12))

    def press(self, number):
        if number == self.selected:
            self.open_example(number)
            return

        self.selected = number
        for other, button in self.buttons.items():
            button.paint(selected=other == number)
        self.title.configure(text=EXAMPLES[number].title)
        self.description.configure(text=EXAMPLES[number].description)
        self.hint.configure(text='Pulsa otra vez el botón azul para entrar.')


class Cancelled(Exception):
    """Stops the algorithm when its screen has been closed."""


class ExecutionScreen(ttk.Frame):
    """Second screen: runs one example and draws its progress."""

    def __init__(self, parent, number, go_back):
        super().__init__(parent, padding=16)
        self.example = EXAMPLES[number]
        self.messages = queue.Queue()
        self.closed = threading.Event()
        self.pending_read = None
        self.scores = []

        header = ttk.Frame(self)
        header.pack(fill='x')
        ttk.Button(header, text='← Volver', command=go_back).pack(side='left')
        ttk.Label(header, text=f'{number}. {self.example.title}',
                  font=('TkDefaultFont', 18, 'bold')
                  ).pack(side='left', padx=16)
        self.start_button = ttk.Button(header, text='Iniciar',
                                       command=self.start)
        self.start_button.pack(side='right')

        self.iteration_text = tk.StringVar(value='Iteraciones: 0')
        ttk.Label(self, textvariable=self.iteration_text,
                  font=('TkDefaultFont', 16)).pack(anchor='w', pady=(14, 8))

        figure = Figure(figsize=(6, 4), layout='constrained')
        self.axes = figure.add_subplot()
        self.canvas = FigureCanvasTkAgg(figure, master=self)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        self.draw_chart()

    def start(self):
        self.start_button.configure(state='disabled')
        self.scores = []
        self.iteration_text.set('Iteraciones: 0')
        self.draw_chart()

        # The algorithm runs in its own thread so the window never freezes.
        # Only the main thread touches the window: they talk via the queue
        threading.Thread(target=self.run_algorithm, daemon=True).start()
        self.pending_read = self.after(REFRESH_MS, self.read_messages)

    def run_algorithm(self):
        try:
            self.example.run(self.report_progress)
            self.messages.put('end')
        except Cancelled:
            pass
        except Exception as error:
            self.messages.put(error)

    def report_progress(self, *progress):
        if self.closed.is_set():
            raise Cancelled
        self.messages.put(progress)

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
            self.pending_read = None
            self.start_button.configure(state='normal')
        else:
            self.pending_read = self.after(REFRESH_MS, self.read_messages)

    def draw_chart(self):
        self.axes.clear()
        self.axes.plot(range(1, len(self.scores) + 1), self.scores)
        self.axes.set_xlabel('Iteración')
        self.axes.set_ylabel(self.example.y_label)
        self.axes.set_yscale(self.example.y_scale)
        self.canvas.draw_idle()

    def destroy(self):
        self.closed.set()
        if self.pending_read:
            self.after_cancel(self.pending_read)
            self.pending_read = None
        super().destroy()


class GeneticApp:
    def __init__(self, root):
        root.title('Algoritmos genéticos')
        root.geometry('920x560')
        root.minsize(760, 480)
        self.root = root
        self.screen = None
        self.show_selection()

    def show_selection(self):
        self.show(SelectionScreen(self.root, self.show_execution))

    def show_execution(self, number):
        self.show(ExecutionScreen(self.root, number, self.show_selection))

    def show(self, screen):
        if self.screen:
            self.screen.destroy()
        self.screen = screen
        screen.pack(fill='both', expand=True)


if __name__ == '__main__':
    window = tk.Tk()
    GeneticApp(window)
    window.mainloop()
