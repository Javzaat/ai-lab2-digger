from collections import deque
import heapq
from constants import DIRT, EMPTY, EMERALD


def bag_blocks_cell(bags, x, y):
    if not bags:
        return False
    for bag in bags:
        if not bag.broken and bag.x == x and bag.y == y:
            return True
    return False


def is_walkable_for_agent(grid, x, y, bags=None):
    if bag_blocks_cell(bags, x, y):
        return False

    cell = grid[y][x]
    return cell in (DIRT, EMPTY, EMERALD)


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def bag_danger_penalty(pos, bags):
    if not bags:
        return 0

    x, y = pos
    penalty = 0

    for bag in bags:
        if bag.broken:
            continue

        if x == bag.x and y == bag.y + 1:
            penalty += 9000
        elif x == bag.x and y == bag.y + 2:
            penalty += 1500
        elif abs(x - bag.x) == 1 and y == bag.y + 1:
            penalty += 250

    return penalty


def monster_danger_penalty(pos, monster_positions):
    if not monster_positions:
        return 0

    dmin = min(manhattan(pos, mpos) for mpos in monster_positions)

    if dmin == 0:
        return 100000
    if dmin == 1:
        return 5000
    if dmin == 2:
        return 1400
    if dmin == 3:
        return 300
    if dmin == 4:
        return 80
    return 0


def danger_penalty(pos, monster_positions=None, bags=None):
    return monster_danger_penalty(pos, monster_positions or []) + bag_danger_penalty(pos, bags or [])


def get_neighbors(pos, grid, bags=None):
    x, y = pos
    neighbors = []

    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nx, ny = x + dx, y + dy

        if ny < 0 or ny >= len(grid) or nx < 0 or nx >= len(grid[0]):
            continue

        if not is_walkable_for_agent(grid, nx, ny, bags):
            continue

        neighbors.append((nx, ny))

    return neighbors


def reconstruct_path(parent, start, goal):
    if goal not in parent and goal != start:
        return []

    path = []
    current = goal

    while current != start:
        path.append(current)
        current = parent[current]

    path.reverse()
    return path


def bfs(grid, start, goal, monster_positions=None, bags=None):
    queue = deque([start])
    visited = {start}
    parent = {}

    while queue:
        current = queue.popleft()

        if current == goal:
            return reconstruct_path(parent, start, goal)

        neighbors = get_neighbors(current, grid, bags)
        neighbors.sort(key=lambda n: danger_penalty(n, monster_positions, bags))

        for neighbor in neighbors:
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

    return []


def dfs(grid, start, goal, monster_positions=None, bags=None):
    stack = [start]
    visited = set()
    parent = {}

    while stack:
        current = stack.pop()

        if current in visited:
            continue
        visited.add(current)

        if current == goal:
            return reconstruct_path(parent, start, goal)

        neighbors = get_neighbors(current, grid, bags)
        neighbors.sort(key=lambda n: (danger_penalty(n, monster_positions, bags), manhattan(n, goal)))

        for neighbor in reversed(neighbors):
            if neighbor not in visited:
                if neighbor not in parent:
                    parent[neighbor] = current
                stack.append(neighbor)

    return []


def astar(grid, start, goal, monster_positions=None, bags=None):
    open_heap = []
    heapq.heappush(open_heap, (0, start))

    g_cost = {start: 0}
    parent = {}
    closed = set()

    while open_heap:
        _, current = heapq.heappop(open_heap)

        if current in closed:
            continue
        closed.add(current)

        if current == goal:
            return reconstruct_path(parent, start, goal)

        for neighbor in get_neighbors(current, grid, bags):
            step_cost = 1 + danger_penalty(neighbor, monster_positions, bags)
            tentative_g = g_cost[current] + step_cost

            if neighbor not in g_cost or tentative_g < g_cost[neighbor]:
                g_cost[neighbor] = tentative_g
                f_cost = tentative_g + manhattan(neighbor, goal)
                parent[neighbor] = current
                heapq.heappush(open_heap, (f_cost, neighbor))

    return []