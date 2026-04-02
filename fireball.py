from constants import EMPTY, EMERALD, FIREBALL_MOVE_DELAY


class Fireball:
    def __init__(self, x, y, dx, dy):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.active = True
        self.last_move_time = 0

    def update(self, grid, bags, monsters, current_time):
        if not self.active:
            return []

        events = []

        if current_time - self.last_move_time < FIREBALL_MOVE_DELAY:
            return events

        self.last_move_time = current_time

        nx = self.x + self.dx
        ny = self.y + self.dy

        # map-оос гарвал унтарна
        if ny < 0 or ny >= len(grid) or nx < 0 or nx >= len(grid[0]):
            self.active = False
            return events

        # bag мөргөвөл унтарна
        for bag in bags:
            if not bag.broken and bag.x == nx and bag.y == ny:
                self.active = False
                return events

        cell = grid[ny][nx]

        # DIRT руу орвол ухаж явахгүй, унтарна
        if cell not in (EMPTY, EMERALD):
            self.active = False
            return events

        self.x = nx
        self.y = ny

        # monster мөргөвөл ална
        for monster in monsters[:]:
            if monster.x == self.x and monster.y == self.y:
                monsters.remove(monster)
                self.active = False
                events.append(("monster_killed", self.x, self.y))
                return events

        return events