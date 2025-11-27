
import pygame
import random
import os


pygame.init()
pygame.mixer.init()


window_width = 800
window_height = 600
window = pygame.display.set_mode((window_width, window_height))
pygame.display.set_caption("Космический Шутер")


white = (255, 255, 255)
black = (0, 0, 0)
red = (255, 0, 0)
green = (0, 255, 0)




FPS = 60
MAX_MISSED = 3 
SCORE_TO_WIN = 10 
INITIAL_ENEMY_COUNT = 5 


ASSET_DIR = os.path.dirname(os.path.abspath(__file__)) 

BACKGROUND_IMAGE = os.path.join(ASSET_DIR, "galaxy.jpg")
PLAYER_IMAGE = os.path.join(ASSET_DIR, "rocket.png")
ENEMY_IMAGE = os.path.join(ASSET_DIR, "ufo.png")
MUSIC_FILE = os.path.join(ASSET_DIR, "space.ogg")
SHOOT_SOUND_FILE = os.path.join(ASSET_DIR, "fire.ogg")


try:
    background = pygame.image.load(BACKGROUND_IMAGE)
    background = pygame.transform.scale(background, (window_width, window_height))
except pygame.error as e:
    print(f"Ошибка загрузки фона '{BACKGROUND_IMAGE}': {e}")
    background = pygame.Surface((window_width, window_height))
    background.fill(black)

try:
    pygame.mixer.music.load(MUSIC_FILE)
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)
except pygame.error as e:
    print(f"Ошибка загрузки музыки '{MUSIC_FILE}': {e}")

shoot_sound = None
try:
    shoot_sound = pygame.mixer.Sound(SHOOT_SOUND_FILE)
    shoot_sound.set_volume(0.5)
except pygame.error as e:
    print(f"Ошибка загрузки звука выстрела '{SHOOT_SOUND_FILE}': {e}")


pygame.font.init()
score_font = pygame.font.Font(None, 36)
big_font = pygame.font.Font(None, 72)


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, speed):
        super().__init__()
        try:
            self.image = pygame.image.load(PLAYER_IMAGE).convert_alpha()
            self.image = pygame.transform.scale(self.image, (50, 50))
        except pygame.error as e:
            print(f"Ошибка загрузки изображения игрока '{PLAYER_IMAGE}': {e}")
            self.image = pygame.Surface((50, 50))
            self.image.fill(red)

        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speed = speed
        
        self.fire_rate = 0.2
        self.next_fire_time = 0.0

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < window_width:
            self.rect.x += self.speed
        
        current_time_sec = pygame.time.get_ticks() / 1000.0
        if keys[pygame.K_SPACE] and current_time_sec >= self.next_fire_time:
            self.shoot()
            self.next_fire_time = current_time_sec + self.fire_rate

    def shoot(self):
        bullet = Bullet(self.rect.centerx, self.rect.top, 10)
        bullets_group.add(bullet)
        if shoot_sound:
            shoot_sound.play()

    def reset_position(self): 
        window.blit(self.image, self.rect)


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, speed):
        super().__init__()
        self.image = pygame.Surface((5, 20))
        self.image.fill(white)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speed = speed

    def update(self):
        self.rect.y -= self.speed
        if self.rect.bottom < 0:
            self.kill()


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, speed):
        super().__init__()
        try:
            self.image = pygame.image.load(ENEMY_IMAGE).convert_alpha()
            self.image = pygame.transform.scale(self.image, (50, 50))
        except pygame.error as e:
            print(f"Ошибка загрузки изображения врага '{ENEMY_IMAGE}': {e}")
            self.image = pygame.Surface((50, 50))
            self.image.fill(red)

        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speed = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > window_height:
            global missed_enemies_count
            missed_enemies_count += 1
            self.kill()
            spawn_enemy()


player_group = pygame.sprite.GroupSingle()
enemy_group = pygame.sprite.Group() 
bullets_group = pygame.sprite.Group() 


def spawn_enemy():
    enemy_width, enemy_height = 50, 50
    enemy_speed = random.randint(2, 5)
    enemy_x = random.randint(0, window_width - enemy_width)
    enemy_y = random.randint(-enemy_height - 100, -enemy_height - 30) 
    enemy = Enemy(enemy_x, enemy_y, enemy_speed)
    enemy_group.add(enemy)


def reset_game():
    global score, missed_enemies_count, game_state
    
    score = 0
    missed_enemies_count = 0
    game_state = 'play' 

    player.rect.center = (window_width // 2, window_height - 50)
    
    enemy_group.empty() 
    bullets_group.empty() 

    for _ in range(INITIAL_ENEMY_COUNT): 
        spawn_enemy()
    
    
    if not pygame.mixer.music.get_busy():
         pygame.mixer.music.play(-1)


player = Player(window_width // 2, window_height - 50, 10)
player_group.add(player)


score = 0
missed_enemies_count = 0
game_state = 'play'


reset_game()


clock = pygame.time.Clock()


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.KEYDOWN:
            if game_state != 'play' and event.key == pygame.K_r:
                reset_game()


    if game_state == 'play': 
        player_group.update()
        enemy_group.update()
        bullets_group.update()

        
        hits = pygame.sprite.groupcollide(bullets_group, enemy_group, True, True)
        for bullet_hit_list in hits.values():
            score += len(bullet_hit_list)
            for _ in bullet_hit_list:
                spawn_enemy()
        

        player_hits_enemies = pygame.sprite.spritecollide(player, enemy_group, True)
        if player_hits_enemies:
            missed_enemies_count += len(player_hits_enemies)
            for _ in player_hits_enemies:
                spawn_enemy() 

        
        if score >= SCORE_TO_WIN:
            game_state = 'win'
            pygame.mixer.music.stop() 
        
       
        if missed_enemies_count >= MAX_MISSED:
            game_state = 'lose'
            pygame.mixer.music.stop()


    window.blit(background, (0, 0)) 

    if game_state == 'play':
        player_group.draw(window)
        enemy_group.draw(window)
        bullets_group.draw(window)

        
        score_text = score_font.render(f"Счет: {score}", True, white)
        window.blit(score_text, (10, 10))

      
        missed_text = score_font.render(f"Пропущено: {missed_enemies_count}/{MAX_MISSED}", True, white)
        window.blit(missed_text, (10, 40))

    elif game_state == 'win':
        win_text = big_font.render("ПОБЕДА!", True, green)
        win_rect = win_text.get_rect(center=(window_width // 2, window_height // 2 - 30))
        window.blit(win_text, win_rect)
        
        restart_text = score_font.render("Нажмите 'R' для перезапуска", True, white)
        restart_rect = restart_text.get_rect(center=(window_width // 2, window_height // 2 + 30))
        window.blit(restart_text, restart_rect)
    
    elif game_state == 'lose':
        lose_text = big_font.render("ПОРАЖЕНИЕ!", True, red)
        lose_rect = lose_text.get_rect(center=(window_width // 2, window_height // 2 - 30))
        window.blit(lose_text, lose_rect)

        restart_text = score_font.render("Нажмите 'R' для перезапуска", True, white)
        restart_rect = restart_text.get_rect(center=(window_width // 2, window_height // 2 + 30))
        window.blit(restart_text, restart_rect)

    pygame.display.flip() 
    clock.tick(FPS) 

pygame.quit() 
 