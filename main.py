import pygame
import sys

pygame.init()
vec = pygame.math.Vector2

WIDTH, HEIGHT = 900, 600
FPS = 60
GRAVITY = 0.8
PLAYER_ACC = 0.6
PLAYER_FRICTION = -0.12
PLAYER_JUMP = 15
SCROLL_EDGE = 250 

# Colors
WHITE = (255, 255, 255)
BLACK = (  0,   0,   0)
SKY   = (135, 206, 250)
GOLD  = (255, 215, 0)
RED   = (220, 20, 60)
GREEN = (34,139,34)
BLUE  = (30,144,255)

# --- Pygame setup ---
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Platformer - Example")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 20)

# --- Game objects ---
class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.width, self.height = 36, 48
        self.image = pygame.Surface((self.width, self.height))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect(topleft=(x,y))
        self.pos = vec(x, y)
        self.vel = vec(0, 0)
        self.acc = vec(0, 0)
        self.on_ground = False
        self.score = 0
        self.lives = 3

    def handle_input(self):
        keys = pygame.key.get_pressed()
        self.acc = vec(0, GRAVITY)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.acc.x = -PLAYER_ACC
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.acc.x = PLAYER_ACC

    def jump(self, platforms):
        # Only jump when on ground
        self.rect.y += 2
        hits = pygame.sprite.spritecollide(self, platforms, False)
        self.rect.y -= 2
        if hits:
            self.vel.y = -PLAYER_JUMP

    def update(self, platforms):
        self.handle_input()
        # apply friction
        self.acc.x += self.vel.x * PLAYER_FRICTION
        # equations of motion
        self.vel += self.acc
        self.pos += self.vel + 0.5 * self.acc

        # update rect position
        self.rect.midbottom = self.pos

        # collisions - vertical then horizontal
        self.on_ground = False
        # Vertical collisions
        self.rect.y += self.vel.y
        vs = pygame.sprite.spritecollide(self, platforms, False)
        for p in vs:
            # coming down
            if self.vel.y > 0 and self.rect.bottom <= p.rect.bottom:
                self.rect.bottom = p.rect.top
                self.vel.y = 0
                self.on_ground = True
                self.pos.y = self.rect.bottom
            # hitting from below
            elif self.vel.y < 0 and self.rect.top >= p.rect.top:
                self.rect.top = p.rect.bottom
                self.vel.y = 0
                self.pos.y = self.rect.bottom - self.height

        # Horizontal collisions
        self.rect.x += self.vel.x
        hs = pygame.sprite.spritecollide(self, platforms, False)
        for p in hs:
            if self.vel.x > 0:
                self.rect.right = p.rect.left
                self.vel.x = 0
            elif self.vel.x < 0:
                self.rect.left = p.rect.right
                self.vel.x = 0
            self.pos.x = self.rect.centerx

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = pygame.Surface((w, h))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect(topleft=(x, y))

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, w=36, h=36, left_bound=None, right_bound=None):
        super().__init__()
        self.image = pygame.Surface((w, h))
        self.image.fill(RED)
        self.rect = self.image.get_rect(topleft=(x,y))
        self.pos = vec(x, y)
        self.vel = vec(2, 0)
        self.left_bound = left_bound
        self.right_bound = right_bound

    def update(self):
        self.pos.x += self.vel.x
        # patrol
        if self.left_bound is not None and self.pos.x < self.left_bound:
            self.pos.x = self.left_bound
            self.vel.x *= -1
        if self.right_bound is not None and self.pos.x > self.right_bound:
            self.pos.x = self.right_bound
            self.vel.x *= -1
        self.rect.x = int(self.pos.x)

class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y, radius=10):
        super().__init__()
        self.image = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, GOLD, (radius, radius), radius)
        self.rect = self.image.get_rect(center=(x, y))

# --- Level layout ---
# Each platform: (x, y, width, height)
level_platforms = [
    (0, 550, 2000, 50),  # ground (wide)
    (300, 450, 120, 20),
    (480, 380, 120, 20),
    (700, 320, 160, 20),
    (980, 420, 140, 20),
    (1200, 360, 200, 20),
    (1550, 480, 120, 20),
    (1750, 380, 150, 20),
]

