from constants import DIRT, EMPTY, EMERALD

ROWS = 12
COLS = 18
MAX_LEVEL = 5


def carve_h(grid, y, x1, x2):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        grid[y][x] = EMPTY


def carve_v(grid, x, y1, y2):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        grid[y][x] = EMPTY


def apply_emeralds(grid, coords):
    for x, y in coords:
        if 0 <= x < COLS and 0 <= y < ROWS:
            grid[y][x] = EMERALD


def cleanup_safe_cells(grid, safe_cells, bag_positions):
    bag_set = set(bag_positions)

    for x, y in safe_cells:
        if 0 <= x < COLS and 0 <= y < ROWS:
            if grid[y][x] == EMERALD:
                grid[y][x] = EMPTY
            if (x, y) in bag_set:
                bag_set.remove((x, y))

    return list(bag_set)


def clear_spawn_corridor_bags(bag_positions, monster_starts):
    blocked = set()

    for x, y in monster_starts:
        for i in range(7):
            if x == 0:
                blocked.add((x + i, y))
            elif x == COLS - 1:
                blocked.add((x - i, y))
            else:
                blocked.add((x, y))

        for i in range(4):
            blocked.add((x, min(ROWS - 1, y + i)))
            blocked.add((x, max(0, y - i)))

    return [pos for pos in bag_positions if pos not in blocked]


def base_grid():
    return [[DIRT for _ in range(COLS)] for _ in range(ROWS)]


# ---------------------------
# HUMAN CAMPAIGN: 5 LEVELS
# ---------------------------
def make_campaign_level_1():
    grid = base_grid()

    carve_h(grid, 0, 0, 17)
    carve_v(grid, 0, 0, 10)
    carve_h(grid, 10, 0, 17)
    carve_v(grid, 5, 3, 10)
    carve_v(grid, 11, 2, 10)
    carve_h(grid, 4, 2, 9)
    carve_h(grid, 7, 5, 14)

    apply_emeralds(grid, [
        (3, 2), (4, 2), (5, 2),
        (3, 3), (4, 3),
        (7, 4), (8, 4),
        (7, 7), (8, 7),
        (13, 5), (14, 5),
    ])

    bag_positions = [
        (6, 2), (10, 4), (8, 8)
    ]

    player_start = (5, 10)
    monster_starts = [(17, 2)]

    bag_positions = cleanup_safe_cells(
        grid,
        [
            player_start,
            (17, 2), (16, 2), (15, 2), (14, 2), (13, 2), (12, 2), (11, 2),
            (5, 10), (4, 10), (3, 10),
        ],
        bag_positions,
    )

    return grid, player_start, monster_starts, bag_positions


def make_campaign_level_2():
    grid = base_grid()

    carve_h(grid, 0, 0, 17)
    carve_v(grid, 0, 0, 10)
    carve_h(grid, 10, 0, 17)
    carve_v(grid, 6, 2, 10)
    carve_v(grid, 12, 1, 10)
    carve_h(grid, 3, 2, 8)
    carve_h(grid, 6, 6, 15)
    carve_h(grid, 2, 12, 17)

    apply_emeralds(grid, [
        (2, 8), (3, 8), (4, 8),
        (7, 3), (8, 3),
        (9, 6), (10, 6),
        (13, 4), (14, 4), (15, 4),
        (13, 5), (14, 5),
    ])

    bag_positions = [
        (4, 3), (9, 4), (13, 3), (8, 8)
    ]

    player_start = (6, 10)
    monster_starts = [(17, 2), (0, 4)]

    bag_positions = cleanup_safe_cells(
        grid,
        [
            player_start,
            (17, 2), (16, 2), (15, 2), (14, 2), (13, 2), (12, 2), (11, 2),
            (0, 4), (1, 4), (2, 4), (3, 4), (4, 4),
            (6, 10), (5, 10), (4, 10),
        ],
        bag_positions,
    )

    return grid, player_start, monster_starts, bag_positions


def make_campaign_level_3():
    grid = base_grid()

    carve_h(grid, 0, 0, 17)
    carve_v(grid, 0, 0, 10)
    carve_h(grid, 10, 0, 17)
    carve_v(grid, 5, 2, 10)
    carve_v(grid, 11, 0, 10)
    carve_h(grid, 4, 2, 10)
    carve_h(grid, 7, 5, 15)
    carve_h(grid, 2, 11, 17)
    carve_h(grid, 8, 11, 16)

    apply_emeralds(grid, [
        (3, 2), (4, 2), (5, 2),
        (3, 3), (4, 3), (5, 3),
        (7, 5), (8, 5), (9, 5),
        (13, 5), (14, 5), (15, 5),
        (13, 6), (14, 6),
        (2, 8), (3, 8), (14, 8),
    ])

    bag_positions = [
        (6, 1), (9, 3), (13, 4), (8, 8)
    ]

    player_start = (5, 10)
    monster_starts = [(17, 2), (0, 5)]

    bag_positions = cleanup_safe_cells(
        grid,
        [
            player_start,
            (17, 2), (16, 2), (15, 2), (14, 2), (13, 2), (12, 2), (11, 2),
            (0, 5), (1, 5), (2, 5), (3, 5), (4, 5),
        ],
        bag_positions,
    )

    return grid, player_start, monster_starts, bag_positions


