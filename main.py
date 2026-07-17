import pygame
import random
pygame.init()
pygame.mixer.init()
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Bird")
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
LIGHT_BLUE = (173, 216, 230)
GREEN = (50, 200, 50)
DARK_GREEN = (34, 139, 34)
RED = (200, 50, 50)
YELLOW = (255, 223, 0)

font_large = pygame.font.SysFont("Arial", 40, bold=True)
font_medium = pygame.font.SysFont("Arial", 26)
font_small = pygame.font.SysFont("Arial", 18)
pygame.mixer.music.load("assets/music/music.mp3")
pygame.mixer.music.play(-1)
bg_img = pygame.image.load("assets/img/background.png").convert_alpha()
bg_img = pygame.transform.scale(bg_img, (SCREEN_WIDTH, SCREEN_HEIGHT))

play_img = pygame.image.load("assets/img/play-button.png").convert_alpha()
exit_img = pygame.image.load("assets/img/exit-button.png").convert_alpha()

def load_bird_animation(filename, target_witdh=45, target_height=34):
    sheet = pygame.image.load(filename).convert_alpha()
    sheet_w = sheet.get_width()
    frame_w = sheet_w // 4
    sheet_h = sheet.get_height()

    frames = []
    for i in range(4):
        frame_rect = pygame.Rect(i * frame_w, 0, frame_w, sheet_h)
        frame = sheet.subsurface(frame_rect)
        frame = pygame.transform.scale(frame, (target_witdh, target_height))
        frames.append(frame)
    return frames 
BIRDS_DATA = [load_bird_animation(f"assets/img/bird-{i}.png", 45, 34) for i in range(1, 8)]

game_state = "MAIN_MENU"
selected_bird_index = 0
gravity = 0.25
bird_movement = 0
bird_rect = pygame.Rect(100, 300, 45, 34)
pipe_list = []
SPAWNPIPE = pygame.USEREVENT
pygame.time.set_timer(SPAWNPIPE, 1400)
pipe_heghts = [200, 250, 300, 350, 400, 450, 500]
pipe_speed = 5
pipe_gap = 150

score = 0 
high_score = 0
can_score = True

def draw_text(text, font, color, surface, x, y):
    text_obj = font.render(text, True, color)
    text_rect = text_obj.get_rect()
    text_rect.center = (x, y)
    surface.blit(text_obj, text_rect)

def create_pipe():
    random_pipe_pos = random.choice(pipe_heghts)
    bottom_pipe = pygame.Rect(SCREEN_WIDTH, random_pipe_pos, 70, SCREEN_HEIGHT)
    top_pipe = pygame.Rect( SCREEN_WIDTH, random_pipe_pos - pipe_gap - SCREEN_HEIGHT, 70, SCREEN_HEIGHT)
    return bottom_pipe, top_pipe

def move_pipes(pipes):
    for pipe in pipes:
        pipe.centerx -= pipe_speed
    visible_pipes = [pipe for pipe in pipes if pipe.right > -50]
    return visible_pipes

def draw_pipes(pipes):
    for pipe in pipes:
        pygame.draw.rect(screen, DARK_GREEN, pipe, border_radius=3)
        inner_rect = pipe.inflate(-8, -8)
        pygame.draw.rect(screen, GREEN, inner_rect, border_radius=3)

def check_collision(pipes):
    for pipe in pipes:
        if bird_rect.colliderect(pipe):
            return False
    if bird_rect.top <= 0 or bird_rect.bottom >= SCREEN_HEIGHT:
        return False
    return True

def reset_game():
    global bird_movement, score, can_score
    pipe_list.clear()
    bird_rect.center = (100, 300)
    bird_movement = 0
    score = 0 
    can_score = True 

class ImageButton:
    def __init__(self, image, x, y, width=220, height=90):
        self.image = pygame.transform.scale(image, (width, height))
        self.rect = self.image.get_rect(center=(x, y))

    def draw (self, suface):
        suface.blit(self.image, self.rect)

    def check_hover(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)
    
class TextButton:
    def __init__(self, text, x, y, width, height, normal_color, hover_color):
        self.text = text
        self.rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
        self.normal_color = normal_color
        self.hover_color = hover_color
        self.current_color = normal_color

    def draw(self, surface):
        pygame.draw.rect(surface, self.current_color, self.rect, border_radius=10)
        draw_text(self.text, font_medium, BLACK, surface, self.rect.centerx, self.rect.centery)

    def check_hover(self, mouse_pos):
        if self.rect.collidepoint(mouse_pos):
            self.current_color = self.hover_color
            return True
        else:
            self.current_color = self.normal_color
            return False
        
