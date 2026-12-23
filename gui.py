import logging
import queue
import threading
import tkinter as tk
from tkinter import font, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from app_log import setup_logging
from evolution import BITS, VALUES, Cancelled, run_example
from examples import EXAMPLES

logger = logging.getLogger('GeneticAlgo.gui')

REFRESH_MS = 50
# The algorithm takes less than a second. Showing only a few iterations each
# time makes it possible to follow them
ITERATIONS_PER_REFRESH = 3

# The two sides of the switch, with the text shown for each one
GROUPS = {
    BITS: 'En estos ejemplos, cada gen es un 0 o un 1.',
    VALUES: 'En estos ejemplos, cada gen es una letra, un número o una '
            'posición.',
}

BLUE, GRAY = '#1a6fd4', '#e4e4e7'
DARK_TEXT, WHITE_TEXT = '#1f1f23', '#ffffff'
DISABLED_TEXT = '#a1a1aa'


def blend(start, end, position):
    """Color between start (position 0) and end (position 1)."""
    pairs = ((int(start[i:i + 2], 16), int(end[i:i + 2], 16))
             for i in (1, 3, 5))
    return '#' + ''.join(f'{round(a + (b - a) * position):02x}'
                         for a, b in pairs)


def shade(color, amount):
    """Mix a color with white (amount > 0) or with black (amount < 0)."""
    return blend(color, '#ffffff' if amount > 0 else '#000000', abs(amount))


class ReliefButton(tk.Canvas):
    """Raised button with round corners that sinks while it is pressed.

    Tkinter has no such button, so this one is drawn: a dark base that looks
    like the thickness of the button, and a face with a soft gradient.
    """
    RADIUS, DEPTH = 10, 4

    def __init__(self, parent, text, on_click, on_point=None, blue=False,
                 anchor='center'):
        self.font = font.Font(font=('TkDefaultFont', 14))
        super().__init__(parent, width=self.font.measure(text) + 36,
                         height=self.font.metrics('linespace') + 24,
                         bg=parent.winfo_toplevel().cget('bg'),
                         highlightthickness=0, cursor='hand2', takefocus=True)
        self.text = text
        self.on_click = on_click
        self.on_point = on_point
        self.blue = blue
        self.anchor = anchor
        self.enabled = True
        self.pressed = False
        self.focused = False

        self.bind('<Configure>', lambda _: self.draw())
        # Pointing works with the mouse and with the Tab key
        self.bind('<Enter>', lambda _: self.point())
        self.bind('<FocusIn>', lambda _: self.focus_changed(True))
        self.bind('<FocusOut>', lambda _: self.focus_changed(False))
        self.bind('<Button-1>', lambda _: self.press(True))
        # Leaving the button before releasing it cancels the click
        self.bind('<B1-Motion>', lambda e: self.press(self.is_inside(e)))
        self.bind('<ButtonRelease-1>', lambda _: self.release())
        for event in ('<Return>', '<space>'):
            self.bind(event, lambda _: self.click())

    def paint(self, blue):
        if blue != self.blue:
            self.blue = blue
            self.draw()

    def enable(self, enabled):
        self.enabled = enabled
        self.configure(cursor='hand2' if enabled else 'arrow')
        self.draw()

    def point(self):
        if self.on_point:
            self.on_point()

    def focus_changed(self, focused):
        self.focused = focused
        self.draw()
        if focused:
            self.point()

    def is_inside(self, event):
        return (0 <= event.x < self.winfo_width()
                and 0 <= event.y < self.winfo_height())

    def press(self, pressed):
        if self.enabled and pressed != self.pressed:
            self.pressed = pressed
            self.draw()

    def release(self):
        if self.pressed:
            self.press(False)
            self.click()

    def click(self):
        # Nothing may follow: the click can close the screen of this button
        if self.enabled:
            self.on_click()

    def draw(self):
        self.delete('all')
        color = BLUE if self.blue and self.enabled else GRAY
        edge = shade(color, -0.3)
        right, bottom = self.winfo_width(), self.winfo_height()
        # A pressed button moves down and hides most of its base
        top = self.DEPTH - 1 if self.pressed else 0
        face_bottom = bottom - (1 if self.pressed else self.DEPTH)
        # Light at the top and dark at the bottom; the opposite if pressed
        light, dark = (-0.12, 0.05) if self.pressed else (0.28, -0.08)

        self.draw_block(0, top, right, bottom, self.RADIUS, edge, edge)
        border = 1
        if self.focused:
            ring = shade(BLUE, -0.45)
            self.draw_block(0, top, right, face_bottom, self.RADIUS,
                            ring, ring)
            border = 2
        self.draw_block(border, top + border, right - border,
                        face_bottom - border, self.RADIUS - border,
                        shade(color, light), shade(color, dark))

        text_color = WHITE_TEXT if self.blue else DARK_TEXT
        centered = self.anchor == 'center'
        self.create_text(right / 2 if centered else 16,
                         (top + face_bottom) / 2,
                         text=self.text, anchor=self.anchor, font=self.font,
                         fill=text_color if self.enabled else DISABLED_TEXT)

    def draw_block(self, left, top, right, bottom, radius, start, end):
        """Rectangle with round corners and a gradient from start to end."""
        # Tk only draws smooth curves in thick lines, so the corners are the
        # round ends of two of them
        for y, color in ((top + radius, start), (bottom - radius, end)):
            self.create_line(left + radius, y, right - radius, y,
                             width=2 * radius, capstyle='round', fill=color)
        first, last = top + radius, bottom - radius
        for y in range(first, last):
            self.create_rectangle(
                left, y, right, y + 1, width=0,
                fill=blend(start, end, (y - first) / (last - first)))


