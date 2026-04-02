from collections import deque
from constants import EMERALD, DIRT, EMPTY
from search import bfs, dfs, astar, manhattan


class BaseAgent:
    def get_action(self, game):
        return (0, 0)


class HumanAgent(BaseAgent):
    def get_action(self, game):
        return None


class AgentBagHelpers:
    def bag_at(self, game, x, y, only_unbroken=True):
        for bag in game.bags:
            if bag.x == x and bag.y == y:
                if only_unbroken and bag.broken:
                    continue
                return bag
        return None

    def can_push_bag(self, game, px, py, dx, dy):
        if dy != 0:
            return False

        bx = px + dx
        by = py + dy

        bag = self.bag_at(game, bx, by, only_unbroken=True)
        if bag is None:
            return False

        nx = bx + dx
        ny = by

        if not (0 <= ny < len(game.grid) and 0 <= nx < len(game.grid[0])):
            return False

        if self.bag_at(game, nx, ny, only_unbroken=True) is not None:
            return False

        return game.grid[ny][nx] in (EMPTY, DIRT)

    def push_positions(self, game):
        positions = []
        for bag in game.bags:
            if bag.broken:
                continue

            lx, ly = bag.x - 1, bag.y
            rx, ry = bag.x + 1, bag.y

            if 0 <= lx < len(game.grid[0]) and 0 <= ly < len(game.grid):
                if self.can_push_bag(game, lx, ly, 1, 0):
                    positions.append((lx, ly, 1, 0, bag.x, bag.y))

            if 0 <= rx < len(game.grid[0]) and 0 <= ry < len(game.grid):
                if self.can_push_bag(game, rx, ry, -1, 0):
                    positions.append((rx, ry, -1, 0, bag.x, bag.y))

        return positions

    def has_collectible_targets(self, game):
        for row in game.grid:
            for cell in row:
                if cell == EMERALD:
                    return True
        for bag in game.bags:
            if bag.broken:
                return True
        return False

    def monster_positions(self, game):
        return [(m.x, m.y) for m in game.monsters]

    def nearest_monster_distance(self, game, x, y):
        monsters = self.monster_positions(game)
        if not monsters:
            return 999
        return min(manhattan((x, y), pos) for pos in monsters)

    def nearest_hobbin_distance(self, game, x, y):
        hobbins = [(m.x, m.y) for m in game.monsters if m.kind == "hobbin"]
        if not hobbins:
            return 999
        return min(manhattan((x, y), pos) for pos in hobbins)

    def bag_penalty(self, game, x, y):
        penalty = 0
        for bag in game.bags:
            if bag.broken:
                continue
            if x == bag.x and y == bag.y + 1:
                penalty += 9000
            elif x == bag.x and y == bag.y + 2:
                penalty += 1500
            elif abs(x - bag.x) == 1 and y == bag.y + 1:
                penalty += 250
        return penalty

    def valid_moves_with_push(self, game, px, py):
        moves = []
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nx, ny = px + dx, py + dy
            if not (0 <= ny < len(game.grid) and 0 <= nx < len(game.grid[0])):
                continue

            bag = self.bag_at(game, nx, ny, only_unbroken=True)
            if bag is not None:
                if self.can_push_bag(game, px, py, dx, dy):
                    moves.append((dx, dy, nx, ny, True))
                continue

            moves.append((dx, dy, nx, ny, False))
        return moves

    def nearest_emerald_distance(self, game, x, y):
        targets = []
        for yy, row in enumerate(game.grid):
            for xx, cell in enumerate(row):
                if cell == EMERALD:
                    targets.append((xx, yy))
        if not targets:
            return 999
        return min(manhattan((x, y), t) for t in targets)

    def nearest_broken_gold_distance(self, game, x, y):
        targets = [(b.x, b.y) for b in game.bags if b.broken]
        if not targets:
            return 999
        return min(manhattan((x, y), t) for t in targets)

    def nearest_push_position_distance(self, game, x, y):
        targets = [(tx, ty) for tx, ty, _, _, _, _ in self.push_positions(game)]
        if not targets:
            return 999
        return min(manhattan((x, y), t) for t in targets)

    def local_dead_end_penalty(self, game, x, y):
        free_neighbors = 0
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nx, ny = x + dx, y + dy
            if not (0 <= ny < len(game.grid) and 0 <= nx < len(game.grid[0])):
                continue
            if self.bag_at(game, nx, ny, only_unbroken=True) is not None:
                continue
            free_neighbors += 1
        return 80 if free_neighbors <= 1 else 0

    def is_safe_step(self, game, x, y, algorithm_name="astar"):
        md = self.nearest_monster_distance(game, x, y)
        hd = self.nearest_hobbin_distance(game, x, y)

        if algorithm_name == "bfs":
            if md <= 4:
                return False
        elif algorithm_name == "dfs":
            if md <= 3:
                return False
        elif algorithm_name == "reflex":
            if md <= 3:
                return False
        else:
            if md <= 2:
                return False

        if hd <= 2:
            return False

        for bag in game.bags:
            if bag.broken:
                continue
            if (x, y) == (bag.x, bag.y + 1):
                return False
            if (x, y) == (bag.x, bag.y + 2):
                return False

        return True

    def search_path(self, game, start, goal, algorithm="astar"):
        monsters = self.monster_positions(game)
        if algorithm == "bfs":
            return bfs(game.grid, start, goal, monsters, game.bags)
        if algorithm == "dfs":
            return dfs(game.grid, start, goal, monsters, game.bags)
        return astar(game.grid, start, goal, monsters, game.bags)

    def plan_push_move(self, game, algorithm="astar"):
        px, py = game.player.x, game.player.y
        push_targets = self.push_positions(game)

        if not push_targets:
            return None

        for tx, ty, pdx, pdy, _, _ in push_targets:
            if (px, py) == (tx, ty):
                return (pdx, pdy)

        best_move = None
        best_cost = None

        for tx, ty, _, _, _, _ in push_targets:
            path = self.search_path(game, (px, py), (tx, ty), algorithm)
            if not path:
                continue

            nx, ny = path[0]
            dx = nx - px
            dy = ny - py
            if abs(dx) + abs(dy) != 1:
                continue

            if not self.is_safe_step(game, nx, ny, algorithm):
                continue

            cost = len(path)
            if best_cost is None or cost < best_cost:
                best_cost = cost
                best_move = (dx, dy)

        return best_move

    def goal_targets(self, game):
        targets = []
        for y, row in enumerate(game.grid):
            for x, cell in enumerate(row):
                if cell == EMERALD:
                    targets.append((x, y))
        for bag in game.bags:
            if bag.broken:
                targets.append((bag.x, bag.y))
        return targets

    def choose_best_safe_goal_move(self, game, algorithm="astar"):
        px, py = game.player.x, game.player.y
        monsters = self.monster_positions(game)
        targets = self.goal_targets(game)

        if not targets:
            return None

        broken_gold = {(b.x, b.y) for b in game.bags if b.broken}
        best = None
        best_move = None

        for goal in targets:
            path = self.search_path(game, (px, py), goal, algorithm)
            if not path:
                continue

            nx, ny = path[0]
            dx = nx - px
            dy = ny - py
            if abs(dx) + abs(dy) != 1:
                continue

            if not self.is_safe_step(game, nx, ny, algorithm):
                continue

            path_len = len(path)
            md_goal = 999 if not monsters else min(manhattan(goal, m) for m in monsters)

            value_bonus = 0
            if goal in broken_gold:
                value_bonus -= 4

            score = path_len + max(0, 5 - md_goal) * 3 + value_bonus

            if best is None or score < best:
                best = score
                best_move = (dx, dy)

        return best_move

    def generic_survival_move(self, game, history, last_action, algorithm_name="astar"):
        px, py = game.player.x, game.player.y
        prev_pos = history[-1] if history else None

        candidates = []
        for dx, dy, nx, ny, is_push in self.valid_moves_with_push(game, px, py):
            score = 0

            md = self.nearest_monster_distance(game, nx, ny)
            hd = self.nearest_hobbin_distance(game, nx, ny)

            score += md * 40
            score += hd * 30

            if game.grid[ny][nx] == DIRT:
                score += 6

            if is_push and md >= 5:
                score += 15

            score -= self.bag_penalty(game, nx, ny)
            score -= self.local_dead_end_penalty(game, nx, ny)

            if prev_pos is not None and (nx, ny) == prev_pos:
                score -= 200

            repeats = sum(1 for p in history if p == (nx, ny))
            score -= repeats * 45

            if (dx, dy) == last_action:
                score += 8

            if not self.is_safe_step(game, nx, ny, algorithm_name):
                score -= 5000

            candidates.append((score, dx, dy))

        if not candidates:
            return (0, 0)

        candidates.sort(reverse=True)
        return (candidates[0][1], candidates[0][2])


