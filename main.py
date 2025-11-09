import pygame
import sys
import math

pygame.init()

WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ring Toss")
clock = pygame.time.Clock()

# パステル寄りの色
BG_TOP = (245, 248, 255)
BG_BOTTOM = (225, 235, 255)
GROUND_COLOR = (235, 220, 200)
RING_COLOR = (255, 150, 140)
POLE_COLOR = (180, 180, 190)
POLE_HIT_COLOR = (140, 210, 180)
TEXT_COLOR = (50, 50, 60)
THROW_LINE_COLOR = (150, 210, 240)

GRAVITY = 0.45
BOUNCE = 0.4
FRICTION = 0.985

MAX_RINGS = 5
font = pygame.font.SysFont(None, 28)
bigfont = pygame.font.SysFont(None, 48)

THROW_LIMIT_X = 160


def draw_bg(surface):
    for y in range(HEIGHT):
        t = y / HEIGHT
        r = BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t
        g = BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t
        b = BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t
        pygame.draw.line(surface, (int(r), int(g), int(b)), (0, y), (WIDTH, y))


class Ring:
    def __init__(self, x, y, vx, vy):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius_outer = 25
        self.scored = False
        self.stopped = False

    def update(self):
        if self.stopped:
            return

        self.vy += GRAVITY
        self.x += self.vx
        self.y += self.vy

        ground_y = HEIGHT - 70
        if self.y + self.radius_outer > ground_y:
            self.y = ground_y - self.radius_outer
            self.vy = -self.vy * BOUNCE
            self.vx *= FRICTION
            if abs(self.vy) < 0.4 and abs(self.vx) < 0.4:
                self.vx = 0
                self.vy = 0
                self.stopped = True

        if self.x - self.radius_outer < 0:
            self.x = self.radius_outer
            self.vx = -self.vx * 0.5
        if self.x + self.radius_outer > WIDTH:
            self.x = WIDTH - self.radius_outer
            self.vx = -self.vx * 0.5

    def draw(self, surface):
        pygame.draw.circle(surface, RING_COLOR, (int(self.x), int(self.y)), self.radius_outer, 6)


class Pole:
    def __init__(self, x, y, height=150, radius=12):
        self.x = x
        self.y = y
        self.height = height
        self.radius = radius
        self.cleared = False

    def draw(self, surface):
        top_y = self.y - self.height
        color = POLE_HIT_COLOR if self.cleared else POLE_COLOR
        pygame.draw.rect(surface, color, (self.x - self.radius // 2, top_y, self.radius, self.height))
        pygame.draw.circle(surface, color, (self.x, top_y), self.radius + 2)


def check_score(ring: Ring, pole: Pole):
    if ring.scored:
        return False
    top_y = pole.y - pole.height
    dist = math.hypot(ring.x - pole.x, ring.y - top_y)
    if dist < 20:
        ring.scored = True
        ring.vx = 0
        ring.vy = 0
        ring.stopped = True
        pole.cleared = True
        return True
    return False


def draw_ground(surface):
    ground_y = HEIGHT - 70
    pygame.draw.rect(surface, GROUND_COLOR, (0, ground_y, WIDTH, 70))


def all_poles_cleared(poles):
    return all(p.cleared for p in poles)


def main():
    rings = []
    poles = [
        Pole(650, HEIGHT - 70, height=150),
        Pole(780, HEIGHT - 70, height=150),
        Pole(900, HEIGHT - 70, height=150),
    ]

    score = 0
    remaining = MAX_RINGS

    dragging = False
    drag_start = (0, 0)
    drag_end = (0, 0)

    clear_flag = False
    fail_flag = False

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if not clear_flag and not fail_flag:
                if event.type == pygame.MOUSEBUTTONDOWN and remaining > 0:
                    mx, my = pygame.mouse.get_pos()
                    if mx <= THROW_LIMIT_X:
                        dragging = True
                        drag_start = (mx, my)
                        drag_end = drag_start

                if event.type == pygame.MOUSEMOTION and dragging:
                    drag_end = pygame.mouse.get_pos()

                if event.type == pygame.MOUSEBUTTONUP and dragging:
                    dragging = False
                    sx, sy = drag_start
                    ex, ey = drag_end

                    dx = sx - ex
                    dy = sy - ey

                    power_scale = 0.18
                    vx = dx * power_scale
                    vy = dy * power_scale

                    max_speed = 18
                    speed = math.hypot(vx, vy)
                    if speed > max_speed:
                        ratio = max_speed / speed
                        vx *= ratio
                        vy *= ratio

                    start_x = min(sx, THROW_LIMIT_X - 10)
                    start_y = sy if sy < HEIGHT - 90 else HEIGHT - 90

                    rings.append(Ring(start_x, start_y, vx, vy))
                    remaining -= 1

        if not clear_flag and not fail_flag:
            for r in rings:
                r.update()
                for p in poles:
                    if check_score(r, p):
                        score += 1

            if all_poles_cleared(poles):
                clear_flag = True
            else:
                if remaining == 0 and all(r.stopped for r in rings):
                    fail_flag = True

        # 描画部分
        draw_bg(screen)
        draw_ground(screen)

        pygame.draw.line(screen, THROW_LINE_COLOR, (THROW_LIMIT_X, 0), (THROW_LIMIT_X, HEIGHT - 70), 3)

        for p in poles:
            p.draw(screen)

        for r in rings:
            r.draw(screen)

        score_surf = font.render(f"Score: {score}", True, TEXT_COLOR)
        left_surf = font.render(f"Rings left: {remaining}", True, TEXT_COLOR)
        req_surf = font.render("Goal: put 1 ring on each pole", True, (90, 90, 120))
        screen.blit(score_surf, (20, 20))
        screen.blit(left_surf, (20, 50))
        screen.blit(req_surf, (20, 80))

        if dragging:
            sx, sy = drag_start
            ex, ey = drag_end
            pygame.draw.line(screen, (90, 90, 90), (sx, sy), (ex, ey), 2)
            pygame.draw.circle(screen, (90, 90, 90), (sx, sy), 5)

        # --- 中央メッセージ ---
        if clear_flag or fail_flag:
            if clear_flag:
                msg = bigfont.render("CLEAR! All 3 poles!", True, (80, 160, 120))
            else:
                msg = bigfont.render("FAILED", True, (200, 80, 80))

            msg_rect = msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
            screen.blit(msg, msg_rect)

            if clear_flag:
                sub = font.render("Press R to play again", True, (60, 60, 60))
            else:
                sub = font.render("All rings used. Press R to retry.", True, (60, 60, 60))

            sub_rect = sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25))
            screen.blit(sub, sub_rect)

        pygame.display.flip()

        # リセットキー
        keys = pygame.key.get_pressed()
        if keys[pygame.K_r]:
            rings = []
            for p in poles:
                p.cleared = False
            score = 0
            remaining = MAX_RINGS
            clear_flag = False
            fail_flag = False


if __name__ == "__main__":
    main()