class SlidingSwitch(tk.Canvas):
    """Two options with a raised blue thumb that slides to the chosen one.

    Works by clicking a side, dragging the thumb or with the arrow keys.
    """
    WIDTH, HEIGHT, MARGIN = 280, 40, 4

    def __init__(self, parent, options, selected, on_change):
        super().__init__(parent, width=self.WIDTH, height=self.HEIGHT,
                         bg=parent.winfo_toplevel().cget('bg'),
                         highlightthickness=0, cursor='hand2', takefocus=True)
        self.options = list(options)
        self.selected = selected
        self.on_change = on_change
        self.animation = None

        # A thick line with round ends is a pill. The track looks sunken
        # because its top edge is dark
        middle = self.HEIGHT / 2
        self.create_line(middle, middle, self.WIDTH - middle, middle,
                         width=self.HEIGHT, capstyle='round',
                         fill=shade(GRAY, -0.3))
        self.create_line(middle, middle + 1, self.WIDTH - middle, middle + 1,
                         width=self.HEIGHT - 2, capstyle='round', fill=GRAY)
        # The thumb looks raised: dark base, light top edge and face, each
        # with its vertical position and how much thinner it is
        self.thumb = [
            (self.create_line(0, 0, 0, 0, capstyle='round', fill=color,
                              width=self.HEIGHT - 2 * self.MARGIN - thinner),
             middle + offset)
            for color, offset, thinner in ((shade(BLUE, -0.4), 2, 2),
                                           (shade(BLUE, 0.45), -1, 2),
                                           (BLUE, 0, 2))]
        self.labels = [
            self.create_text(self.WIDTH * (2 * side + 1) / 4, middle,
                             text=text, font=('TkDefaultFont', 14, 'bold'))
            for side, text in enumerate(self.options)]
        self.move_thumb(self.target())

        self.bind('<B1-Motion>', lambda e: self.drag(e.x))
        self.bind('<ButtonRelease-1>',
                  lambda e: self.choose(int(e.x >= self.WIDTH / 2)))
        self.bind('<Left>', lambda _: self.choose(0))
        self.bind('<Right>', lambda _: self.choose(1))

    def target(self):
        # Left edge of the thumb when it rests on the selected side
        return self.options.index(self.selected) * self.WIDTH / 2

    def move_thumb(self, left):
        self.left = min(max(left, 0), self.WIDTH / 2)
        middle = self.HEIGHT / 2
        for layer, y in self.thumb:
            self.coords(layer, self.left + middle, y,
                        self.left + self.WIDTH / 2 - middle, y)
        side_below = int(self.left >= self.WIDTH / 4)
        for side, label in enumerate(self.labels):
            self.itemconfigure(label, fill=WHITE_TEXT if side == side_below
                               else DARK_TEXT)

    def drag(self, x):
        self.stop_animation()
        self.move_thumb(x - self.WIDTH / 4)

    def choose(self, side):
        changed = self.options[side] != self.selected
        self.selected = self.options[side]
        self.stop_animation()
        self.slide()
        if changed:
            self.on_change(self.selected)

    def slide(self):
        gap = self.target() - self.left
        if abs(gap) < 1:
            self.animation = None
            self.move_thumb(self.target())
        else:
            self.move_thumb(self.left + gap * 0.3)
            self.animation = self.after(15, self.slide)

    def stop_animation(self):
        if self.animation:
            self.after_cancel(self.animation)
            self.animation = None

    def destroy(self):
        self.stop_animation()
        super().destroy()