class ReflexAgent(BaseAgent, AgentBagHelpers):
    def __init__(self):
        self.history = deque(maxlen=30)
        self.last_action = (0, 0)

    def get_action(self, game):
        px, py = game.player.x, game.player.y

        if self.nearest_monster_distance(game, px, py) <= 4:
            move = self.generic_survival_move(game, self.history, self.last_action, "reflex")
            self.history.append((px, py))
            self.last_action = move
            return move

        move = self.choose_best_safe_goal_move(game, "astar")
        if move is None:
            move = self.plan_push_move(game, "astar")
        if move is None:
            move = self.generic_survival_move(game, self.history, self.last_action, "reflex")

        self.history.append((px, py))
        self.last_action = move
        return move


class GoalAgent(BaseAgent, AgentBagHelpers):
    def __init__(self, algorithm_name="bfs"):
        self.algorithm_name = algorithm_name
        self.history = deque(maxlen=35)
        self.last_action = (0, 0)

    def get_action(self, game):
        px, py = game.player.x, game.player.y

        danger_threshold = 5 if self.algorithm_name == "bfs" else 4 if self.algorithm_name == "dfs" else 3
        if self.nearest_monster_distance(game, px, py) <= danger_threshold:
            move = self.generic_survival_move(game, self.history, self.last_action, self.algorithm_name)
            self.history.append((px, py))
            self.last_action = move
            return move

        move = self.choose_best_safe_goal_move(game, self.algorithm_name)
        if move is None:
            move = self.plan_push_move(game, self.algorithm_name)
        if move is None:
            move = self.generic_survival_move(game, self.history, self.last_action, self.algorithm_name)

        self.history.append((px, py))
        self.last_action = move
        return move