def make_campaign_level_4():
    grid = base_grid()

    carve_h(grid, 0, 0, 17)
    carve_v(grid, 0, 0, 10)
    carve_h(grid, 10, 0, 17)
    carve_v(grid, 4, 2, 10)
    carve_v(grid, 8, 1, 10)
    carve_v(grid, 13, 2, 10)
    carve_h(grid, 3, 2, 8)
    carve_h(grid, 6, 4, 13)
    carve_h(grid, 8, 8, 16)
    carve_h(grid, 2, 13, 17)

    apply_emeralds(grid, [
        (2, 8), (3, 8),
        (5, 3), (6, 3), (7, 3),
        (6, 6), (7, 6), (8, 6),
        (10, 6), (11, 6), (12, 6),
        (14, 4), (15, 4),
        (14, 8), (15, 8),
    ])

    bag_positions = [
        (5, 2), (9, 4), (12, 4), (9, 8), (14, 3)
    ]

    player_start = (4, 10)
    monster_starts = [(17, 2), (0, 4), (17, 8)]

    bag_positions = cleanup_safe_cells(
        grid,
        [
            player_start,
            (17, 2), (16, 2), (15, 2), (14, 2), (13, 2), (12, 2), (11, 2),
            (0, 4), (1, 4), (2, 4), (3, 4), (4, 4),
            (17, 8), (16, 8), (15, 8), (14, 8), (13, 8), (12, 8),
        ],
        bag_positions,
    )

    return grid, player_start, monster_starts, bag_positions


def make_campaign_level_5():
    grid = base_grid()

    carve_h(grid, 0, 0, 17)
    carve_v(grid, 0, 0, 10)
    carve_h(grid, 10, 0, 17)
    carve_v(grid, 4, 2, 10)
    carve_v(grid, 8, 1, 10)
    carve_v(grid, 12, 1, 10)
    carve_h(grid, 2, 8, 17)
    carve_h(grid, 4, 2, 12)
    carve_h(grid, 7, 4, 15)
    carve_h(grid, 8, 8, 16)

    apply_emeralds(grid, [
        (3, 3), (4, 3), (5, 3),
        (6, 4), (7, 4),
        (9, 2), (10, 2), (11, 2),
        (9, 7), (10, 7), (11, 7),
        (13, 4), (14, 4), (15, 4),
        (13, 8), (14, 8), (15, 8),
    ])

    bag_positions = [
        (5, 2), (9, 3), (11, 5), (7, 8), (14, 4)
    ]

    player_start = (4, 10)
    monster_starts = [(17, 2), (0, 4), (17, 8)]

    bag_positions = cleanup_safe_cells(
        grid,
        [
            player_start,
            (17, 2), (16, 2), (15, 2), (14, 2), (13, 2), (12, 2), (11, 2),
            (0, 4), (1, 4), (2, 4), (3, 4), (4, 4),
            (17, 8), (16, 8), (15, 8), (14, 8), (13, 8), (12, 8),
        ],
        bag_positions,
    )

    return grid, player_start, monster_starts, bag_positions


# ---------------------------
# AGENT BENCHMARK: 1 MAP
# ---------------------------
def make_benchmark_level():
    grid = base_grid()

    # Main outer routes
    carve_h(grid, 0, 0, 17)
    carve_v(grid, 0, 0, 10)
    carve_h(grid, 10, 0, 17)

    # Vertical connectors
    carve_v(grid, 5, 2, 10)
    carve_v(grid, 9, 1, 10)
    carve_v(grid, 13, 2, 10)

    # Horizontal connectors
    carve_h(grid, 3, 2, 9)
    carve_h(grid, 6, 5, 13)
    carve_h(grid, 8, 9, 16)
    carve_h(grid, 2, 13, 17)

    # Hard but solvable
    apply_emeralds(grid, [
        (3, 2), (4, 2), (5, 2),
        (3, 3), (4, 3),
        (7, 3), (8, 3),
        (6, 6), (7, 6), (8, 6),
        (10, 6), (11, 6), (12, 6),
        (14, 4), (15, 4),
        (14, 8), (15, 8),
    ])

    bag_positions = [
        (6, 2),
        (10, 4),
        (8, 8),
    ]

    player_start = (5, 10)
    monster_starts = [
        (17, 2),
        (0, 4),
    ]

    bag_positions = cleanup_safe_cells(
        grid,
        [
            player_start,
            (17, 2), (16, 2), (15, 2), (14, 2), (13, 2), (12, 2), (11, 2),
            (0, 4), (1, 4), (2, 4), (3, 4), (4, 4),
            (5, 10), (4, 10), (3, 10),
        ],
        bag_positions,
    )

    return grid, player_start, monster_starts, bag_positions


# ---------------------------
# PUBLIC API
# ---------------------------
def get_campaign_level(level):
    level = max(1, min(level, MAX_LEVEL))

    if level == 1:
        grid, player_start, monster_starts, bag_positions = make_campaign_level_1()
    elif level == 2:
        grid, player_start, monster_starts, bag_positions = make_campaign_level_2()
    elif level == 3:
        grid, player_start, monster_starts, bag_positions = make_campaign_level_3()
    elif level == 4:
        grid, player_start, monster_starts, bag_positions = make_campaign_level_4()
    else:
        grid, player_start, monster_starts, bag_positions = make_campaign_level_5()

    bag_positions = cleanup_safe_cells(grid, [player_start] + monster_starts, bag_positions)
    bag_positions = clear_spawn_corridor_bags(bag_positions, monster_starts)

    return grid, player_start, monster_starts, bag_positions


def get_benchmark_level():
    grid, player_start, monster_starts, bag_positions = make_benchmark_level()
    bag_positions = cleanup_safe_cells(grid, [player_start] + monster_starts, bag_positions)
    bag_positions = clear_spawn_corridor_bags(bag_positions, monster_starts)
    return grid, player_start, monster_starts, bag_positions