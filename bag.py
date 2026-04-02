from constants import EMPTY, BAG_FALL_DELAY


class Bag:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.is_falling = False
        self.fall_distance = 0
        self.broken = False
        self.last_fall_time = 0

    def can_fall(self, grid, bags, player, monsters):
        below_y = self.y + 1
        if below_y >= len(grid):
            return False

        # доор өөр bag байвал унахгүй
        for bag in bags:
            if bag is self:
                continue
            if not bag.broken and bag.x == self.x and bag.y == below_y:
                return False

        # доор player/monster байвал ч унаж болно, crush logic дараа шалгана
        if grid[below_y][self.x] != EMPTY:
            return False

        return True

    def update(self, grid, bags, player, monsters, current_time):
        if self.broken:
            return []

        events = []

        if current_time - self.last_fall_time < BAG_FALL_DELAY:
            return events

        self.last_fall_time = current_time

        if self.can_fall(grid, bags, player, monsters):
            self.is_falling = True
            self.y += 1
            self.fall_distance += 1
            events.append(("fell", self.x, self.y))
            return events

        # falling байгаад зогссон бол хагарна
        if self.is_falling:
            if self.fall_distance >= 1:
                self.broken = True
                events.append(("broken", self.x, self.y))
            self.is_falling = False
            self.fall_distance = 0

        return events