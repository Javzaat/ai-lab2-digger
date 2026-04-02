from constants import EMERALD, EMPTY, DIRT


class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.score = 0
        self.emerald_streak = 0
        self.last_move_time = 0
        self.facing = (1, 0)

    def _bag_at(self, bags, x, y, only_unbroken=True):
        if not bags:
            return None
        for bag in bags:
            if bag.x == x and bag.y == y:
                if only_unbroken and bag.broken:
                    continue
                return bag
        return None

    def try_move(self, dx, dy, grid, bags=None):
        if dx == 0 and dy == 0:
            return False, False

        new_x = self.x + dx
        new_y = self.y + dy

        if new_y < 0 or new_y >= len(grid) or new_x < 0 or new_x >= len(grid[0]):
            return False, False

        pushed_bag = False

        # UNBROKEN BAG push logic
        target_bag = self._bag_at(bags, new_x, new_y, only_unbroken=True)
        if target_bag is not None:
            # зөвхөн зүүн/баруун талаас түлхэнэ
            if dy != 0:
                return False, False

            bag_next_x = target_bag.x + dx
            bag_next_y = target_bag.y

            if bag_next_y < 0 or bag_next_y >= len(grid) or bag_next_x < 0 or bag_next_x >= len(grid[0]):
                return False, False

            # цаана нь өөр unbroken bag байж болохгүй
            next_bag = self._bag_at(bags, bag_next_x, bag_next_y, only_unbroken=True)
            if next_bag is not None:
                return False, False

            # bag-ийн цаад нүд EMPTY эсвэл DIRT байж болно
            if grid[bag_next_y][bag_next_x] not in (EMPTY, DIRT):
                return False, False

            # PUSH
            target_bag.x = bag_next_x
            target_bag.y = bag_next_y

            # bag түлхэгдсэн нүд DIRT байсан бол tunnel болгоно
            if grid[bag_next_y][bag_next_x] == DIRT:
                grid[bag_next_y][bag_next_x] = EMPTY

            pushed_bag = True

        target = grid[new_y][new_x]

        self.x = new_x
        self.y = new_y
        self.facing = (dx, dy)

        if target == EMERALD:
            self.score += 25
            self.emerald_streak += 1
            if self.emerald_streak == 8:
                self.score += 250
                self.emerald_streak = 0
        else:
            self.emerald_streak = 0

        if target in (DIRT, EMERALD):
            grid[new_y][new_x] = EMPTY

        return True, pushed_bag