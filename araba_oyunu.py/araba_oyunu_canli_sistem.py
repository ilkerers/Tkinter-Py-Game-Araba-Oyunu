import pygame
import random
import os
import sys

# Renkler
WHITE = (255, 255, 255)
DARK_GRAY = (30, 30, 30)
BUTTON_COLOR = (100, 200, 100)
BUTTON_HOVER = (150, 255, 150)

# Ekran ayarları
WIDTH, HEIGHT = 480, 640
FPS = 60
LANE_COUNT = 3
LANE_WIDTH = WIDTH // LANE_COUNT

# Pygame başlat
pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mini Dr. Driving")
clock = pygame.time.Clock()

# ASSETS klasörü
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# Görsel yükleyici
def load_image(name, size=None):
    path = os.path.join(ASSETS_DIR, name + ".png")
    image = pygame.image.load(path).convert_alpha()
    if size:
        image = pygame.transform.scale(image, size)
    return image

# Ses yükleyici
def load_sound(name):
    return pygame.mixer.Sound(os.path.join(ASSETS_DIR, name))

# Müzik çalma
def play_music():
    try:
        pygame.mixer.music.load(os.path.join(ASSETS_DIR, "music.ogg"))
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(-1)
    except:
        print("Müzik yüklenemedi")

# Menü butonu çizme
def draw_button(text, rect, hover=False):
    color = BUTTON_HOVER if hover else BUTTON_COLOR
    pygame.draw.rect(screen, color, rect, border_radius=10)
    font = pygame.font.SysFont("Arial", 28)
    label = font.render(text, True, (0, 0, 0))
    label_rect = label.get_rect(center=rect.center)
    screen.blit(label, label_rect)

# Menü gösterme
def show_menu():
    while True:
        screen.fill(DARK_GRAY)
        play_button = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 - 60, 200, 50)
        quit_button = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 20, 200, 50)

        mouse_pos = pygame.mouse.get_pos()
        mouse_click = pygame.mouse.get_pressed()

        draw_button("Oyunu Başlat", play_button, play_button.collidepoint(mouse_pos))
        draw_button("Çıkış", quit_button, quit_button.collidepoint(mouse_pos))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        if play_button.collidepoint(mouse_pos) and mouse_click[0]:
            break
        if quit_button.collidepoint(mouse_pos) and mouse_click[0]:
            pygame.quit()
            sys.exit()

        pygame.display.flip()
        clock.tick(FPS)

# Oyun bittiyse göster
def show_game_over():
    global high_score, score

    if score > high_score:
        high_score = score

    font_large = pygame.font.SysFont("Arial", 48)
    game_over_text = font_large.render("GAME OVER", True, (255, 0, 0))
    game_over_rect = game_over_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 50))

    high_score_text = font.render(f"High Score: {high_score}", True, WHITE)
    high_score_rect = high_score_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 10))

    continue_text = font.render("Devam etmek için bir tuşa basın...", True, WHITE)
    continue_rect = continue_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 60))

    screen.blit(game_over_text, game_over_rect)
    screen.blit(high_score_text, high_score_rect)
    screen.blit(continue_text, continue_rect)
    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                waiting = False

# Oyunu sıfırla
def reset_game():
    global score, lives, enemies, bonuses, player_rect
    score = 0
    lives = 3
    enemies.clear()
    bonuses.clear()
    player_rect.center = (WIDTH//2, HEIGHT - 100)

# Can çizimi
def draw_hearts():
    for i in range(lives):
        screen.blit(heart_img, (10 + i * 40, 10))

# Düşman üret
def spawn_enemy():
    lane = random.randint(0, LANE_COUNT - 1)
    x = lane * LANE_WIDTH + (LANE_WIDTH - enemy_img.get_width()) // 6
    x = max(5, min(x, WIDTH - enemy_img.get_width() - 4))
    rect = enemy_img.get_rect(topleft=(x, -enemy_img.get_height()))
    enemies.append(rect)

# Bonus üret
def spawn_bonus():
    lane = random.randint(0, LANE_COUNT - 1)
    x = lane * LANE_WIDTH + (LANE_WIDTH - bonus_img.get_width()) // 2
    rect = bonus_img.get_rect(topleft=(x, -bonus_img.get_height()))
    bonuses.append(rect)

# Oyun başlat
def start_game():
    global score, lives, enemies, bonuses, player_rect, scroll_y

    score = 0
    lives = 3
    enemies.clear()
    bonuses.clear()
    player_rect.center = (WIDTH // 2, HEIGHT - 100)
    scroll_y = 0
    speed_y = 5
    enemy_timer = 0
    bonus_timer = 0
    running = True

    while running:
        clock.tick(FPS)
        screen.fill((0, 0, 0))

        # Arka plan
        scroll_y = (scroll_y + speed_y) % HEIGHT
        screen.blit(road_img, (0, scroll_y - HEIGHT))
        screen.blit(road_img, (0, scroll_y))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player_rect.left > 60:
            player_rect.x -= 5
        if keys[pygame.K_RIGHT] and player_rect.right < WIDTH - 60:
            player_rect.x += 5
        if keys[pygame.K_UP]:
            speed_y = 10
        elif keys[pygame.K_DOWN]:
            speed_y = 2
        else:
            speed_y = 5

        # Düşman ve bonus üretimi
        enemy_timer += 1
        if enemy_timer > 30:
            spawn_enemy()
            enemy_timer = 0

        bonus_timer += 1
        if bonus_timer > 60:
            spawn_bonus()
            bonus_timer = 0

        # Düşman hareketleri
        for enemy in enemies[:]:
            enemy.y += speed_y
            screen.blit(enemy_img, enemy)
            if enemy.colliderect(player_rect):
                crash_sfx.play()
                lives -= 1
                enemies.remove(enemy)
                if lives <= 0:
                    show_game_over()
                    return  # Menüye geri dön
            elif enemy.top > HEIGHT:
                enemies.remove(enemy)

        # Bonuslar
        for bonus in bonuses[:]:
            bonus.y += speed_y
            screen.blit(bonus_img, bonus)
            if bonus.colliderect(player_rect):
                bonus_sfx.play()
                score += 10
                bonuses.remove(bonus)
            elif bonus.top > HEIGHT:
                bonuses.remove(bonus)

        screen.blit(player_img, player_rect)
        draw_hearts()
        score_text = font.render(f"Skor: {score}", True, WHITE)
        high_score_text = font.render(f"En Yüksek: {high_score}", True, WHITE)
        screen.blit(score_text, (WIDTH - 150, 10))
        screen.blit(high_score_text, (WIDTH - 150, 40))
        pygame.display.flip()

# Assets yükleme
player_img = load_image("player_car", (60, 120))
enemy_img = load_image("enemy_car", (60, 120))
bonus_img = load_image("bonus", (40, 40))
heart_img = load_image("heart", (30, 30))
road_img = load_image("road", (WIDTH, HEIGHT))
crash_sfx = load_sound("crash.wav")
bonus_sfx = load_sound("bonus.wav")
font = pygame.font.SysFont("Arial", 24)

# Değişkenler
player_rect = player_img.get_rect(center=(WIDTH // 2, HEIGHT - 100))
enemies = []
bonuses = []
score = 0
high_score = 0
lives = 3
scroll_y = 0

# Müzik başlat ve oyun döngüsü
play_music()
while True:
    show_menu()
    start_game()




