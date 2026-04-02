import pygame

from constants import (
    WIDTH, HEIGHT, HUD_HEIGHT, FPS,
    BLACK, WHITE, RED, GREEN, BLUE, YELLOW, ORANGE,
    DIRT_COLOR, TUNNEL_COLOR,
    CELL_SIZE, ROWS, COLS,
    PLAYER_MOVE_DELAY, PLAYER_PUSH_DELAY,
    BASE_MONSTER_MOVE_DELAY, MIN_MONSTER_MOVE_DELAY,
    FIREBALL_COOLDOWN,
    DIRT, EMPTY, EMERALD,
    DIRECTION_KEYS
)
from level import MAX_LEVEL, get_campaign_level, get_benchmark_level
from player import Player
from monster import Monster
from agents import create_agent
from bag import Bag
from fireball import Fireball


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        pygame.display.set_caption("Alt Khaigch ba Mangas")

        self.font = pygame.font.SysFont("Arial", 28, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 18)
        self.menu_font = pygame.font.SysFont("Arial", 24, bold=True)
        self.title_font = pygame.font.SysFont("Arial", 42, bold=True)

        self.running = True
        self.state = "menu_main"

        self.agent_mode = "human"
        self.agent = create_agent(self.agent_mode)

        self.level = 1
        self.total_score = 0
        self.deaths = 0
        self.message = ""

        self.run_start_time = 0
        self.level_start_time = 0
        self.level_complete_timer = 0

        self.final_time_ms = 0
        self.final_deaths = 0
        self.final_mode = "human"
        self.final_score = 0

        self.game_over = False
        self.win = False

        self.grid = []
        self.player = None
        self.monsters = []
        self.bags = []
        self.fireballs = []
        self.last_fire_time = -FIREBALL_COOLDOWN

        # -----------------------------------
        # Benchmark UI settings
        # -----------------------------------
        self.benchmark_agent_options = ["reflex", "bfs", "dfs", "astar", "utility"]
        self.benchmark_agent_index = 0

        self.benchmark_agent_move_delay = 120
        self.benchmark_monster_delay = 320
        self.benchmark_hobbin_after_ms = 6500

        self.benchmark_menu_index = 0
        self.benchmark_menu_items = [
            "agent",
            "agent_delay",
            "monster_delay",
            "hobbin_after",
            "start",
            "back",
        ]

    # -------------------------------------------------
    # Core timing / difficulty
    # -------------------------------------------------
    def get_player_move_delay(self):
        if self.state == "playing_agent":
            return self.benchmark_agent_move_delay
        return PLAYER_MOVE_DELAY

    def get_monster_delay(self):
        if self.state == "playing_agent":
            return self.benchmark_monster_delay

        delay = BASE_MONSTER_MOVE_DELAY - (self.level - 1) * 18
        return max(delay, MIN_MONSTER_MOVE_DELAY + 20)

    def get_hobbin_after_ms(self):
        if self.state == "playing_agent":
            return self.benchmark_hobbin_after_ms
        return max(3200, 7600 - (self.level - 1) * 650)

    # -------------------------------------------------
    # Score / timers
    # -------------------------------------------------
    def award_score(self, points):
        self.player.score += points
        self.total_score = self.player.score

    def total_time_seconds(self):
        if self.run_start_time == 0:
            return 0.0

        if self.state in ("finished_human", "finished_agent"):
            return self.final_time_ms / 1000.0

        return (pygame.time.get_ticks() - self.run_start_time) / 1000.0

    def level_time_seconds(self):
        if self.level_start_time == 0:
            return 0.0
        return (pygame.time.get_ticks() - self.level_start_time) / 1000.0

    # -------------------------------------------------
    # Level loading
    # -------------------------------------------------
    def load_level_data(self):
        if self.state == "playing_human":
            return get_campaign_level(self.level)
        return get_benchmark_level()

    def reset_level(self, initial=False):
        self.grid, player_start, monster_starts, bag_positions = self.load_level_data()

        self.player = Player(*player_start)
        self.player.score = self.total_score

        hobbin_after = self.get_hobbin_after_ms()
        self.monsters = [Monster(x, y, "nobbin", hobbin_after) for x, y in monster_starts]

        current_time = pygame.time.get_ticks()
        for monster in self.monsters:
            monster.spawn_time = current_time

        self.bags = [Bag(x, y) for x, y in bag_positions]
        self.fireballs = []
        self.last_fire_time = -FIREBALL_COOLDOWN

        self.grid[self.player.y][self.player.x] = EMPTY
        for monster in self.monsters:
            self.grid[monster.y][monster.x] = EMPTY

        self.game_over = False
        self.win = False
        self.agent = create_agent(self.agent_mode)
        self.level_complete_timer = 0

        if not initial:
            self.level_start_time = pygame.time.get_ticks()

    # -------------------------------------------------
    # Start flows
    # -------------------------------------------------
    def start_human_campaign(self):
        self.state = "playing_human"
        self.agent_mode = "human"
        self.level = 1
        self.total_score = 0
        self.deaths = 0
        self.message = ""
        self.run_start_time = pygame.time.get_ticks()
        self.level_start_time = self.run_start_time
        self.final_time_ms = 0
        self.final_deaths = 0
        self.final_mode = "human"
        self.final_score = 0
        self.reset_level()

    def start_agent_benchmark(self, mode=None):
        if mode is None:
            mode = self.benchmark_agent_options[self.benchmark_agent_index]

        self.state = "playing_agent"
        self.agent_mode = mode
        self.level = 1
        self.total_score = 0
        self.deaths = 0
        self.message = ""
        self.run_start_time = pygame.time.get_ticks()
        self.level_start_time = self.run_start_time
        self.final_time_ms = 0
        self.final_deaths = 0
        self.final_mode = mode
        self.final_score = 0
        self.reset_level()

    # -------------------------------------------------
    # Death / finish flows
    # -------------------------------------------------
    def restart_after_death(self, reason="GAME OVER"):
        self.deaths += 1
        self.total_score = 0
        self.message = f"{reason} | SCORE RESET"
        self.reset_level()

    def finish_human_campaign(self):
        self.state = "finished_human"
        self.final_time_ms = pygame.time.get_ticks() - self.run_start_time
        self.final_deaths = self.deaths
        self.final_mode = "human"
        self.final_score = self.total_score
        self.message = "CAMPAIGN CLEAR!"

    def finish_agent_benchmark(self):
        self.state = "finished_agent"
        self.final_time_ms = pygame.time.get_ticks() - self.run_start_time
        self.final_deaths = self.deaths
        self.final_mode = self.agent_mode
        self.final_score = self.total_score
        self.message = "BENCHMARK CLEAR!"

    # -------------------------------------------------
    # Fireball
    # -------------------------------------------------
    def can_fire(self):
        now = pygame.time.get_ticks()
        return now - self.last_fire_time >= FIREBALL_COOLDOWN

    def fire_cooldown_remaining(self):
        now = pygame.time.get_ticks()
        remaining = FIREBALL_COOLDOWN - (now - self.last_fire_time)
        return max(0, remaining)

    def spawn_fireball(self):
        if self.agent_mode != "human":
            return

        if not self.can_fire():
            return

        dx, dy = self.player.facing
        if dx == 0 and dy == 0:
            return

        fx = self.player.x + dx
        fy = self.player.y + dy

        if fy < 0 or fy >= len(self.grid) or fx < 0 or fx >= len(self.grid[0]):
            return

        for bag in self.bags:
            if not bag.broken and bag.x == fx and bag.y == fy:
                return

        if self.grid[fy][fx] == DIRT:
            return

        for monster in self.monsters[:]:
            if monster.x == fx and monster.y == fy:
                self.monsters.remove(monster)
                self.award_score(250)
                self.last_fire_time = pygame.time.get_ticks()
                return

        fireball = Fireball(fx, fy, dx, dy)
        fireball.last_move_time = 0
        self.fireballs.append(fireball)
        self.last_fire_time = pygame.time.get_ticks()

    # -------------------------------------------------
    # Update logic
    # -------------------------------------------------
    def collect_broken_bag_gold(self):
        collected = []
        for bag in self.bags:
            if bag.broken and self.player.x == bag.x and self.player.y == bag.y:
                collected.append(bag)

        for bag in collected:
            self.award_score(500)
            self.bags.remove(bag)

    def handle_human_input(self):
        now = pygame.time.get_ticks()
        keys = pygame.key.get_pressed()
        move_delay = self.get_player_move_delay()

        if now - self.player.last_move_time < move_delay:
            return

        for key, (dx, dy) in DIRECTION_KEYS.items():
            if keys[key]:
                old_score = self.player.score
                moved, pushed = self.player.try_move(dx, dy, self.grid, self.bags)
                gained = self.player.score - old_score
                self.player.score = old_score

                if gained > 0:
                    self.award_score(gained)

                if moved:
                    if pushed:
                        self.player.last_move_time = now + (PLAYER_PUSH_DELAY - move_delay)
                    else:
                        self.player.last_move_time = now
                break

    def handle_ai_input(self):
        now = pygame.time.get_ticks()
        move_delay = self.get_player_move_delay()

        if now - self.player.last_move_time < move_delay:
            return

        action = self.agent.get_action(self)
        if action is None:
            return

        dx, dy = action
        old_score = self.player.score
        moved, pushed = self.player.try_move(dx, dy, self.grid, self.bags)
        gained = self.player.score - old_score
        self.player.score = old_score

        if gained > 0:
            self.award_score(gained)

        if moved:
            if pushed:
                self.player.last_move_time = now + (PLAYER_PUSH_DELAY - move_delay)
            else:
                self.player.last_move_time = now

    def update_player(self):
        if self.agent_mode == "human":
            self.handle_human_input()
        else:
            self.handle_ai_input()

        self.collect_broken_bag_gold()

    def update_monsters(self):
        now = pygame.time.get_ticks()
        monster_delay = self.get_monster_delay()

        for monster in self.monsters[:]:
            if now - monster.last_move_time >= monster_delay:
                monster.move_toward_player(self.player, self.grid, self.bags, now)
                monster.last_move_time = now

    def update_bags(self):
        now = pygame.time.get_ticks()

        dead_monsters = []
        for bag in self.bags:
            old_y = bag.y
            bag.update(self.grid, self.bags, self.player, self.monsters, now)

            if bag.y != old_y:
                if self.player.x == bag.x and self.player.y == bag.y:
                    self.restart_after_death("CRUSHED BY BAG")
                    return

                for monster in self.monsters:
                    if monster.x == bag.x and monster.y == bag.y:
                        dead_monsters.append(monster)

        for monster in dead_monsters:
            if monster in self.monsters:
                self.monsters.remove(monster)
                self.award_score(250)

    def update_fireballs(self):
        now = pygame.time.get_ticks()
        dead_fireballs = []

        for fireball in self.fireballs:
            events = fireball.update(self.grid, self.bags, self.monsters, now)

            for event in events:
                if event[0] == "monster_killed":
                    self.award_score(250)

            if not fireball.active:
                dead_fireballs.append(fireball)

        for fireball in dead_fireballs:
            if fireball in self.fireballs:
                self.fireballs.remove(fireball)

    def check_collisions(self):
        for monster in self.monsters:
            if self.player.x == monster.x and self.player.y == monster.y:
                self.restart_after_death("GAME OVER")
                return

    def remaining_collectibles(self):
        emeralds = 0
        golds = 0

        for row in self.grid:
            for cell in row:
                if cell == EMERALD:
                    emeralds += 1

        for bag in self.bags:
            golds += 1

        return emeralds + golds

    def check_win(self):
        if self.remaining_collectibles() == 0:
            self.win = True
            self.total_score = self.player.score
            self.message = f"LEVEL {self.level} CLEAR!"
            self.level_complete_timer = pygame.time.get_ticks()

    def advance_if_needed(self):
        if not self.win:
            return

        now = pygame.time.get_ticks()
        if now - self.level_complete_timer < 1000:
            return

        if self.state == "playing_human":
            if self.level >= MAX_LEVEL:
                self.finish_human_campaign()
            else:
                self.level += 1
                self.message = ""
                self.reset_level()
        elif self.state == "playing_agent":
            self.finish_agent_benchmark()

    def count_nobbins(self):
        return sum(1 for m in self.monsters if m.kind == "nobbin")

    def count_hobbins(self):
        return sum(1 for m in self.monsters if m.kind == "hobbin")

    def update(self):
        if self.state not in ("playing_human", "playing_agent"):
            return

        if self.win:
            self.advance_if_needed()
            return

        self.update_player()
        self.update_bags()
        self.update_fireballs()
        self.update_monsters()
        self.check_collisions()
        self.check_win()

    # -------------------------------------------------
    # Draw helpers
    # -------------------------------------------------
    def draw_tile(self, tile, x, y):
        px = x * CELL_SIZE
        py = y * CELL_SIZE + HUD_HEIGHT
        rect = pygame.Rect(px, py, CELL_SIZE, CELL_SIZE)

        if tile == DIRT:
            pygame.draw.rect(self.screen, DIRT_COLOR, rect)
        elif tile == EMPTY:
            pygame.draw.rect(self.screen, TUNNEL_COLOR, rect)
        elif tile == EMERALD:
            pygame.draw.rect(self.screen, DIRT_COLOR, rect)
            pygame.draw.polygon(
                self.screen,
                GREEN,
                [
                    (px + CELL_SIZE // 2, py + 8),
                    (px + CELL_SIZE - 10, py + CELL_SIZE // 2),
                    (px + CELL_SIZE // 2, py + CELL_SIZE - 8),
                    (px + 10, py + CELL_SIZE // 2),
                ],
            )

        pygame.draw.rect(self.screen, (25, 25, 25), rect, 1)

    def draw_bags(self):
        for bag in self.bags:
            px = bag.x * CELL_SIZE
            py = bag.y * CELL_SIZE + HUD_HEIGHT
            cx = px + CELL_SIZE // 2
            cy = py + CELL_SIZE // 2

            if bag.broken:
                pygame.draw.circle(self.screen, YELLOW, (cx, cy), CELL_SIZE // 3)
                pygame.draw.circle(self.screen, BLACK, (cx, cy), CELL_SIZE // 3, 2)
                pygame.draw.circle(self.screen, WHITE, (cx - 5, cy - 5), 2)
            else:
                pygame.draw.circle(self.screen, YELLOW, (cx, cy), CELL_SIZE // 3)
                pygame.draw.circle(self.screen, BLACK, (cx, cy), CELL_SIZE // 3, 2)
                pygame.draw.rect(self.screen, BLACK, (cx - 7, cy - 11, 14, 8), 2)

    def draw_fireballs(self):
        for fireball in self.fireballs:
            px = fireball.x * CELL_SIZE + CELL_SIZE // 2
            py = fireball.y * CELL_SIZE + HUD_HEIGHT + CELL_SIZE // 2
            pygame.draw.circle(self.screen, ORANGE, (px, py), 7)
            pygame.draw.circle(self.screen, YELLOW, (px, py), 3)

    def draw_player(self):
        px = self.player.x * CELL_SIZE
        py = self.player.y * CELL_SIZE + HUD_HEIGHT
        cx = px + CELL_SIZE // 2
        cy = py + CELL_SIZE // 2

        pygame.draw.circle(self.screen, BLUE, (cx, cy), CELL_SIZE // 3)
        pygame.draw.circle(self.screen, WHITE, (cx - 4, cy - 5), 2)

        fx, fy = self.player.facing
        nose_x = cx + fx * 11
        nose_y = cy + fy * 11
        pygame.draw.circle(self.screen, YELLOW, (nose_x, nose_y), 4)

        pygame.draw.arc(
            self.screen,
            YELLOW,
            (cx - 11, cy - 14, 22, 12),
            3.14,
            6.28,
            2
        )

    def draw_monsters(self):
        for monster in self.monsters:
            mx = monster.x * CELL_SIZE
            my = monster.y * CELL_SIZE + HUD_HEIGHT
            cx = mx + CELL_SIZE // 2
            cy = my + CELL_SIZE // 2

            color = RED if monster.kind == "nobbin" else ORANGE
            pygame.draw.circle(self.screen, color, (cx, cy), CELL_SIZE // 3)

            pygame.draw.circle(self.screen, WHITE, (cx - 6, cy - 5), 3)
            pygame.draw.circle(self.screen, WHITE, (cx + 6, cy - 5), 3)
            pygame.draw.circle(self.screen, BLACK, (cx - 6, cy - 5), 1)
            pygame.draw.circle(self.screen, BLACK, (cx + 6, cy - 5), 1)
            pygame.draw.line(self.screen, BLACK, (cx - 7, cy + 5), (cx + 7, cy + 5), 2)

            if monster.kind == "hobbin":
                pygame.draw.circle(self.screen, YELLOW, (cx, cy - 11), 3)

    # -------------------------------------------------
    # Draw states
    # -------------------------------------------------
    def draw_hud(self):
        pygame.draw.rect(self.screen, BLACK, (0, 0, WIDTH, HUD_HEIGHT))

        score_text = self.font.render(f"Score: {self.player.score}", True, GREEN)
        self.screen.blit(score_text, (18, 8))

        if self.message:
            msg_color = BLUE if "CLEAR" in self.message else RED
            msg = self.font.render(self.message, True, msg_color)
            self.screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, 8))
        else:
            title_info = self.small_font.render(
                "Human Campaign" if self.state == "playing_human" else "Agent Benchmark",
                True,
                WHITE
            )
            self.screen.blit(title_info, (WIDTH - title_info.get_width() - 18, 14))

        y = 48

        if self.state == "playing_human":
            items = [
                (f"Level: {self.level}/{MAX_LEVEL}", YELLOW),
                (f"Deaths: {self.deaths}", RED),
                (f"Level Time: {self.level_time_seconds():.1f}s", BLUE),
                (f"Total Time: {self.total_time_seconds():.1f}s", GREEN),
                (f"Nobbins: {self.count_nobbins()}", RED),
                (f"Hobbins: {self.count_hobbins()}", ORANGE),
            ]
        else:
            items = [
                ("Benchmark Map", YELLOW),
                (f"Mode: {self.agent_mode.upper()}", WHITE),
                (f"Deaths: {self.deaths}", RED),
                (f"Total Time: {self.total_time_seconds():.1f}s", GREEN),
                (f"Agent Delay: {self.benchmark_agent_move_delay}ms", BLUE),
                (f"Monster Delay: {self.benchmark_monster_delay}ms", ORANGE),
                (f"Hobbin: {self.benchmark_hobbin_after_ms}ms", YELLOW),
            ]

        cooldown_ms = self.fire_cooldown_remaining()
        if self.agent_mode == "human":
            if cooldown_ms == 0:
                items.append(("Fire: READY", ORANGE))
            else:
                items.append((f"Fire: {cooldown_ms / 1000:.1f}s", ORANGE))

        x = 18
        for text, color in items:
            surf = self.small_font.render(text, True, color)
            self.screen.blit(surf, (x, y))
            x += surf.get_width() + 16

    def draw_menu_main(self):
        self.screen.fill(BLACK)

        title = self.title_font.render("ALT KHAIGCH BA MANGAS", True, YELLOW)
        subtitle = self.small_font.render("Mode songono uu", True, WHITE)

        options = [
            "1 - HUMAN CAMPAIGN",
            "2 - AGENT BENCHMARK",
            "ESC - QUIT"
        ]

        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 90))
        self.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 145))

        start_y = 240
        gap = 60
        for i, text in enumerate(options):
            color = GREEN if i < 2 else RED
            line = self.menu_font.render(text, True, color)
            self.screen.blit(line, (WIDTH // 2 - line.get_width() // 2, start_y + i * gap))

    def draw_menu_agent(self):
        self.screen.fill(BLACK)

        title = self.title_font.render("AGENT BENCHMARK", True, YELLOW)
        subtitle = self.small_font.render("Settings + agent songolt", True, WHITE)

        current_agent = self.benchmark_agent_options[self.benchmark_agent_index].upper()

        rows = [
            f"Agent: {current_agent}",
            f"Agent Delay: {self.benchmark_agent_move_delay} ms",
            f"Monster Delay: {self.benchmark_monster_delay} ms",
            f"Hobbin After: {self.benchmark_hobbin_after_ms} ms",
            "START BENCHMARK",
            "BACK"
        ]

        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 55))
        self.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 105))

        tip = self.small_font.render("UP/DOWN songono | LEFT/RIGHT utga solino | ENTER ehluulne", True, WHITE)
        self.screen.blit(tip, (WIDTH // 2 - tip.get_width() // 2, 140))

        start_y = 210
        gap = 52

        for i, text in enumerate(rows):
            selected = (i == self.benchmark_menu_index)
            color = YELLOW if selected else GREEN
            if i == 5:
                color = YELLOW if selected else WHITE

            prefix = "> " if selected else "  "
            line = self.menu_font.render(prefix + text, True, color)
            self.screen.blit(line, (WIDTH // 2 - line.get_width() // 2, start_y + i * gap))

    def draw_finished_human(self):
        self.screen.fill(BLACK)

        title = self.title_font.render("CAMPAIGN CLEAR!", True, GREEN)
        time_text = self.menu_font.render(f"Total Time: {self.final_time_ms / 1000:.1f}s", True, YELLOW)
        death_text = self.menu_font.render(f"Deaths: {self.final_deaths}", True, RED)
        score_text = self.menu_font.render(f"Final Score: {self.final_score}", True, GREEN)
        info = self.small_font.render("M - menu | R - restart campaign | ESC - quit", True, WHITE)

        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 120))
        self.screen.blit(time_text, (WIDTH // 2 - time_text.get_width() // 2, 230))
        self.screen.blit(death_text, (WIDTH // 2 - death_text.get_width() // 2, 290))
        self.screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 350))
        self.screen.blit(info, (WIDTH // 2 - info.get_width() // 2, 470))

    def draw_finished_agent(self):
        self.screen.fill(BLACK)

        title = self.title_font.render("BENCHMARK CLEAR!", True, GREEN)
        mode = self.menu_font.render(f"Agent: {self.final_mode.upper()}", True, WHITE)
        time_text = self.menu_font.render(f"Total Time: {self.final_time_ms / 1000:.1f}s", True, YELLOW)
        death_text = self.menu_font.render(f"Deaths: {self.final_deaths}", True, RED)
        score_text = self.menu_font.render(f"Score: {self.final_score}", True, GREEN)

        setup1 = self.small_font.render(
            f"Agent Delay: {self.benchmark_agent_move_delay} ms | Monster Delay: {self.benchmark_monster_delay} ms",
            True,
            WHITE
        )
        setup2 = self.small_font.render(
            f"Hobbin After: {self.benchmark_hobbin_after_ms} ms",
            True,
            WHITE
        )

        info = self.small_font.render("M - menu | R - rerun same settings | ESC - quit", True, WHITE)

        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 90))
        self.screen.blit(mode, (WIDTH // 2 - mode.get_width() // 2, 180))
        self.screen.blit(time_text, (WIDTH // 2 - time_text.get_width() // 2, 240))
        self.screen.blit(death_text, (WIDTH // 2 - death_text.get_width() // 2, 300))
        self.screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 360))
        self.screen.blit(setup1, (WIDTH // 2 - setup1.get_width() // 2, 430))
        self.screen.blit(setup2, (WIDTH // 2 - setup2.get_width() // 2, 460))
        self.screen.blit(info, (WIDTH // 2 - info.get_width() // 2, 520))

    def draw_playing(self):
        self.screen.fill(BLACK)
        self.draw_hud()

        for y in range(ROWS):
            for x in range(COLS):
                self.draw_tile(self.grid[y][x], x, y)

        self.draw_bags()
        self.draw_player()
        self.draw_fireballs()
        self.draw_monsters()

    def draw(self):
        if self.state == "menu_main":
            self.draw_menu_main()
        elif self.state == "menu_agent":
            self.draw_menu_agent()
        elif self.state in ("playing_human", "playing_agent"):
            self.draw_playing()
        elif self.state == "finished_human":
            self.draw_finished_human()
        elif self.state == "finished_agent":
            self.draw_finished_agent()

        pygame.display.flip()

    # -------------------------------------------------
    # Event handlers
    # -------------------------------------------------
    def adjust_benchmark_setting(self, direction):
        item = self.benchmark_menu_items[self.benchmark_menu_index]

        if item == "agent":
            self.benchmark_agent_index = (self.benchmark_agent_index + direction) % len(self.benchmark_agent_options)

        elif item == "agent_delay":
            self.benchmark_agent_move_delay += direction * 10
            self.benchmark_agent_move_delay = max(40, min(400, self.benchmark_agent_move_delay))

        elif item == "monster_delay":
            self.benchmark_monster_delay += direction * 10
            self.benchmark_monster_delay = max(120, min(700, self.benchmark_monster_delay))

        elif item == "hobbin_after":
            self.benchmark_hobbin_after_ms += direction * 250
            self.benchmark_hobbin_after_ms = max(2000, min(12000, self.benchmark_hobbin_after_ms))

    def handle_menu_main_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                self.start_human_campaign()
            elif event.key == pygame.K_2:
                self.state = "menu_agent"
            elif event.key == pygame.K_ESCAPE:
                self.running = False

    def handle_menu_agent_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.benchmark_menu_index = (self.benchmark_menu_index - 1) % len(self.benchmark_menu_items)
            elif event.key == pygame.K_DOWN:
                self.benchmark_menu_index = (self.benchmark_menu_index + 1) % len(self.benchmark_menu_items)
            elif event.key == pygame.K_LEFT:
                self.adjust_benchmark_setting(-1)
            elif event.key == pygame.K_RIGHT:
                self.adjust_benchmark_setting(1)
            elif event.key == pygame.K_RETURN:
                current = self.benchmark_menu_items[self.benchmark_menu_index]
                if current == "start":
                    self.start_agent_benchmark()
                elif current == "back":
                    self.state = "menu_main"
            elif event.key == pygame.K_m:
                self.state = "menu_main"
            elif event.key == pygame.K_ESCAPE:
                self.running = False

    def handle_playing_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.key == pygame.K_m:
                self.state = "menu_main"
            elif event.key == pygame.K_r:
                if self.state == "playing_human":
                    self.start_human_campaign()
                else:
                    self.start_agent_benchmark(self.agent_mode)
            elif event.key in (pygame.K_F1, pygame.K_SPACE) and self.state == "playing_human":
                self.spawn_fireball()

    def handle_finished_human_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.key == pygame.K_m:
                self.state = "menu_main"
            elif event.key == pygame.K_r:
                self.start_human_campaign()

    def handle_finished_agent_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.key == pygame.K_m:
                self.state = "menu_main"
            elif event.key == pygame.K_r:
                self.start_agent_benchmark(self.final_mode)

    # -------------------------------------------------
    # Main loop
    # -------------------------------------------------
    def run(self):
        while self.running:
            self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    if self.state == "menu_main":
                        self.handle_menu_main_events(event)
                    elif self.state == "menu_agent":
                        self.handle_menu_agent_events(event)
                    elif self.state in ("playing_human", "playing_agent"):
                        self.handle_playing_events(event)
                    elif self.state == "finished_human":
                        self.handle_finished_human_events(event)
                    elif self.state == "finished_agent":
                        self.handle_finished_agent_events(event)

            self.update()
            self.draw()

        pygame.quit()