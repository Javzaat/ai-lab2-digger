from constants import EMPTY, DIRT, EMERALD


class Monster:
    def __init__(self, x, y, kind="nobbin", hobbin_after_ms=7000):
        self.x = x
        self.y = y
        self.kind = kind
        self.last_move_time = 0
        self.spawn_time = 0
        self.hobbin_after_ms = hobbin_after_ms

    def is_hobbin(self, current_time):
        if self.kind == "hobbin":
            return True
        if self.spawn_time == 0:
            return False
        return (current_time - self.spawn_time) >= self.hobbin_after_ms

    def update_kind(self, current_time):
        if self.kind == "nobbin" and self.is_hobbin(current_time):
            self.kind = "hobbin"

    def has_unbroken_bag(self, bags, x, y):
        for bag in bags:
            if not bag.broken and bag.x == x and bag.y == y:
                return True
        return False

    def can_enter_cell(self, grid, bags, nx, ny):
        if self.has_unbroken_bag(bags, nx, ny):
            return False

        cell = grid[ny][nx]

        if self.kind == "nobbin":
            return cell in (EMPTY, EMERALD)
        else:
            return cell in (EMPTY, DIRT, EMERALD)

    def move_toward_player(self, player, grid, bags, current_time):
        self.update_kind(current_time)

        candidates = []

        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nx = self.x + dx
            ny = self.y + dy

            if ny < 0 or ny >= len(grid) or nx < 0 or nx >= len(grid[0]):
                continue

            if not self.can_enter_cell(grid, bags, nx, ny):
                continue

            distance = abs(player.x - nx) + abs(player.y - ny)
            dig_penalty = 0
            if self.kind == "hobbin" and grid[ny][nx] == DIRT:
                dig_penalty = 1

            score = distance + dig_penalty
            candidates.append((score, nx, ny))

        if candidates:
            candidates.sort(key=lambda item: item[0])
            _, best_x, best_y = candidates[0]

            if self.kind == "hobbin" and grid[best_y][best_x] == DIRT:
                grid[best_y][best_x] = EMPTY

            self.x = best_x
            self.y = best_y