# Coins and enemy positions
coin_positions = [(330, 410), (520, 340), (780, 280), (1010, 380), (1240, 320), (1570, 440), (1780, 340)]
enemies_info = [
    # (x, y, left_bound, right_bound)
    (740, 284, 700, 860),
    (1520, 444, 1500, 1620)
]

# --- Create sprite groups ---
all_sprites = pygame.sprite.Group()
platforms = pygame.sprite.Group()
enemies = pygame.sprite.Group()
coins = pygame.sprite.Group()

# Build level
for px, py, pw, ph in level_platforms:
    p = Platform(px, py, pw, ph)
    platforms.add(p)
    all_sprites.add(p)

for cx, cy in coin_positions:
    c = Coin(cx, cy)
    coins.add(c)
    all_sprites.add(c)

for ex, ey, lb, rb in enemies_info:
    e = Enemy(ex, ey, left_bound=lb, right_bound=rb)
    enemies.add(e)
    all_sprites.add(e)

# Player initialization
player = Player(100, 500)
all_sprites.add(player)

# Camera offset
camera_x = 0

def draw_hud(surface, player):
    score_surf = font.render(f"Score: {player.score}", True, BLACK)
    lives_surf = font.render(f"Lives: {player.lives}", True, BLACK)
    surface.blit(score_surf, (10, 10))
    surface.blit(lives_surf, (10, 34))

def reset_level():
    # reset player and collectibles/enemies
    global all_sprites, platforms, enemies, coins, player, camera_x
    all_sprites.empty(); platforms.empty(); enemies.empty(); coins.empty()
    for px, py, pw, ph in level_platforms:
        p = Platform(px, py, pw, ph)
        platforms.add(p); all_sprites.add(p)
    for cx, cy in coin_positions:
        c = Coin(cx, cy); coins.add(c); all_sprites.add(c)
    for ex, ey, lb, rb in enemies_info:
        e = Enemy(ex, ey, left_bound=lb, right_bound=rb); enemies.add(e); all_sprites.add(e)
    player = Player(100, 500); all_sprites.add(player)
    camera_x = 0
    return player

# main loop
running = True
while running:
    dt = clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_w or event.key == pygame.K_UP:
                player.jump(platforms)
            if event.key == pygame.K_r:
                player = reset_level()

    # update
    player.update(platforms)
    enemies.update()

    # collisions: player <-> coins
    coin_hits = pygame.sprite.spritecollide(player, coins, dokill=True)
    if coin_hits:
        player.score += 10 * len(coin_hits)

    # collisions: player <-> enemies
    enemy_hits = pygame.sprite.spritecollide(player, enemies, False)
    if enemy_hits:
        # simplistic damage: lose life and respawn
        player.lives -= 1
        if player.lives <= 0:
            # game over -> reset everything
            player = reset_level()
        else:
            # respawn player to start
            player.pos = vec(100, 500)
            player.vel = vec(0, 0)

    # camera follow (simple)
    if player.rect.centerx - camera_x > WIDTH - SCROLL_EDGE:
        camera_x = player.rect.centerx - (WIDTH - SCROLL_EDGE)
    if player.rect.centerx - camera_x < SCROLL_EDGE:
        camera_x = player.rect.centerx - SCROLL_EDGE
    if camera_x < 0:
        camera_x = 0

    # draw
    screen.fill(SKY)
    # draw all sprites with camera offset
    for s in all_sprites:
        if isinstance(s, Platform):
            screen.blit(s.image, (s.rect.x - camera_x, s.rect.y))
        else:
            screen.blit(s.image, (s.rect.x - camera_x, s.rect.y))
    # HUD
    draw_hud(screen, player)

    # instructions
    inst = font.render("Arrows/A,D to move • Space/W/Up to jump • R to restart", True, BLACK)
    screen.blit(inst, (WIDTH//2 - inst.get_width()//2, 10))

    pygame.display.flip()

pygame.quit()
sys.exit()