class SelectionScreen(ttk.Frame):
    """First screen: pointing at an example explains it, a click opens it."""

    def __init__(self, parent, group, open_example):
        super().__init__(parent, padding=24)
        self.open_example = open_example
        self.columnconfigure(0, minsize=250)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(2, weight=1)

        ttk.Label(self, text='Elige un ejemplo',
                  font=('TkDefaultFont', 22, 'bold')
                  ).grid(row=0, column=0, columnspan=2, sticky='w')
        self.switch = SlidingSwitch(self, GROUPS, group, self.show_group)
        self.switch.grid(row=1, column=0, columnspan=2, sticky='w',
                         pady=(14, 20))

        self.button_column = ttk.Frame(self)
        self.button_column.grid(row=2, column=0, sticky='new')
        self.buttons = {}

        panel = ttk.Frame(self, padding=(28, 4, 0, 0))
        panel.grid(row=2, column=1, sticky='nsew')
        self.title = ttk.Label(panel, font=('TkDefaultFont', 18, 'bold'))
        self.title.pack(anchor='w')
        self.description = ttk.Label(
            panel, font=('TkDefaultFont', 14), justify='left')
        self.description.pack(anchor='w', fill='x', pady=(10, 16))
        self.hint = ttk.Label(panel, font=('TkDefaultFont', 13, 'bold'))
        self.hint.pack(anchor='w')
        # Fit the lines to the width of the panel
        self.description.bind(
            '<Configure>',
            lambda e: self.description.configure(wraplength=e.width - 12))

        self.show_group(group)

    def show_group(self, group):
        for button in self.buttons.values():
            button.destroy()
        self.buttons = {}
        for number, example in EXAMPLES.items():
            if example.group != group:
                continue
            button = ReliefButton(
                self.button_column, f'{number}. {example.title}',
                on_click=lambda n=number: self.open_example(n),
                on_point=lambda n=number: self.explain(n), anchor='w')
            button.pack(fill='x', pady=(0, 10))
            self.buttons[number] = button

        self.title.configure(text=group)
        self.description.configure(
            text=GROUPS[group]
            + ' Pasa el cursor por un ejemplo para leer su explicación.')
        self.hint.configure(text='')

    def explain(self, number):
        # The last example stays selected when the cursor leaves its button
        for other, button in self.buttons.items():
            button.paint(blue=other == number)
        self.title.configure(text=EXAMPLES[number].title)
        self.description.configure(text=EXAMPLES[number].description)
        self.hint.configure(text='Haz clic en el botón azul para entrar.')


