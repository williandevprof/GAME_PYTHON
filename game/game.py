import time
import pgzrun
import random
import math
from pygame import Rect

WIDTH = 800
HEIGHT = 600
TITLE = "Will Game - Sobreviva se For Capaz"

#Estado inicial do jogo
game_state = 'menu'
sound_enabled = True
scroll_speed = 4
GROUND_Y = 520
lives = 5
score = 0
invincible = False
invincible_timer = 0
circle_enemies = []
last_circle_spawn_time = 0

animation_frame = 0
sun_angle = 0

# Alto-falante
speaker_button = Actor('speaker_on', (WIDTH - 40, 40))
speaker_button.scale = 0.5

#Nuvens
clouds = []
CLOUD_SPEED = 1.2

for i in range(5):
    clouds.append({
        'actor': Actor('cloud1', (random.randint(0, WIDTH), random.randint(10, 100))),
        'speed': random.uniform(0.8, 1.2),
        'scale': random.uniform(1.2, 1.8)
    })

# Tiles do chão
ground_tiles = []
tile_width = 100
for i in range((WIDTH // tile_width) + 2):
    ground_tiles.append({'x': i * tile_width})


class Hero:
    def __init__(self):
        self.width = 40
        self.height = 60
        self.actor = Actor('idle', (100, GROUND_Y - self.height // 2))
        self.actor.scale = 0.5
        self.vx = 0
        self.vy = 0
        self.on_ground = True
        self.direction = 'right'
        self.state = 'idle'
        self.can_jump = True

    def get_rect(self):
        return Rect(self.actor.x - self.width // 2, self.actor.y - self.height // 2, self.width, self.height)

    def move(self):
        if self.state == 'dead':
            return

        move_left = keyboard.left or keyboard.a
        move_right = keyboard.right or keyboard.d
        jump = keyboard.up or keyboard.w or keyboard.space

        if move_left:
            self.vx = -4
            self.direction = 'left'
        elif move_right:
            self.vx = 4
            self.direction = 'right'
        else:
            self.vx = 0

        if jump and self.on_ground and self.can_jump:
            self.vy = -17
            self.on_ground = False
            self.can_jump = False
            if sound_enabled:
                sounds.jump.play()

        self.vy += 0.6
        self.actor.y += self.vy
        self.actor.x += self.vx
        self.actor.x = max(self.width // 2, min(WIDTH - self.width // 2, self.actor.x))

        self.on_ground = False
        hero_rect = self.get_rect()

        if hero_rect.bottom >= GROUND_Y:
            self.actor.y = GROUND_Y - self.height // 2
            self.vy = 0
            self.on_ground = True
            self.can_jump = True

        if self.actor.y > HEIGHT:
            lose_life()

    def update_animation(self):
        global animation_frame
        if self.state == 'dead':
            total = 10
            base = 'dead'
        elif self.state == 'hurt':
            total = 8
            base = 'hurt'
        elif not self.on_ground:
            total = 12
            base = 'jump'
        elif self.vx != 0:
            total = 8
            base = 'run'
        else:
            self.actor.image = 'idle'
            return

        animation_frame += 0.2
        index = int(animation_frame) % total
        self.actor.image = f'{base}{index + 1}'
        self.actor.flip_x = (self.direction == 'left')


class CircleEnemy:
    def __init__(self, score_value=0):
        self.radius = random.randint(60, 120)
        base_speed = 0.04
        self.speed = base_speed + (score_value // 20) * 0.005
        self.speed = min(self.speed, 0.1)
        self.angle = random.uniform(0, 2 * math.pi)
        self.center_x = WIDTH + random.randint(100, 400)
        self.center_y = GROUND_Y - random.randint(80, 140)
        self.actor = Actor('enemy_idle', (0, 0))
        self.actor.scale = 0.5
        self.actor.angle = 0
        self.counted = False
        self.update_position()

    def update_position(self):
        self.actor.x = self.center_x + math.cos(self.angle) * self.radius
        self.actor.y = self.center_y + math.sin(self.angle) * self.radius

    def move(self):
        self.angle += self.speed
        self.center_x -= scroll_speed
        self.actor.angle = (self.actor.angle + 5) % 360
        self.update_position()
        if self.center_x + self.radius < 0:
            self.reset()

    def reset(self):
        self.radius = random.randint(60, 120)
        self.center_x = WIDTH + random.randint(100, 400)
        self.center_y = GROUND_Y - random.randint(80, 140)
        self.angle = random.uniform(0, 2 * math.pi)
        self.counted = False
        self.update_position()

    def get_rect(self):
        return Rect(self.actor.x - 15, self.actor.y - 25, 30, 50)


def init_game():
    global hero, circle_enemies, lives, score, invincible, invincible_timer, scroll_speed, last_circle_spawn_time
    hero = Hero()
    circle_enemies = []
    scroll_speed = 4
    lives = 5
    score = 0
    invincible = False
    invincible_timer = 0
    last_circle_spawn_time = 0


def spawn_circle_enemies():
    global last_circle_spawn_time
    current_time = int(time.time() * 1000)
    if current_time - last_circle_spawn_time < 1000:
        return

    max_enemies = min(1 + score // 20, 6)

    if len(circle_enemies) < max_enemies:
        for _ in range(max_enemies - len(circle_enemies)):
            circle_enemies.append(CircleEnemy(score))
        last_circle_spawn_time = current_time


def lose_life():
    global lives, invincible, invincible_timer, game_state
    if invincible:
        return
    lives -= 1
    if lives <= 0:
        hero.state = 'dead'
        if sound_enabled:
            sounds.hit.play()
        clock.schedule_unique(show_game_over, 2.5)
    else:
        hero.state = 'hurt'
        if sound_enabled:
            sounds.hit.play()
        invincible = True
        invincible_timer = 60
        clock.schedule_unique(end_hurt_state, 1.5)


def end_hurt_state():
    global invincible
    hero.state = 'idle'
    invincible = False


def show_game_over():
    global game_state
    music.stop()
    game_state = 'menu'


menu_buttons = {
    'start': Rect(WIDTH // 2 - 100, 200, 200, 50),
    'sound': Rect(WIDTH // 2 - 100, 300, 200, 50),
    'exit': Rect(WIDTH // 2 - 100, 400, 200, 50)
}


def draw():
    screen.clear()
    screen.fill((135, 206, 235))

    if game_state == 'playing':
        sun_x = WIDTH // 2 + 100 * math.cos(math.radians(sun_angle))
        sun_y = 100 + 50 * math.sin(math.radians(sun_angle))
        screen.blit("sun", (sun_x, sun_y))

        for cloud in clouds:
            cloud['actor'].draw()

        for tile in ground_tiles:
            screen.blit('ground_tile', (tile['x'], GROUND_Y))

        for enemy in circle_enemies:
            enemy.actor.draw()

        if not invincible or (invincible_timer % 10 < 5):
            hero.actor.draw()

        screen.draw.text(f"Vidas: {lives}", topleft=(10, 10), fontsize=30, color='white')
        screen.draw.text(f"Pontos: {score}", topleft=(10, 40), fontsize=30, color='white')

    elif game_state == 'menu':
        screen.draw.text("WILL Game", center=(WIDTH // 2, 100), fontsize=50, color='white')
        for name, rect in menu_buttons.items():
            screen.draw.filled_rect(rect, (0, 100, 200))
            screen.draw.text(name.capitalize(), center=rect.center, fontsize=40, color='white')
        if lives <= 0:
            screen.draw.text("Game Over!", center=(WIDTH // 2, HEIGHT // 2 + 100), fontsize=50, color='red')

    # Ícone do som
    speaker_button.image = 'speaker_on' if sound_enabled else 'speaker_off'
    speaker_button.draw()


def update():
    global invincible_timer, invincible, score, scroll_speed, sun_angle

    if game_state == 'playing':
        hero.move()
        hero.update_animation()
        spawn_circle_enemies()

        for enemy in circle_enemies:
            enemy.move()
            if not enemy.counted and enemy.actor.x + 15 < hero.actor.x - 20:
                score += 1
                enemy.counted = True

        scroll_speed = min(4 + (score // 20) * 0.5, 6)

        if invincible:
            invincible_timer -= 1
            if invincible_timer <= 0:
                invincible = False

        if not invincible and hero.state != 'dead':
            check_collisions()

        for cloud in clouds:
            cloud['actor'].x -= cloud['speed']
            if cloud['actor'].right < 0:
                cloud['actor'].left = WIDTH + random.randint(0, 200)
                cloud['actor'].y = random.randint(10, 100)

        for tile in ground_tiles:
            tile['x'] -= scroll_speed
        if ground_tiles[0]['x'] <= -tile_width:
            ground_tiles.append({'x': ground_tiles[-1]['x'] + tile_width})
            ground_tiles.pop(0)

        sun_angle = (sun_angle + 0.4) % 360


def check_collisions():
    hero_rect = hero.get_rect()
    for enemy in circle_enemies:
        if hero_rect.colliderect(enemy.get_rect()):
            lose_life()
            break


def on_mouse_down(pos):
    global game_state, sound_enabled

    if speaker_button.collidepoint(pos):
        sound_enabled = not sound_enabled
        speaker_button.image = 'speaker_on' if sound_enabled else 'speaker_off'
        music.set_volume(0.3 if sound_enabled else 0)
        return

    if game_state == 'menu':
        if menu_buttons['start'].collidepoint(pos):
            init_game()
            game_state = 'playing'
            if sound_enabled:
                music.play('background_music')
                music.set_volume(0.3)
        elif menu_buttons['sound'].collidepoint(pos):
            sound_enabled = not sound_enabled
            speaker_button.image = 'speaker_on' if sound_enabled else 'speaker_off'
            music.set_volume(0.3 if sound_enabled else 0)
        elif menu_buttons['exit'].collidepoint(pos):
            exit()

pgzrun.go()
