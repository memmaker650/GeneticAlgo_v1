"""Drawings of the solutions, made on a matplotlib chart (axes)."""
import numpy as np

BLUE, RED = '#1a6fd4', '#d43a2f'


def prepare(axes, title):
    axes.clear()
    axes.set_title(title, fontsize=11)
    axes.set_xticks([])
    axes.set_yticks([])


# ***** Eight queens *****

def draw_board(axes, rows):
    """rows[i] is the row of the queen in column i. Attacked ones are red."""
    prepare(axes, 'Tablero (en rojo, reinas atacadas)')
    size = len(rows)
    columns = np.arange(size)
    axes.imshow(np.add.outer(columns, columns) % 2, cmap='Greys',
                vmin=0, vmax=3)

    for column, row in enumerate(rows):
        row_gap = np.abs(rows - row)
        attacked = (row_gap == 0) | (row_gap == np.abs(columns - column))
        attacked[column] = False  # A queen does not attack itself
        axes.text(column, row, '♛', ha='center', va='center', fontsize=22,
                  color=RED if attacked.any() else 'black')

    axes.set_xticks(columns, columns + 1)
    axes.set_yticks(columns, columns + 1)
    axes.tick_params(length=0)


# ***** Map of the peninsula *****

MAP_COLORS = ('#e4685d', '#5fb36b', '#5b8def', '#f2c94c')

# Simplified outlines (longitude, latitude). Neighbors share their points
OUTLINES = {
    'Galicia': ('GAL', [
        (-7.03, 43.55), (-6.8, 42.9), (-7.0, 41.95), (-8.87, 41.88),
        (-8.9, 42.6), (-9.25, 43.0), (-8.4, 43.4), (-7.7, 43.78)]),
    'Asturias': ('AST', [
        (-7.03, 43.55), (-5.85, 43.65), (-4.5, 43.4), (-4.8, 43.15),
        (-6.8, 42.9)]),
    'Cantabria': ('CAN', [
        (-4.5, 43.4), (-3.8, 43.5), (-3.15, 43.35), (-3.4, 43.12),
        (-4.0, 42.8), (-4.8, 43.15)]),
    'País Vasco': ('PV', [
        (-3.15, 43.35), (-1.78, 43.35), (-2.4, 42.5), (-2.9, 42.6),
        (-3.4, 43.12)]),
    'Navarra': ('NAV', [
        (-1.78, 43.35), (-0.75, 42.95), (-1.7, 42.1), (-2.4, 42.5)]),
    'La Rioja': ('RIO', [
        (-2.9, 42.6), (-2.4, 42.5), (-1.7, 42.1), (-1.85, 41.9),
        (-3.0, 42.05)]),
    'Aragón': ('ARA', [
        (-1.7, 42.1), (-0.75, 42.95), (0.0, 42.7), (0.7, 42.7),
        (0.35, 41.5), (0.2, 40.73), (-0.3, 40.3), (-1.15, 40.0),
        (-1.6, 40.5), (-2.0, 41.1), (-1.85, 41.9)]),
    'Cataluña': ('CAT', [
        (0.7, 42.7), (1.45, 42.5), (3.2, 42.4), (3.2, 41.9), (2.1, 41.3),
        (0.9, 41.0), (0.85, 40.7), (0.52, 40.52), (0.2, 40.73),
        (0.35, 41.5)]),
    'Castilla y León': ('CyL', [
        (-6.8, 42.9), (-4.8, 43.15), (-4.0, 42.8), (-3.4, 43.12),
        (-2.9, 42.6), (-3.0, 42.05), (-1.85, 41.9), (-2.0, 41.1),
        (-3.4, 41.1), (-4.1, 40.75), (-4.4, 40.2), (-5.35, 40.1),
        (-6.85, 40.25), (-6.8, 41.0), (-6.2, 41.6), (-6.55, 41.95),
        (-7.0, 41.95)]),
    'Madrid': ('MAD', [
        (-3.4, 41.1), (-3.1, 40.5), (-3.1, 40.05), (-3.6, 40.0),
        (-4.4, 40.2), (-4.1, 40.75)]),
    'Castilla-La Mancha': ('CLM', [
        (-2.0, 41.1), (-1.6, 40.5), (-1.15, 40.0), (-1.2, 39.4),
        (-1.0, 38.65), (-1.6, 38.4), (-2.4, 38.05), (-3.5, 38.4),
        (-5.05, 38.7), (-4.95, 39.4), (-5.35, 40.1), (-4.4, 40.2),
        (-3.6, 40.0), (-3.1, 40.05), (-3.1, 40.5), (-3.4, 41.1)]),
    'C. Valenciana': ('CV', [
        (0.52, 40.52), (-0.05, 39.5), (0.2, 38.75), (-0.5, 38.3),
        (-0.76, 37.85), (-1.0, 38.65), (-1.2, 39.4), (-1.15, 40.0),
        (-0.3, 40.3), (0.2, 40.73)]),
    'Murcia': ('MUR', [
        (-1.0, 38.65), (-0.76, 37.85), (-0.7, 37.6), (-1.65, 37.38),
        (-2.4, 38.05), (-1.6, 38.4)]),
    'Andalucía': ('AND', [
        (-2.4, 38.05), (-1.65, 37.38), (-2.2, 36.75), (-4.4, 36.7),
        (-5.6, 36.05), (-6.35, 36.75), (-7.4, 37.2), (-7.1, 38.15),
        (-6.0, 38.0), (-5.05, 38.7), (-3.5, 38.4)]),
    'Extremadura': ('EXT', [
        (-7.1, 38.15), (-7.0, 39.0), (-7.5, 39.65), (-6.85, 40.25),
        (-5.35, 40.1), (-4.95, 39.4), (-5.05, 38.7), (-6.0, 38.0)]),
}


def center(points):
    # Center of mass of the outline
    x, y = np.array(points).T
    next_x, next_y = np.roll(x, -1), np.roll(y, -1)
    cross = x * next_y - next_x * y
    return (((x + next_x) * cross).sum() / (3 * cross.sum()),
            ((y + next_y) * cross).sum() / (3 * cross.sum()))


def draw_map(axes, region_colors):
    """region_colors has the color number of each region, by name."""
    prepare(axes, 'Mapa (contornos simplificados)')
    for region, (short_name, points) in OUTLINES.items():
        axes.fill(*zip(*points), edgecolor='white', linewidth=1.5,
                  facecolor=MAP_COLORS[region_colors[region]])
        axes.text(*center(points), short_name, ha='center', va='center',
                  fontsize=8)
    # At this latitude a degree of longitude is shorter than one of latitude
    axes.set_aspect(1 / np.cos(np.radians(40)))
    axes.set_frame_on(False)


# ***** Travelling salesman *****

def draw_route(axes, solution):
    """solution is (cities, route): their places and the visiting order."""
    cities, route = solution
    prepare(axes, 'Ruta (en rojo, la ciudad 1)')
    path = cities[np.append(route, route[0])]
    axes.plot(path[:, 0], path[:, 1], color=BLUE, linewidth=1.5, zorder=1)
    axes.scatter(cities[:, 0], cities[:, 1], s=190, zorder=2,
                 color=[RED] + [BLUE] * (len(cities) - 1))
    for number, (x, y) in enumerate(cities, start=1):
        axes.text(x, y, str(number), ha='center', va='center', color='white',
                  fontsize=8, fontweight='bold', zorder=3)
    axes.set_xlim(-6, 106)
    axes.set_ylim(-6, 106)
    axes.set_aspect('equal')