play_button = ImageButton(play_img, SCREEN_WIDTH // 2, 250)
exit_button = ImageButton(exit_img, SCREEN_WIDTH // 2, 370)

back_button = TextButton("Back to Menu", 100, 40, 150, 40, GRAY, WHITE)
restart_button = TextButton("RESTART", SCREEN_WIDTH // 2, 320, 200, 50, GREEN, (80, 230, 80))
menu_button = TextButton("MEIN MENU", SCREEN_WIDTH // 2, 390, 200, 50, GRAY, WHITE)

clock = pygame.time.Clock()
running = True

while running:
    mouse_pos = pygame.mouse.get_pos()

    current_frame_idx = (pygame.time.get_ticks() // 100) % 4

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button ==1:
                if game_state == "MAIN_MENU":
                    if play_button.check_hover(mouse_pos):
                        game_state = "CHARACTER_SELECT"
                    elif exit_button.check_hover(mouse_pos):
                        running = False

                elif game_state == "CHARACTER_SELECT":
                    if back_button.check_hover(mouse_pos):
                        game_state = "MAIN_MENU"
                    else:
                        cell_w, cell_h = 70, 60
                        spacing = 20
                        start_x = (SCREEN_WIDTH - (2 *cell_w + spacing)) // 2
                        start_y = 140

                        for i in range (len(BIRDS_DATA)):
                            row = i // 2
                            col = i % 2
                            x = start_x + col * (cell_w + spacing)
                            y = start_y + row * (cell_h + spacing)
                            bird_box = pygame.Rect(x, y, cell_w, cell_h)

                            if bird_box.collidepoint(mouse_pos):
                                selected_bird_index = i
                                reset_game()
                                game_state = "GAMEPLAY"

                elif game_state == "GAMEPLAY":
                    bird_movement = 0
                    bird_movement -= 6.5

                elif game_state == "GAME_OVER":
                    if restart_button.check_hover(mouse_pos):
                        reset_game()
                        game_state = "GAMEPLAY"
                    elif menu_button.check_hover(mouse_pos):
                        game_state = "MAIN_MENU"

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if game_state == "GAMEPLAY":
                    bird_movement = 0
                    bird_movement -= 6.5
                elif game_state == "GAME_OVER":
                    reset_game()
                    game_state = "GAMEPLAY"

        if event.type == SPAWNPIPE and game_state == "GAMEPLAY":
            pipe_list.extend(create_pipe())
    
    if game_state == "MAIN_MENU":
        screen.blit(bg_img, (0, 0))
        draw_text("FAAPPY BIRD", font_large, WHITE, screen, SCREEN_WIDTH // 2, 120)

        play_button.draw(screen)
        exit_button.draw(screen)

    elif game_state == "CHARACTER_SELECT":
        screen.blit(bg_img, (0,0))
        draw_text("SELECT YOUR BIRD", font_large, WHITE, screen, SCREEN_WIDTH // 2, 60)

        back_button.check_hover(mouse_pos)
        back_button.draw(screen)

        cell_w, cell_h = 70, 60
        spacing = 20
        start_x = (SCREEN_WIDTH - (2 * cell_w + spacing)) // 2
        start_y = 140

        for i in range(len(BIRDS_DATA)):
            row = i // 2
            col = i % 2
            x = start_x + col * (cell_w + spacing)
            y = start_y + row * (cell_h + spacing)
            bird_box = pygame.Rect(x, y, cell_w, cell_h)

            if bird_box.collidepoint(mouse_pos):
                pygame.draw.rect(screen, WHITE, bird_box, border_radius=8)
            else:
                pygame.draw.rect(screen, (0, 0, 0, 100), bird_box, border_radius=8)
            pygame.draw.rect(screen, BLACK, bird_box, 2, border_radius=8)

            current_bird_frames = BIRDS_DATA[i]
            animated_frame = current_bird_frames[current_frame_idx]
            frame_rect = animated_frame.get_rect(center=bird_box.center)
            screen.blit(animated_frame, frame_rect)

            draw_text(str(i + 1), font_small, WHITE, screen, bird_box.x - 15, bird_box.centery)

    elif game_state == "GAMEPLAY":
        bird_movement += gravity
        bird_rect.centery += int(bird_movement)

        pipe_list = move_pipes(pipe_list)

        if not check_collision(pipe_list):
            if score > high_score:
                high_score = score
            game_state = "GAME_OVER"

        if len(pipe_list) > 0:
            for pipe in pipe_list:
                if 95 < pipe.centerx < 105 and can_score:
                    score += 1
                    can_score = False
                if pipe.centerx < 0:
                    can_score = True 

        screen.blit(bg_img, (0, 0))
        draw_pipes(pipe_list)

        selected_farmes = BIRDS_DATA[selected_bird_index]
        current_bird_image = selected_farmes[current_frame_idx]
        rotated_bird = pygame.transform.rotate(current_bird_image, -bird_movement * 3)
        rotate_rect = rotated_bird.get_rect(center=bird_rect.center)

        screen.blit(rotated_bird, rotate_rect)
        draw_text(f"Score: {score}", font_large, WHITE, screen, SCREEN_WIDTH // 2, 50)

    elif game_state == "GAME_OVER":
        screen.blit(bg_img, (0, 0))
        draw_pipes(pipe_list)

        selected_farmes = BIRDS_DATA[selected_bird_index]
        screen.blit(selected_farmes[0], bird_rect)

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        draw_text("GAME OVER", font_large, RED, screen, SCREEN_WIDTH // 2, 150)
        draw_text(f"Score: {score}", font_medium, WHITE, screen, SCREEN_WIDTH // 2, 220)
        draw_text(f"Best Score: {high_score}", font_medium, YELLOW, screen, SCREEN_WIDTH // 2, 260)

        restart_button.check_hover(mouse_pos)
        menu_button.check_hover(mouse_pos)
        restart_button.draw(screen)
        menu_button.draw(screen)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()