class ExecutionScreen(ttk.Frame):
    """Second screen: runs one example and draws its progress."""

    def __init__(self, parent, number, go_back):
        super().__init__(parent, padding=16)
        self.number = number
        self.example = EXAMPLES[number]
        self.messages = queue.Queue()
        self.closed = threading.Event()
        self.pending_read = None
        self.scores = []

        header = ttk.Frame(self)
        header.pack(fill='x')
        ReliefButton(header, '← Volver', go_back).pack(side='left')
        ttk.Label(header, text=f'{number}. {self.example.title}',
                  font=('TkDefaultFont', 18, 'bold')
                  ).pack(side='left', padx=16)
        self.start_button = ReliefButton(header, 'Iniciar', self.start,
                                         blue=True)
        self.start_button.pack(side='right')

        self.iteration_text = tk.StringVar(value='Iteraciones: 0')
        ttk.Label(self, textvariable=self.iteration_text,
                  font=('TkDefaultFont', 16)
                  ).pack(anchor='w', fill='x', pady=(14, 8))
        # Only some examples describe their best solution
        self.solution_text = tk.StringVar()
        solution = ttk.Label(self, textvariable=self.solution_text,
                             font=('TkDefaultFont', 14), justify='left')
        solution.pack(anchor='w', fill='x', pady=(0, 8))
        solution.bind('<Configure>', lambda e: solution.configure(
            wraplength=e.width - 12))

        figure = Figure(figsize=(6, 4), layout='constrained')
        if self.example.draw:
            self.axes, self.drawing = figure.subplots(1, 2)
            self.drawing.set_axis_off()  # Empty until there is a solution
        else:
            self.axes, self.drawing = figure.add_subplot(), None
        self.canvas = FigureCanvasTkAgg(figure, master=self)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        self.draw_chart()

    def start(self):
        self.start_button.enable(False)
        self.scores = []
        self.iteration_text.set('Iteraciones: 0')
        self.solution_text.set('')
        self.draw_chart()

        # The algorithm runs in its own thread so the window never freezes.
        # Only the main thread touches the window: they talk via the queue
        threading.Thread(target=self.run_algorithm, daemon=True).start()
        self.pending_read = self.after(REFRESH_MS, self.read_messages)

    def run_algorithm(self):
        try:
            run_example(self.number, self.example, self.report_progress)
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
        solution = None
        for _ in range(ITERATIONS_PER_REFRESH):
            if self.messages.empty():
                break
            message = self.messages.get()
            if message == 'end':
                finished = True
            elif isinstance(message, Exception):
                self.iteration_text.set(f'Error: {message}')
                finished = True
            else:
                done, total, best_score, *details = message
                self.scores.append(best_score)
                self.iteration_text.set(f'Iteraciones: {done} de {total}')
                if details:
                    text, solution = details
                    self.solution_text.set(text)

        if self.drawing and solution is not None:
            self.drawing.set_axis_on()
            self.example.draw(self.drawing, solution)
        self.draw_chart()
        if finished:
            self.pending_read = None
            self.start_button.enable(True)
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
        root.geometry('920x600')
        root.minsize(760, 540)
        self.root = root
        self.screen = None
        self.show_selection(BITS)

    def show_selection(self, group):
        self.show(SelectionScreen(self.root, group, self.show_execution))

    def show_execution(self, number):
        example = EXAMPLES[number]
        logger.info('Ejemplo seleccionado: %d. %s (%s)',
                    number, example.title, example.group)
        # Going back returns to the group of this example
        self.show(ExecutionScreen(
            self.root, number,
            lambda: self.show_selection(example.group)))

    def show(self, screen):
        if self.screen:
            self.screen.destroy()
        self.screen = screen
        screen.pack(fill='both', expand=True)


if __name__ == '__main__':
    setup_logging()
    logger.info('Aplicación iniciada')
    window = tk.Tk()
    GeneticApp(window)
    try:
        window.mainloop()
    finally:  # Cmd+Q leaves mainloop with an exception
        logger.info('Aplicación cerrada')