class UtilityAgent(BaseAgent, AgentBagHelpers):
    def __init__(self):
        self.history = deque(maxlen=35)
        self.last_action = (0, 0)

    def evaluate_move(self, game, px, py, nx, ny, dx, dy, is_push):
        score = 0

        if is_push or self.can_push_bag(game, px, py, dx, dy):
            score += 80

        if game.grid[ny][nx] == EMERALD:
            score += 340

        for bag in game.bags:
            if bag.broken and bag.x == nx and bag.y == ny:
                score += 800

        em_dist = self.nearest_emerald_distance(game, nx, ny)
        if em_dist < 999:
            score += max(0, 120 - em_dist * 10)

        gold_dist = self.nearest_broken_gold_distance(game, nx, ny)
        if gold_dist < 999:
            score += max(0, 240 - gold_dist * 18)

        push_dist = self.nearest_push_position_distance(game, nx, ny)
        if push_dist < 999 and gold_dist == 999 and em_dist == 999:
            score += max(0, 180 - push_dist * 14)

        if game.grid[ny][nx] == DIRT:
            score += 14

        md = self.nearest_monster_distance(game, nx, ny)
        hd = self.nearest_hobbin_distance(game, nx, ny)

        if md == 0:
            score -= 100000
        elif md == 1:
            score -= 4000
        elif md == 2:
            score -= 1400
        elif md == 3:
            score -= 300
        else:
            score += min(md * 10, 60)

        if hd == 1:
            score -= 4500
        elif hd == 2:
            score -= 1800
        elif hd == 3:
            score -= 400

        score -= self.bag_penalty(game, nx, ny)
        score -= self.local_dead_end_penalty(game, nx, ny)

        prev_pos = self.history[-1] if self.history else None
        if prev_pos is not None and (nx, ny) == prev_pos:
            score -= 240

        repeats = sum(1 for p in self.history if p == (nx, ny))
        score -= repeats * 50

        if (dx, dy) == self.last_action:
            score += 10

        if not self.is_safe_step(game, nx, ny, "astar"):
            score -= 6000

        return score

    def get_action(self, game):
        px, py = game.player.x, game.player.y

        if self.nearest_monster_distance(game, px, py) <= 4:
            move = self.generic_survival_move(game, self.history, self.last_action, "astar")
            self.history.append((px, py))
            self.last_action = move
            return move

        if not self.has_collectible_targets(game):
            move = self.plan_push_move(game, "astar")
            if move is None:
                move = self.generic_survival_move(game, self.history, self.last_action, "astar")
            self.history.append((px, py))
            self.last_action = move
            return move

        moves = self.valid_moves_with_push(game, px, py)
        if not moves:
            return (0, 0)

        best_move = None
        best_score = -10**9

        for dx, dy, nx, ny, is_push in moves:
            score = self.evaluate_move(game, px, py, nx, ny, dx, dy, is_push)
            if score > best_score:
                best_score = score
                best_move = (dx, dy)

        if best_move is None:
            best_move = self.generic_survival_move(game, self.history, self.last_action, "astar")

        self.history.append((px, py))
        self.last_action = best_move
        return best_move


def create_agent(mode_name):
    mode = mode_name.lower()

    if mode == "human":
        return HumanAgent()
    if mode == "reflex":
        return ReflexAgent()
    if mode == "bfs":
        return GoalAgent("bfs")
    if mode == "dfs":
        return GoalAgent("dfs")
    if mode == "astar":
        return GoalAgent("astar")
    if mode == "utility":
        return UtilityAgent()

    return HumanAgent()