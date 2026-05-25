import pygame
import sys
import os
import json
import random


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

import time

# ------------------- CONFIG -------------------
WIDTH, HEIGHT = 500, 650

# ------------------- INITIALIZE PYGAME -------------------
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hungry Catcher")
clock = pygame.time.Clock()

# ------------------- LOAD SOUNDS -------------------
select_sound = pygame.mixer.Sound(resource_path("sound/select.wav"))
pygame.mixer.music.load(resource_path("sound/bgmusic.wav"))
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

# ------------------- SETTINGS FILE -------------------
SETTINGS_FILE = resource_path("settings.json")

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r") as f:
            return json.load(f)
    return {"music_volume": 0.5, "effects_volume": 0.5}

def save_settings(settings):
    with open(SETTINGS_FILE, "w") as f:
        json.dump(settings, f)

settings = load_settings()
volume = settings.get("music_volume", 0.5)
effects_volume = settings.get("effects_volume", 0.5)
pygame.mixer.music.set_volume(volume)
select_sound.set_volume(effects_volume)

# ------------------- GLOBAL SELECTED PLAYER -------------------
selected_player_index = 0  # default player = MommyOni

# ------------------- LOAD IMAGES -------------------
def load_scaled_image(path, width=None, height=None):
    img = pygame.image.load(path).convert_alpha()
    if width and height:
        img = pygame.transform.scale(img, (width, height))
    elif width:
        w, h = img.get_size()
        img = pygame.transform.scale(img, (width, int(h * (width / w))))
    return img

# Load background and UI images
background = load_scaled_image(resource_path("images/background.jpg"), WIDTH, HEIGHT)
logo = load_scaled_image(resource_path("images/logo.png"), 490)
btn_play_original = pygame.image.load(resource_path("images/play.png")).convert_alpha()
btn_setting_original = pygame.image.load(resource_path("images/setting.png")).convert_alpha()
btn_quit_original = pygame.image.load(resource_path("images/quit.png")).convert_alpha()
game_mode_logo = load_scaled_image(resource_path("images/game_mode.png"), 360)
btn_arcade = load_scaled_image(resource_path("images/arcade.png"), 230, 25)
btn_versusai = load_scaled_image(resource_path("images/versusai.png"), 230, 25)
btn_timecatcher = load_scaled_image(resource_path("images/timecatcher.png"), 230, 25)
btn_back = load_scaled_image(resource_path("images/back.png"), 230, 25)
   
arrow_img = load_scaled_image(resource_path("images/arrow.png"), 40, 40)
btn_profile = pygame.image.load(resource_path("images/profile.png")).convert_alpha()
btn_sounds = pygame.image.load(resource_path("images/sounds.png")).convert_alpha()
btn_save = load_scaled_image(resource_path("images/save.png"), 120, 50)
btn_exit = load_scaled_image(resource_path("images/exit.png"), 120, 50)

# ------------------- BUTTON CLASS -------------------
class Button:
    def __init__(self, x, y, image, mode="mouse_hover"):
        self.mode, self.base_image = mode, image
        self.image = image
        self.rect = image.get_rect(center=(x, y))
        w, h = self.rect.size
        self.hover_image = pygame.transform.scale(image, (int(w*1.1), int(h*1.1)))

    def draw(self, surf, alpha=255):
        img = self.image if self.mode != "mouse_hover" else (
            self.hover_image if self.rect.collidepoint(pygame.mouse.get_pos()) else self.image
        )
        if alpha != 255:
            temp = pygame.Surface(img.get_size(), pygame.SRCALPHA)
            temp.blit(img, (0,0))
            temp.set_alpha(alpha)
            img = temp
        surf.blit(img, img.get_rect(center=self.rect.center))

    def set_hover(self, hover=True):
        if self.mode == "manual_hover":
            self.image = self.hover_image if hover else self.base_image
            self.rect = self.image.get_rect(center=self.rect.center)

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and self.rect.collidepoint(event.pos)

# ------------------- INTRO BUTTONS -------------------
BUTTON_WIDTH, BUTTON_HEIGHT = 120, 60
def scale_button(img):
    return pygame.transform.scale(img, (BUTTON_WIDTH, BUTTON_HEIGHT))

play_btn = Button(WIDTH//2, 120 + logo.get_height()//2 + 70 + BUTTON_HEIGHT//2, scale_button(btn_play_original))
setting_btn = Button(WIDTH//2, 0, scale_button(btn_setting_original))
quit_btn = Button(WIDTH//2, 0, scale_button(btn_quit_original))
buttons_spacing = 10
setting_btn.rect.centery = play_btn.rect.centery + BUTTON_HEIGHT + buttons_spacing
quit_btn.rect.centery = setting_btn.rect.centery + BUTTON_HEIGHT + buttons_spacing

# ------------------- GAME MODE MENU -------------------
button_center_x = WIDTH // 2
logo_pos_y_gm = -28
game_mode_pos_y = logo_pos_y_gm + logo.get_height() + 20
start_y_gm = game_mode_pos_y + game_mode_logo.get_height() + 30

arcade_btn = Button(button_center_x, start_y_gm, btn_arcade, mode="manual_hover")
versusai_btn = Button(button_center_x, start_y_gm + 50 + buttons_spacing, btn_versusai, mode="manual_hover")
back_btn = Button(button_center_x, start_y_gm + (50 + buttons_spacing)*2, btn_back, mode="manual_hover")
buttons_gm = [arcade_btn, versusai_btn, back_btn]
selected_index = 0

# ------------------- MAIN LOOP -------------------
def intro_menu():
    logo_y, velocity, rotation = -logo.get_height(), 0, 0
    gravity, bounce, rot_speed, falling, settled = 0.8, -0.6, 2, True, False
    alpha, fade_speed = 0, 5

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if settled and alpha >= 255:
                if play_btn.is_clicked(event): select_sound.play(); return "game_mode"
                if setting_btn.is_clicked(event): select_sound.play(); return "profile"
                if quit_btn.is_clicked(event): select_sound.play(); pygame.quit(); sys.exit()

        screen.blit(background, (0,0))
        if falling:
            velocity += gravity
            logo_y += velocity
            rotation += rot_speed
            if abs(rotation) > 10: rot_speed *= -1
            if logo_y >= 120:
                logo_y, velocity = 120, velocity*bounce
                if abs(velocity) < 1: falling, settled, rotation = False, True, 0

        rotated_logo = pygame.transform.rotate(logo, rotation)
        screen.blit(rotated_logo, rotated_logo.get_rect(center=(WIDTH//2, logo_y)))

        if settled:
            alpha = min(alpha+fade_speed, 255)
            for btn in [play_btn, setting_btn, quit_btn]:
                btn.draw(screen, alpha)

        pygame.display.update()
        clock.tick(60)

def game_mode_menu():
    global selected_index
    button_center_x = WIDTH // 2
    logo_pos_y_gm = -28
    game_mode_pos_y = logo_pos_y_gm + logo.get_height() + 20
    start_y_gm = game_mode_pos_y + game_mode_logo.get_height() + 30
    buttons_spacing = 10

    # Buttons (timecatcher first, arcade second, etc.)
    timecatcher_btn = Button(button_center_x, start_y_gm, btn_timecatcher, mode="manual_hover")
    arcade_btn = Button(button_center_x, start_y_gm + 50 + buttons_spacing, btn_arcade, mode="manual_hover")
    versusai_btn = Button(button_center_x, start_y_gm + (50 + buttons_spacing) * 2, btn_versusai, mode="manual_hover")
    back_btn = Button(button_center_x, start_y_gm + (50 + buttons_spacing) * 3, btn_back, mode="manual_hover")
    buttons_gm = [timecatcher_btn, arcade_btn, versusai_btn, back_btn]  # Updated order
    selected_index = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_index = (selected_index - 1) % len(buttons_gm)
                    select_sound.play()
                elif event.key == pygame.K_DOWN:
                    selected_index = (selected_index + 1) % len(buttons_gm)
                    select_sound.play()
                elif event.key in [pygame.K_RETURN, pygame.K_KP_ENTER]:
                    select_sound.play()
                    # Return based on selected button (updated order)
                    if selected_index == 0:
                        return "timecatcher"   # Timecatcher (first)
                    elif selected_index == 1:
                        return "healthy_foods"  # Arcade
                    elif selected_index == 2:
                        return "crazy_mode"    # Versus AI
                    elif selected_index == 3:
                        return "intro"         # Back

        # Update hover states
        for i, btn in enumerate(buttons_gm):
            btn.set_hover(i == selected_index)

        # Draw background and logo
        screen.blit(background, (0, 0))
        screen.blit(logo, (WIDTH//2 - logo.get_width()//2, logo_pos_y_gm))
        screen.blit(game_mode_logo, (WIDTH//2 - game_mode_logo.get_width()//2, game_mode_pos_y))

        # Draw buttons
        for btn in buttons_gm:
            btn.draw(screen)

        # Draw arrow for keyboard selection
        arrow_x = button_center_x - 170
        arrow_y = buttons_gm[selected_index].rect.centery - arrow_img.get_height()//2
        screen.blit(arrow_img, (arrow_x, arrow_y))

        pygame.display.update()
        clock.tick(60)

# ------------------- TIME CATCHER INTERFACE (PLACEHOLDER) --------------------
def time_catcher_interface():
    global selected_player_index
    import random, time
    import pygame
    import os
    import sys

    # ------------------- CONFIG -------------------
    WIDTH, HEIGHT = 500, 650
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Hungry Catcher")
    clock = pygame.time.Clock()

    # Helper to load and scale images
    def load_scaled_image(path, width, height):
        return pygame.transform.scale(pygame.image.load(path).convert_alpha(), (width, height))

    # ------------------- ASSETS -------------------
    background = load_scaled_image(resource_path("images/main_background.png"), WIDTH, HEIGHT)
    timeboard_img = load_scaled_image(resource_path("images/timeboard.png"), 150, 55)
    timeboard_rect = timeboard_img.get_rect(topleft=(10, 10))  # Original position, as per your request to not move the background

    profile_images = [
        load_scaled_image(resource_path("images/MommyOni.png"), 100, 120),
        load_scaled_image(resource_path("images/SarahDu30.png"), 100, 120),
        load_scaled_image(resource_path("images/Sierra.png"), 100, 120),
        load_scaled_image(resource_path("images/Loffy.png"), 100, 120),
        load_scaled_image(resource_path("images/Chappy.png"), 100, 120),
        load_scaled_image(resource_path("images/Rob.png"), 100, 120),
        load_scaled_image(resource_path("images/BotangIna.png"), 100, 120),
    ]
    player_img = profile_images[selected_player_index]
    player_rect = player_img.get_rect(midbottom=(WIDTH//2, HEIGHT - 50))
    player_speed = 7

    food_images = [
        load_scaled_image(resource_path("images/corn.png"), 60, 60),
        load_scaled_image(resource_path("images/grapes.png"), 60, 60),
        load_scaled_image(resource_path("images/apple.png"), 60, 60),
        load_scaled_image(resource_path("images/carrot.png"), 60, 60),
        load_scaled_image(resource_path("images/mango.png"), 60, 60),
        load_scaled_image(resource_path("images/eggplant.png"), 60, 60),
        load_scaled_image(resource_path("images/broccoli.png"), 60, 60)
    ]
    poison_img = load_scaled_image(resource_path("images/poison.png"), 60, 60)
    clock_img = load_scaled_image(resource_path("images/clock.png"), 60, 60)

    score_board_img = load_scaled_image(resource_path("images/greenborder.png"), 160, 50)
    score = 0
    score_bounce_timer = 0
    score_bounce_duration = 15

    # Fonts
    game_over_font = pygame.font.SysFont("Comic Sans MS", 48, bold=True)
    font_score = pygame.font.SysFont("Comic Sans MS", 24, bold=True)
    back_button_font = pygame.font.SysFont("Comic Sans MS", 24, bold=True)
    time_font = pygame.font.SysFont("Comic Sans MS", 24, bold=True)
    effect_font = pygame.font.SysFont("Comic Sans MS", 32, bold=True)
    best_score_font = pygame.font.SysFont("Comic Sans MS", 28, bold=True)
    try_again_font = pygame.font.SysFont("Comic Sans MS", 36, bold=True)
    yes_no_font = pygame.font.SysFont("Comic Sans MS", 28, bold=True)
    yes_no_hover_font = pygame.font.SysFont("Comic Sans MS", 32, bold=True)  # Larger font for hover

    # Floating texts + glow
    floating_texts = []
    glow_alpha = 0
    glow_color = (0, 0, 0)

    # Sounds
    catch_sound = pygame.mixer.Sound(resource_path("sound/catch.wav"))
    poison_sound = pygame.mixer.Sound(resource_path("sound/bomb.wav"))
    clock_sound = pygame.mixer.Sound(resource_path("sound/levelup.wav"))
    # select.wav (you confirmed this name) - used for hover enter & click
    back_button_sound = pygame.mixer.Sound(resource_path("sound/select.wav"))

    # Set volumes based on global effects_volume (adjustable via Sound menu)
    catch_sound.set_volume(effects_volume)
    poison_sound.set_volume(effects_volume)
    clock_sound.set_volume(effects_volume)
    back_button_sound.set_volume(effects_volume)

    # Background music
    try:
        pygame.mixer.music.load(resource_path("sound/game_mode.ogg"))
        pygame.mixer.music.play(-1)
    except:
        pass

    # Falling objects
    falling_objects = []
    spawn_timer = 0
    spawn_delay = 40
    angular_speed_min, angular_speed_max = 3, 10
    base_fall_speed = 7  # initial falling speed

    # Time
    level_time = 60
    level_start_time = time.time()
    time_up = False
    time_up_alpha = 0
    time_up_timer = 0

    # Back (arrow) button
    try:
        back_button_img = load_scaled_image(resource_path("images/menu_button.png"), 40, 35)
        back_button_rect = back_button_img.get_rect(topright=(WIDTH - 10, 20))
    except:
        back_button_text = back_button_font.render("Back", True, (255, 255, 255))
        back_button_rect = back_button_text.get_rect(topright=(WIDTH - 10, 10))
        back_button_img = None

    # High score
    high_score_file = resource_path("high_score.txt")
    try:
        with open(high_score_file, "r") as f:
            high_score = int(f.read().strip())
    except:
        high_score = 0

    # ------------------- MECHANICS SCREEN -------------------
    mechanics_img = load_scaled_image(resource_path("images/mechanics.png"), 450, 180)
    mechanics_rect = mechanics_img.get_rect(center=(WIDTH//2, 170))

    play_button_img = load_scaled_image(resource_path("images/play_button.png"), 180, 60)
    play_button_rect = play_button_img.get_rect(center=(WIDTH//2, 500))

    best_score_text = f"Best Score: {high_score}"
    best_rect_center = (WIDTH//2, HEIGHT//2 + 50)

    fade_alpha = 0
    fade_duration = 120
    showing_mechanics = True

    while showing_mechanics:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if play_button_rect.collidepoint(event.pos):
                    try: back_button_sound.play()
                    except: pass
                    showing_mechanics = False

        mouse_pos = pygame.mouse.get_pos()
        button_img_to_draw = play_button_img
        if play_button_rect.collidepoint(mouse_pos):
            button_img_to_draw = load_scaled_image(resource_path("images/play_button.png"), 190, 65)
            hover_rect = button_img_to_draw.get_rect(center=play_button_rect.center)
        else:
            hover_rect = play_button_rect

        # Draw mechanics screen
        screen.blit(background, (0, 0))
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 150))
        screen.blit(overlay, (0,0))

        fade_alpha = min(fade_alpha + 255 / fade_duration, 255)

        temp_mech_img = mechanics_img.copy()
        temp_mech_img.set_alpha(fade_alpha)
        screen.blit(temp_mech_img, mechanics_rect)

        best_surface = best_score_font.render(best_score_text, True, (0,0,0))
        best_surface.set_alpha(fade_alpha)
        screen.blit(best_surface, best_surface.get_rect(center=best_rect_center))

        temp_button = button_img_to_draw.copy()
        temp_button.set_alpha(fade_alpha)
        screen.blit(temp_button, hover_rect)

        pygame.display.update()
        clock.tick(60)

    # ------------------- PAUSE MENU SETUP -------------------
    try:
        pause_bg = load_scaled_image(resource_path("images/game_pause.png"), 360, 360)
    except:
        pause_bg = pygame.Surface((360, 360), pygame.SRCALPHA)
        pause_bg.fill((240,240,240, 230))
    pause_rect = pause_bg.get_rect(center=(WIDTH//2, HEIGHT//2))

    try:
        resume_img = load_scaled_image(resource_path("images/game_resume.png"), 220, 75)  # Made larger
    except:
        resume_img = pygame.Surface((220,75), pygame.SRCALPHA)
        resume_img.fill((100,200,100))
    try:
        new_img = load_scaled_image(resource_path("images/game_new.png"), 220, 75)  # Made larger
    except:
        new_img = pygame.Surface((220,75), pygame.SRCALPHA)
        new_img.fill((100,100,200))
    try:
        quit_img = load_scaled_image(resource_path("images/game_quit.png"), 220, 75)  # Made larger
    except:
        quit_img = pygame.Surface((220,75), pygame.SRCALPHA)
        quit_img.fill((200,100,100))

    # Position buttons inside pause bg (stacked: Resume, New Game, Quit) with added spacing
    resume_rect = resume_img.get_rect(center=(pause_rect.centerx, pause_rect.top + 110))
    new_rect = new_img.get_rect(center=(pause_rect.centerx, pause_rect.top + 200))  # Increased spacing
    quit_rect = quit_img.get_rect(center=(pause_rect.centerx, pause_rect.top + 290))  # Increased spacing

    # Hover state trackers to play sound once on hover enter (only for arrow, not these buttons)
    hover_state = {"arrow": False}  # Removed resume, new, quit from hover_state

    # Helper to draw a hover-scaled button and return its rect for click checks
    def draw_button_with_hover(img, base_rect, hover_scale=1.1):
        mx, my = pygame.mouse.get_pos()
        hovered = base_rect.collidepoint((mx, my))
        if hovered:
            # scale up by hover_scale (keeping center)
            new_w = int(base_rect.width * hover_scale)
            new_h = int(base_rect.height * hover_scale)
            scaled = pygame.transform.smoothscale(img, (new_w, new_h))
            scaled_rect = scaled.get_rect(center=base_rect.center)
            screen.blit(scaled, scaled_rect.topleft)
            return hovered, scaled_rect
        else:
            screen.blit(img, base_rect.topleft)
            return hovered, base_rect

    # ------------------- TRY AGAIN DIALOG SETUP -------------------
    try_again_text = try_again_font.render("Try again?", True, (255, 255, 255))
    try_again_rect = try_again_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 100))

    yes_text = yes_no_font.render("Yes", True, (0, 255, 0))
    yes_rect = yes_text.get_rect(center=(WIDTH//2 - 50, HEIGHT//2 + 150))

    no_text = yes_no_font.render("No", True, (255, 0, 0))
    no_rect = no_text.get_rect(center=(WIDTH//2 + 50, HEIGHT//2 + 150))

    # ------------------- MAIN GAME LOOP -------------------
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if back_button_rect.collidepoint(event.pos):
                    # Instead of directly going to game_mode, open the pause menu
                    try: back_button_sound.play()
                    except: pass

                    # ---- Pause menu loop ----
                    paused = True
                    while paused:
                        for pe in pygame.event.get():
                            if pe.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()
                            elif pe.type == pygame.MOUSEBUTTONDOWN:
                                if resume_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    paused = False
                                    break
                                elif new_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    # Reset game state for new game
                                    score = 0
                                    score_bounce_timer = 0
                                    falling_objects = []
                                    spawn_timer = 0
                                    floating_texts = []
                                    glow_alpha = 0
                                    level_start_time = time.time()
                                    time_up = False
                                    time_up_alpha = 0
                                    time_up_timer = 0
                                    paused = False
                                    break
                                elif quit_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    # stop music, play bgmusic, return to game_mode
                                    try:
                                        pygame.mixer.music.stop()
                                        pygame.mixer.music.load(resource_path("sound/bgmusic.wav"))
                                        pygame.mixer.music.play(-1)
                                    except:
                                        pass
                                    return "game_mode"

                        # draw pause menu frame
                        screen.blit(background, (0,0))

                        # dark overlay
                        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                        overlay.fill((0,0,0,150))
                        screen.blit(overlay, (0,0))

                        # pause window
                        screen.blit(pause_bg, pause_rect.topleft)

                        # draw buttons with hover; NO hover sound for these buttons
                        hovered_resume, resume_draw_rect = draw_button_with_hover(resume_img, resume_rect)
                        # Removed hover sound play

                        hovered_new, new_draw_rect = draw_button_with_hover(new_img, new_rect)
                        # Removed hover sound play

                        hovered_quit, quit_draw_rect = draw_button_with_hover(quit_img, quit_rect)
                        # Removed hover sound play

                        pygame.display.update()
                        clock.tick(60)
                    # ---- end pause menu loop ----

                # Backspace (also pause)
                if back_button_rect.collidepoint(event.pos) and event.button == 1:
                    # already handled; safe-guard
                    pass

                # (No other mouse clicks in main loop; collisions handled below)

            # Allow keyboard to pause with BACKSPACE as before, but now it opens pause menu instead of immediate return
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    try: back_button_sound.play()
                    except: pass
                    # Open same pause menu as above
                    paused = True
                    while paused:
                        for pe in pygame.event.get():
                            if pe.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()
                            elif pe.type == pygame.MOUSEBUTTONDOWN:
                                if resume_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    paused = False
                                    break
                                elif new_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    # Reset game state for new game
                                    score = 0
                                    score_bounce_timer = 0
                                    falling_objects = []
                                    spawn_timer = 0
                                    floating_texts = []
                                    glow_alpha = 0
                                    level_start_time = time.time()
                                    time_up = False
                                    time_up_alpha = 0
                                    time_up_timer = 0
                                    paused = False
                                    break
                                elif quit_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    try:
                                        pygame.mixer.music.stop()
                                        pygame.mixer.music.load(resource_path("sound/bgmusic.wav"))
                                        pygame.mixer.music.play(-1)
                                    except:
                                        pass
                                    return "game_mode"

                        # draw pause menu frame (same as above)
                        screen.blit(background, (0,0))
                        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                        overlay.fill((0,0,0,150))
                        screen.blit(overlay, (0,0))
                        screen.blit(pause_bg, pause_rect.topleft)

                        hovered_resume, resume_draw_rect = draw_button_with_hover(resume_img, resume_rect)
                        # Removed hover sound play

                        hovered_new, new_draw_rect = draw_button_with_hover(new_img, new_rect)
                        # Removed hover sound play

                        hovered_quit, quit_draw_rect = draw_button_with_hover(quit_img, quit_rect)
                        # Removed hover sound play

                        pygame.display.update()
                        clock.tick(60)

        # ---- keyboard movement ----
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: player_rect.x -= player_speed
        if keys[pygame.K_RIGHT]: player_rect.x += player_speed

        player_rect.x = max(0, min(WIDTH - player_rect.width, player_rect.x))

        # Determine fall speed based on score thresholds
        if score < 20:
            fall_speed = base_fall_speed
        elif score < 40:
            fall_speed = base_fall_speed + 2
        elif score < 60:
            fall_speed = base_fall_speed + 4
        elif score < 80:
            fall_speed = base_fall_speed + 6
        else:
            fall_speed = base_fall_speed + 8

        # GAMEPLAY LOGIC
        if not time_up:
            elapsed_time = time.time() - level_start_time
            remaining_time = max(0, level_time - elapsed_time)

            if remaining_time <= 0:
                time_up = True
                time_up_alpha = 0
                time_up_timer = 120
                try: clock_sound.play()
                except: pass

            spawn_timer += 1
            if spawn_timer >= spawn_delay:
                spawn_timer = 0

                active_poison = sum(1 for o in falling_objects if o[2] == "poison")
                active_clock = sum(1 for o in falling_objects if o[2] == "clock")

                food_chance = random.randint(1, 100)
                if food_chance <= 50:
                    surf = random.choice(food_images).copy()
                    obj_type = "food"
                else:
                    if active_poison > active_clock:
                        surf = clock_img.copy()
                        obj_type = "clock"
                    elif active_clock > active_poison:
                        surf = poison_img.copy()
                        obj_type = "poison"
                    else:
                        if random.choice([True, False]):
                            surf = poison_img.copy()
                            obj_type = "poison"
                        else:
                            surf = clock_img.copy()
                            obj_type = "clock"

                x_pos = random.randint(20, WIDTH - 20)
                rect = surf.get_rect(midtop=(x_pos, -50))
                angle = random.uniform(0, 360)
                ang_speed = random.choice([-1, 1]) * random.randint(angular_speed_min, angular_speed_max)
                obj_id = id(rect) ^ random.getrandbits(16)
                falling_objects.append([surf, rect, obj_type, angle, ang_speed, obj_id])

            for obj in falling_objects[:]:
                surf, rect, obj_type, angle, ang_speed, _ = obj
                rect.y += fall_speed  # apply dynamic fall speed
                angle = (angle + ang_speed) % 360
                obj[3] = angle
                rotated = pygame.transform.rotate(surf, angle)
                rotated_rect = rotated.get_rect(center=rect.center)

                if rotated_rect.colliderect(player_rect):
                    if obj_type == "poison":
                        try: poison_sound.play()
                        except: pass
                        level_start_time -= 10
                        glow_alpha = 255
                        glow_color = (255, 0, 0)
                        floating_texts.append(["-10s", (player_rect.centerx, player_rect.top - 20), 255])
                        falling_objects.remove(obj)
                        continue
                    elif obj_type == "clock":
                        try: clock_sound.play()
                        except: pass
                        level_start_time += 10
                        glow_alpha = 255
                        glow_color = (0, 255, 0)
                        floating_texts.append(["+10s", (player_rect.centerx, player_rect.top - 20), 255])
                        falling_objects.remove(obj)
                        continue
                    else:
                        try: catch_sound.play()
                        except: pass
                        falling_objects.remove(obj)
                        score += 1
                        score_bounce_timer = score_bounce_duration
                        continue

                if rect.top > HEIGHT:
                    falling_objects.remove(obj)

        # DRAW
        screen.blit(background, (0,0))
        screen.blit(player_img, player_rect)

        for surf, rect, obj_type, angle, ang_speed, _ in falling_objects:
            rotated = pygame.transform.rotate(surf, angle)
            rotated_rect = rotated.get_rect(center=rect.center)
            screen.blit(rotated, rotated_rect.topleft)

        remaining_time = max(0, level_time - (time.time() - level_start_time))
        minutes = int(remaining_time // 60)
        seconds = int(remaining_time % 60)

        time_text = time_font.render(f"{minutes:02d}:{seconds:02d}", True, (0, 0, 0))
        # Move time text to the left a little bit (offset by 10 pixels)
        time_text_rect = time_text.get_rect(center=(timeboard_rect.centerx - 10, timeboard_rect.centery))

        screen.blit(timeboard_img, timeboard_rect)
        screen.blit(time_text, time_text_rect)

        # Give a little space between timeboard and score board by moving score board down
        screen.blit(score_board_img,(10,70))
        score_label = font_score.render("Score: ", True, (0,0,0))
        score_number = font_score.render(str(score), True, (0,0,0))

        if score_bounce_timer > 0:
            scale = 1 + 0.2 * (score_bounce_timer / score_bounce_duration)
            score_number = font_score.render(str(score), True, (0,0,0))
            score_number = pygame.transform.scale(score_number,(int(score_number.get_width()*scale), int(score_number.get_height()*scale)))
            score_bounce_timer -= 1

        total_width = score_label.get_width() + score_number.get_width()
        start_x = 10 + (160-total_width)//2
        label_y = 70 + (50-score_label.get_height())//2
        number_y = 70 + (50-score_number.get_height())//2
        screen.blit(score_label,(start_x,label_y))
        screen.blit(score_number,(start_x+score_label.get_width(),number_y))

        # FLOATING TEXTS
        for fx in floating_texts[:]:
            text, (x, y), alpha = fx
            rendered = effect_font.render(text, True, (0, 0, 0))
            rendered.set_alpha(alpha)
            screen.blit(rendered, (x - rendered.get_width()//2, y))
            fx[1] = (x, y - 1)
            fx[2] -= 5
            if fx[2] <= 0:
                floating_texts.remove(fx)

        # GLOW EFFECT
        if glow_alpha > 0:
            glow_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            glow_surf.fill((*glow_color, min(glow_alpha, 120)))
            screen.blit(glow_surf, (0, 0))
            glow_alpha -= 8

        # BACK BUTTON (arrow) - Add hover effect
        mouse_pos = pygame.mouse.get_pos()
        back_hovered = back_button_rect.collidepoint(mouse_pos)
        if back_hovered:
            # Scale up for hover
            scaled_back = pygame.transform.scale(back_button_img, (int(back_button_rect.width * 1.1), int(back_button_rect.height * 1.1)))
            scaled_rect = scaled_back.get_rect(center=back_button_rect.center)
            screen.blit(scaled_back, scaled_rect.topleft)
        else:
            try:
                screen.blit(back_button_img, back_button_rect.topleft)
            except:
                pygame.draw.rect(screen,(0,0,0),back_button_rect)
                screen.blit(back_button_text,back_button_rect.topleft)

        # TIME UP SCREEN
        if time_up:
            overlay = pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
            time_up_alpha = min(time_up_alpha+5,255)
            overlay.fill((0,0,0,int(time_up_alpha*0.6)))

            for dx,dy in [(-2,-2), (-2,2), (2,-2), (2,2)]:
                outline = game_over_font.render("TIME UP",True,(0,0,0))
                overlay.blit(outline,outline.get_rect(center=(WIDTH//2+dx,HEIGHT//2+dy)))

            text = game_over_font.render("TIME UP",True,(0,255,0))
            overlay.blit(text,text.get_rect(center=(WIDTH//2,HEIGHT//2)))

            score_display = game_over_font.render(f"Score: {score}", True, (255, 255, 255))
            overlay.blit(score_display, score_display.get_rect(center=(WIDTH//2, HEIGHT//2 + 60)))

            screen.blit(overlay,(0,0))
            time_up_timer -=1

            if time_up_timer <= 0:
                # Update high score
                if score > high_score:
                    high_score = score
                    with open(high_score_file, "w") as f:
                        f.write(str(high_score))

                # Show Try Again dialog
                showing_try_again = True
                while showing_try_again:
                    mouse_pos = pygame.mouse.get_pos()
                    yes_hovered = yes_rect.collidepoint(mouse_pos)
                    no_hovered = no_rect.collidepoint(mouse_pos)

                    for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                            pygame.quit()
                            sys.exit()
                        elif event.type == pygame.MOUSEBUTTONDOWN:
                            if yes_rect.collidepoint(event.pos):
                                try: back_button_sound.play()
                                except: pass
                                # Yes: Reset for new game
                                level_start_time = time.time()
                                time_up = False
                                score = 0
                                falling_objects = []
                                floating_texts = []
                                glow_alpha = 0
                                spawn_timer = 0
                                score_bounce_timer = 0
                                time_up_alpha = 0
                                time_up_timer = 0
                                showing_try_again = False
                            elif no_rect.collidepoint(event.pos):
                                try: back_button_sound.play()
                                except: pass
                                # No: Return to game_mode
                                try:
                                    pygame.mixer.music.stop()
                                    pygame.mixer.music.load(resource_path("sound/bgmusic.wav"))
                                    pygame.mixer.music.play(-1)
                                except:
                                    pass
                                return "game_mode"

                    # Draw the dialog
                    screen.blit(background, (0,0))
                    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                    overlay.fill((0,0,0,200))
                    screen.blit(overlay, (0,0))

                    screen.blit(try_again_text, try_again_rect)

                    # Draw Yes button with hover effect
                    if yes_hovered:
                        yes_render = yes_no_hover_font.render("Yes", True, (0, 255, 0))
                    else:
                        yes_render = yes_text
                    screen.blit(yes_render, yes_rect)

                    # Draw No button with hover effect
                    if no_hovered:
                        no_render = yes_no_hover_font.render("No", True, (255, 0, 0))
                    else:
                        no_render = no_text
                    screen.blit(no_render, no_rect)

                    pygame.display.update()
                    clock.tick(60)

        pygame.display.update()
        clock.tick(60)


# ------------------- HEALTHY_FOODS_INTERFACE -------------------
def healthy_foods_interface():
    global selected_player_index
    import random, time

    # Load backgrounds
    level_backgrounds = [
        load_scaled_image(resource_path("images/main_background.png"), WIDTH, HEIGHT),
        load_scaled_image(resource_path("images/background2.png"), WIDTH, HEIGHT),
        load_scaled_image(resource_path("images/background3.png"), WIDTH, HEIGHT),
        load_scaled_image(resource_path("images/background4.png"), WIDTH, HEIGHT),
        load_scaled_image(resource_path("images/background5.png"), WIDTH, HEIGHT)
    ]

    current_level = 0
    level_time = 30
    level_start_time = time.time()
    max_level = 4   # level 0–4 = 5 levels total

    # Falling speed per level (your exact request)
    falling_speed_levels = [7, 9, 11, 13, 16]

    # Player images
    profile_images = [
        load_scaled_image(resource_path("images/MommyOni.png"), 100, 120),
        load_scaled_image(resource_path("images/SarahDu30.png"), 100, 120),
        load_scaled_image(resource_path("images/Sierra.png"), 100, 120),
        load_scaled_image(resource_path("images/Loffy.png"), 100, 120),
        load_scaled_image(resource_path("images/Chappy.png"), 100, 120),
        load_scaled_image(resource_path("images/Rob.png"), 100, 120),
        load_scaled_image(resource_path("images/BotangIna.png"), 100, 120),
    ]
    player_img = profile_images[selected_player_index]
    player_rect = player_img.get_rect(midbottom=(WIDTH//2, HEIGHT - 50))
    player_speed = 7

    # Food & bomb
    food_images = [
        load_scaled_image(resource_path("images/corn.png"), 60, 60),
        load_scaled_image(resource_path("images/grapes.png"), 60, 60),
        load_scaled_image(resource_path("images/apple.png"), 60, 60),
        load_scaled_image(resource_path("images/carrot.png"), 60, 60),
        load_scaled_image(resource_path("images/mango.png"), 60, 60),
        load_scaled_image(resource_path("images/eggplant.png"), 60, 60),
        load_scaled_image(resource_path("images/broccoli.png"), 60, 60)
    ]
    bomb_img = load_scaled_image(resource_path("images/bomb.png"), 60, 60)

    # Hearts (moved to same level as menu button)
    heart_img = load_scaled_image(resource_path("images/heart.png"), 40, 40)
    max_lives = 5
    lives = max_lives
    heart_bounce_timer = 0
    heart_bounce_duration = 15
    heart_bounce_index = -1

    # Scoreboard (moved lower)
    score_board_img = load_scaled_image(resource_path("images/score_board.png"), 160, 50)
    score = 0
    score_bounce_timer = 0
    score_bounce_duration = 15

    # Missed (global across the whole game, game over at 8 missed)
    missed = 0
    max_missed = 8  # Game over after 8 missed foods

    # Fonts
    game_over_font = pygame.font.SysFont("Comic Sans MS", 48, bold=True)
    font_score = pygame.font.SysFont("Comic Sans MS", 24, bold=True)
    back_button_font = pygame.font.SysFont("Comic Sans MS", 24, bold=True)
    best_score_font = pygame.font.SysFont("Comic Sans MS", 28, bold=True)
    try_again_font = pygame.font.SysFont("Comic Sans MS", 36, bold=True)
    yes_no_font = pygame.font.SysFont("Comic Sans MS", 28, bold=True)
    yes_no_hover_font = pygame.font.SysFont("Comic Sans MS", 32, bold=True)  # Larger font for hover
    missed_font = pygame.font.SysFont("Comic Sans MS", 24, bold=True)  # Changed font to Comic Sans MS

    # Sounds
    catch_sound = pygame.mixer.Sound(resource_path("sound/catch.wav"))
    bomb_sound = pygame.mixer.Sound(resource_path("sound/bomb.wav"))
    game_over_sound = pygame.mixer.Sound(resource_path("sound/gameover.wav"))
    levelup_sound = pygame.mixer.Sound(resource_path("sound/levelup.wav"))
    back_button_sound = pygame.mixer.Sound(resource_path("sound/select.wav"))

    # Set sound effect volumes based on global effects_volume (from sound menu)
    catch_sound.set_volume(effects_volume)
    bomb_sound.set_volume(effects_volume)
    game_over_sound.set_volume(effects_volume)
    levelup_sound.set_volume(effects_volume)
    back_button_sound.set_volume(effects_volume)

    # Background music
    pygame.mixer.music.load(resource_path("sound/game_mode.ogg"))
    pygame.mixer.music.set_volume(volume)  # Set music volume based on global volume (from sound menu)
    pygame.mixer.music.play(-1)

    # Falling objects
    falling_objects = []

    spawn_timer = 0
    spawn_delay = 40
    angular_speed_min, angular_speed_max = 3, 10
    bomb_h_speed = 3

    game_over = False
    game_over_alpha = 0
    game_over_fade_speed = 5
    game_over_timer = 120  # Timer for showing game over before try again

    level_transition = False
    level_text_timer = 0
    show_level_text = False

    game_completed = False
    game_completed_alpha = 0
    game_completed_timer = 0

    # Back button
    try:
        back_button_img = load_scaled_image(resource_path("images/menu_button.png"), 40, 35)
        back_button_rect = back_button_img.get_rect(topright=(WIDTH - 10, 20))
    except:
        back_button_text = back_button_font.render("Back", True, (255, 255, 255))
        back_button_rect = back_button_text.get_rect(topright=(WIDTH - 10, 10))
        back_button_img = None

    # High score (separate for healthy foods)
    high_score_file = resource_path("high_score_healthy.txt")
    try:
        with open(high_score_file, "r") as f:
            high_score = int(f.read().strip())
    except:
        high_score = 0

    # ------------------- MECHANICS SCREEN -------------------
    mechanics_img = load_scaled_image(resource_path("images/mechanics1.0.png"), 450, 150)
    mechanics_rect = mechanics_img.get_rect(center=(WIDTH//2, 200))

    play_button_img = load_scaled_image(resource_path("images/play_button.png"), 180, 60)
    play_button_rect = play_button_img.get_rect(center=(WIDTH//2, 500))

    best_score_text = f"Best Score: {high_score}"
    best_rect_center = (WIDTH//2, HEIGHT//2 + 50)

    # Fade-in variables
    fade_alpha = 0
    fade_duration = 120  # 2 seconds @ 60 FPS

    showing_mechanics = True
    while showing_mechanics:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if play_button_rect.collidepoint(event.pos):
                    try: back_button_sound.play()
                    except: pass
                    showing_mechanics = False

        mouse_pos = pygame.mouse.get_pos()
        button_img_to_draw = play_button_img
        if play_button_rect.collidepoint(mouse_pos):
            button_img_to_draw = load_scaled_image(resource_path("images/play_button.png"), 190, 65)
            hover_rect = button_img_to_draw.get_rect(center=play_button_rect.center)
        else:
            hover_rect = play_button_rect

        # Draw background
        screen.blit(background, (0, 0))

        # Semi-transparent white overlay behind mechanics
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 150))  # slightly more white
        screen.blit(overlay, (0,0))

        # Fade-in effect
        fade_alpha = min(fade_alpha + 255 / fade_duration, 255)

        # Mechanics image
        temp_mech_img = mechanics_img.copy()
        temp_mech_img.set_alpha(fade_alpha)
        screen.blit(temp_mech_img, mechanics_rect)

        best_surface = best_score_font.render(best_score_text, True, (0,0,0))
        best_surface.set_alpha(fade_alpha)
        screen.blit(best_surface, best_surface.get_rect(center=best_rect_center))

        # Play button
        temp_button = button_img_to_draw.copy()
        temp_button.set_alpha(fade_alpha)
        screen.blit(temp_button, hover_rect)

        pygame.display.update()
        clock.tick(60)

    # ------------------- PAUSE MENU SETUP -------------------
    # Load pause assets (sizes chosen to fit your layout)
    try:
        pause_bg = load_scaled_image(resource_path("images/game_pause.png"), 360, 360)
    except:
        pause_bg = pygame.Surface((360, 360), pygame.SRCALPHA)
        pause_bg.fill((240,240,240, 230))
    pause_rect = pause_bg.get_rect(center=(WIDTH//2, HEIGHT//2))

    try:
        resume_img = load_scaled_image(resource_path("images/game_resume.png"), 220, 75)  # Made larger
    except:
        resume_img = pygame.Surface((220,75), pygame.SRCALPHA)
        resume_img.fill((100,200,100))
    try:
        new_img = load_scaled_image(resource_path("images/game_new.png"), 220, 75)  # Made larger
    except:
        new_img = pygame.Surface((220,75), pygame.SRCALPHA)
        new_img.fill((100,100,200))
    try:
        quit_img = load_scaled_image(resource_path("images/game_quit.png"), 220, 75)  # Made larger
    except:
        quit_img = pygame.Surface((220,75), pygame.SRCALPHA)
        quit_img.fill((200,100,100))

    # Position buttons inside pause bg (stacked: Resume, New Game, Quit) with added spacing
    resume_rect = resume_img.get_rect(center=(pause_rect.centerx, pause_rect.top + 110))
    new_rect = new_img.get_rect(center=(pause_rect.centerx, pause_rect.top + 200))  # Increased spacing
    quit_rect = quit_img.get_rect(center=(pause_rect.centerx, pause_rect.top + 290))  # Increased spacing

    # Helper to draw a hover-scaled button and return its rect for click checks
    def draw_button_with_hover(img, base_rect, hover_scale=1.1):
        mx, my = pygame.mouse.get_pos()
        hovered = base_rect.collidepoint((mx, my))
        if hovered:
            # scale up by hover_scale (keeping center)
            new_w = int(base_rect.width * hover_scale)
            new_h = int(base_rect.height * hover_scale)
            scaled = pygame.transform.smoothscale(img, (new_w, new_h))
            scaled_rect = scaled.get_rect(center=base_rect.center)
            screen.blit(scaled, scaled_rect.topleft)
            return hovered, scaled_rect
        else:
            screen.blit(img, base_rect.topleft)
            return hovered, base_rect

    # ------------------- TRY AGAIN DIALOG SETUP -------------------
    try_again_text = try_again_font.render("Try again?", True, (255, 255, 255))
    try_again_rect = try_again_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 100))

    yes_text = yes_no_font.render("Yes", True, (0, 255, 0))
    yes_rect = yes_text.get_rect(center=(WIDTH//2 - 50, HEIGHT//2 + 150))

    no_text = yes_no_font.render("No", True, (255, 0, 0))
    no_rect = no_text.get_rect(center=(WIDTH//2 + 50, HEIGHT//2 + 150))

    # ---------------- MAIN LOOP ----------------
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if back_button_rect.collidepoint(event.pos):
                    # Instead of directly going to game_mode, open the pause menu
                    try: back_button_sound.play()
                    except: pass

                    # ---- Pause menu loop ----
                    paused = True
                    while paused:
                        for pe in pygame.event.get():
                            if pe.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()
                            elif pe.type == pygame.MOUSEBUTTONDOWN:
                                if resume_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    paused = False
                                    break
                                elif new_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    # Reset game state for new game
                                    current_level = 0
                                    level_start_time = time.time()
                                    falling_objects.clear()
                                    lives = max_lives
                                    score = 0
                                    missed = 0
                                    player_rect.midbottom = (WIDTH//2, HEIGHT-50)
                                    game_over = False
                                    game_over_alpha = 0
                                    game_over_timer = 120
                                    level_transition = False
                                    show_level_text = False
                                    game_completed = False
                                    game_completed_alpha = 0
                                    game_completed_timer = 0
                                    paused = False
                                    break
                                elif quit_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    # stop music, play bgmusic, return to game_mode
                                    try:
                                        pygame.mixer.music.stop()
                                        pygame.mixer.music.load(resource_path("sound/bgmusic.wav"))
                                        pygame.mixer.music.play(-1)
                                    except:
                                        pass
                                    return "game_mode"

                        # draw pause menu frame
                        screen.blit(level_backgrounds[current_level], (0,0))

                        # dark overlay
                        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                        overlay.fill((0,0,0,150))
                        screen.blit(overlay, (0,0))

                        # pause window
                        screen.blit(pause_bg, pause_rect.topleft)

                        # draw buttons with hover; NO hover sound for these buttons
                        hovered_resume, resume_draw_rect = draw_button_with_hover(resume_img, resume_rect)
                        # Removed hover sound play

                        hovered_new, new_draw_rect = draw_button_with_hover(new_img, new_rect)
                        # Removed hover sound play

                        hovered_quit, quit_draw_rect = draw_button_with_hover(quit_img, quit_rect)
                        # Removed hover sound play

                        pygame.display.update()
                        clock.tick(60)
                    # ---- end pause menu loop ----

            # Allow keyboard to pause with BACKSPACE as before, but now it opens pause menu instead of immediate return
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    try: back_button_sound.play()
                    except: pass
                    # Open same pause menu as above
                    paused = True
                    while paused:
                        for pe in pygame.event.get():
                            if pe.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()
                            elif pe.type == pygame.MOUSEBUTTONDOWN:
                                if resume_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    paused = False
                                    break
                                elif new_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    # Reset game state for new game
                                    current_level = 0
                                    level_start_time = time.time()
                                    falling_objects.clear()
                                    lives = max_lives
                                    score = 0
                                    missed = 0
                                    player_rect.midbottom = (WIDTH//2, HEIGHT-50)
                                    game_over = False
                                    game_over_alpha = 0
                                    game_over_timer = 120
                                    level_transition = False
                                    show_level_text = False
                                    game_completed = False
                                    game_completed_alpha = 0
                                    game_completed_timer = 0
                                    paused = False
                                    break
                                elif quit_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    try:
                                        pygame.mixer.music.stop()
                                        pygame.mixer.music.load(resource_path("sound/bgmusic.wav"))
                                        pygame.mixer.music.play(-1)
                                    except:
                                        pass
                                    return "game_mode"

                        # draw pause menu frame (same as above)
                        screen.blit(level_backgrounds[current_level], (0,0))
                        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                        overlay.fill((0,0,0,150))
                        screen.blit(overlay, (0,0))
                        screen.blit(pause_bg, pause_rect.topleft)

                        hovered_resume, resume_draw_rect = draw_button_with_hover(resume_img, resume_rect)
                        # Removed hover sound play

                        hovered_new, new_draw_rect = draw_button_with_hover(new_img, new_rect)
                        # Removed hover sound play

                        hovered_quit, quit_draw_rect = draw_button_with_hover(quit_img, quit_rect)
                        # Removed hover sound play

                        pygame.display.update()
                        clock.tick(60)

        # Player movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: player_rect.x -= player_speed
        if keys[pygame.K_RIGHT]: player_rect.x += player_speed

        player_rect.x = max(0, min(WIDTH - player_rect.width, player_rect.x))

        # GAMEPLAY LOGIC
        if not game_over and not level_transition and not game_completed:

            elapsed_time = time.time() - level_start_time

            # LEVEL COMPLETE TIMING
            if elapsed_time >= level_time:
                if current_level < max_level:
                    level_transition = True
                    show_level_text = True
                    level_text_timer = 60
                    try: levelup_sound.play()
                    except: pass
                else:
                    game_completed = True
                    game_completed_alpha = 0
                    game_completed_timer = 120
                    try: levelup_sound.play()
                    except: pass

            # ✔ Falling speed based on your custom table
            falling_speed = falling_speed_levels[current_level]

            # SPAWN OBJECTS
            spawn_timer += 1
            if spawn_timer >= spawn_delay:
                spawn_timer = 0
                is_bomb = random.randint(1, 8) == 1
                if is_bomb:
                    surf = bomb_img.copy()
                    obj_type = "bomb"
                    h_speed = 0 if current_level < 2 else random.choice([-1,1])*bomb_h_speed
                else:
                    surf = random.choice(food_images).copy()
                    obj_type = "food"
                    h_speed = 0

                x_pos = random.randint(20, WIDTH-20)
                rect = surf.get_rect(midtop=(x_pos, -50))                
                angle = random.uniform(0, 360)
                ang_speed = random.choice([-1,1])*random.randint(angular_speed_min, angular_speed_max)
                obj_id = id(rect)^random.getrandbits(16)
                falling_objects.append([surf, rect, obj_type, angle, ang_speed, obj_id, h_speed])

            # UPDATE OBJECTS
            for obj in falling_objects[:]:
                surf, rect, obj_type, angle, ang_speed, obj_id, h_speed = obj
                rect.y += falling_speed
                rect.x += h_speed

                # bounce bombs on walls (level 3+)
                if h_speed != 0 and current_level >= 2:
                    if rect.left <= 0 or rect.right >= WIDTH:
                        h_speed = -h_speed
                        obj[6] = h_speed

                angle = (angle + ang_speed) % 360
                obj[3] = angle
                rotated = pygame.transform.rotate(surf, angle)
                rotated_rect = rotated.get_rect(center=rect.center)

                # COLLISION
                if rotated_rect.colliderect(player_rect):

                    if obj_type == "bomb":
                        try: bomb_sound.play()
                        except: pass

                        lives -= 1
                        heart_bounce_timer = heart_bounce_duration
                        heart_bounce_index = max(0, lives)

                        if lives <= 0:
                            game_over = True
                            try: game_over_sound.play()
                            except: pass

                        falling_objects.remove(obj)
                        continue

                    else:
                        try: catch_sound.play()
                        except: pass
                        falling_objects.remove(obj)
                        score += 1
                        score_bounce_timer = score_bounce_duration
                        continue

                # MISSED FOOD - Increases missed counter, game over after 8 misses
                if rect.top > HEIGHT:
                    if obj_type == "food":
                        missed += 1
                        if missed >= max_missed:
                            game_over = True
                            try: game_over_sound.play()
                            except: pass
                    falling_objects.remove(obj)

        # LEVEL TRANSITION HANDLING
        if level_transition:
            if show_level_text:
                level_text_timer -= 1
                if level_text_timer <= 0:
                    show_level_text = False
                    level_transition = False
                    current_level += 1
                    player_rect.midbottom = (WIDTH//2, HEIGHT-50)
                    falling_objects.clear()
                    level_start_time = time.time()

        # DRAWING
        screen.blit(level_backgrounds[current_level], (0,0))
        screen.blit(player_img, player_rect)

        for surf, rect, obj_type, angle, ang_speed, _, _ in falling_objects:
            rotated = pygame.transform.rotate(surf, angle)
            rotated_rect = rotated.get_rect(center=rect.center)
            screen.blit(rotated, rotated_rect.topleft)

        # HEARTS (at y=20)
        for i in range(max_lives):
            x, y = 10 + i*45, 20
            img = heart_img
            if heart_bounce_timer>0 and i==heart_bounce_index:
                scale = 1+0.2*(heart_bounce_timer/heart_bounce_duration)
                img = pygame.transform.scale(heart_img,(int(heart_img.get_width()*scale),int(heart_img.get_height()*scale)))
                rect_img = img.get_rect(center=(x+heart_img.get_width()//2,y+heart_img.get_height()//2))
                screen.blit(img,rect_img.topleft)
            else:
                if i<lives:
                    screen.blit(img,(x,y))
        if heart_bounce_timer>0: heart_bounce_timer -=1

        # SCORE (below hearts, at y=70)
        screen.blit(score_board_img,(10,70))
        score_label = font_score.render("Score: ", True, (0,0,0))
        score_number = font_score.render(str(score), True, (0,0,0))
        if score_bounce_timer>0:
            scale = 1+0.2*(score_bounce_timer/score_bounce_duration)
            score_number = pygame.transform.scale(score_number,(int(score_number.get_width()*scale),int(score_number.get_height()*scale)))
            score_bounce_timer -=1

        total_width = score_label.get_width()+score_number.get_width()
        start_x = 10+(160-total_width)//2
        label_y = 70+(50-score_label.get_height())//2
        number_y = 70+(50-score_number.get_height())//2
        screen.blit(score_label,(start_x,label_y))
        screen.blit(score_number,(start_x+score_label.get_width(),number_y))

        # MISSED (below score board, at y=130)
        missed_text = missed_font.render(f"Missed: {missed} / {max_missed}", True, (255, 255, 0))
        screen.blit(missed_text, (20, 130))

        # BACK BUTTON - Add hover effect
        mouse_pos = pygame.mouse.get_pos()
        back_hovered = back_button_rect.collidepoint(mouse_pos)
        if back_hovered:
            # Scale up for hover
            scaled_back = pygame.transform.scale(back_button_img, (int(back_button_rect.width * 1.1), int(back_button_rect.height * 1.1)))
            scaled_rect = scaled_back.get_rect(center=back_button_rect.center)
            screen.blit(scaled_back, scaled_rect.topleft)
        else:
            try:
                screen.blit(back_button_img, back_button_rect.topleft)
            except:
                pygame.draw.rect(screen,(0,0,0),back_button_rect)
                screen.blit(back_button_text,back_button_rect.topleft)

        # LEVEL OVERLAY
        if show_level_text:
            overlay = pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
            overlay.fill((0,0,0,128))
            text = game_over_font.render(f"Level {current_level+2}",True,(255,255,255))
            overlay.blit(text,text.get_rect(center=(WIDTH//2,HEIGHT//2)))
            screen.blit(overlay,(0,0))

        # GAME COMPLETED
        if game_completed:
            overlay = pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
            game_completed_alpha = min(game_completed_alpha+5,255)
            overlay.fill((0,0,0,int(game_completed_alpha*0.6)))

            for dx,dy in [(-2,-2),(-2,2),(2,-2),(2,2)]:
                outline = game_over_font.render("GAME COMPLETED",True,(0,0,0))
                overlay.blit(outline,outline.get_rect(center=(WIDTH//2+dx,HEIGHT//2+dy)))

            text = game_over_font.render("GAME COMPLETED",True,(0,255,0))
            overlay.blit(text,text.get_rect(center=(WIDTH//2,HEIGHT//2)))
            screen.blit(overlay,(0,0))

            game_completed_timer -=1
            if game_completed_timer <= 0:
                if score > high_score:
                    high_score = score
                    with open(high_score_file, "w") as f:
                        f.write(str(high_score))
                return "intro"

        # GAME OVER - Show overlay first, then try again
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            game_over_alpha = min(game_over_alpha+game_over_fade_speed,255)
            overlay.fill((0,0,0,int(game_over_alpha*0.6)))
            for dx,dy in [(-2,-2),(-2,2),(2,-2),(2,2)]:
                outline = game_over_font.render("GAME OVER",True,(0,0,0))
                overlay.blit(outline,outline.get_rect(center=(WIDTH//2+dx,HEIGHT//2+dy)))
            text = game_over_font.render("GAME OVER",True,(0,255,0))
            overlay.blit(text,text.get_rect(center=(WIDTH//2,HEIGHT//2)))

            score_display = game_over_font.render(f"Score: {score}", True, (255, 255, 255))
            overlay.blit(score_display, score_display.get_rect(center=(WIDTH//2, HEIGHT//2 + 60)))

            screen.blit(overlay,(0,0))

            if game_over_alpha >= 255:
                game_over_timer -= 1
                if game_over_timer <= 0:
                    # Update high score
                    if score > high_score:
                        high_score = score
                        with open(high_score_file, "w") as f:
                            f.write(str(high_score))

                    # Show Try Again dialog
                    showing_try_again = True
                    while showing_try_again:
                        mouse_pos = pygame.mouse.get_pos()
                        yes_hovered = yes_rect.collidepoint(mouse_pos)
                        no_hovered = no_rect.collidepoint(mouse_pos)

                        for event in pygame.event.get():
                            if event.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()
                            elif event.type == pygame.MOUSEBUTTONDOWN:
                                if yes_rect.collidepoint(event.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    # Yes: Reset for new game
                                    current_level = 0
                                    level_start_time = time.time()
                                    falling_objects.clear()
                                    lives = max_lives
                                    score = 0
                                    missed = 0
                                    player_rect.midbottom = (WIDTH//2, HEIGHT-50)
                                    game_over = False
                                    game_over_alpha = 0
                                    game_over_timer = 120
                                    level_transition = False
                                    show_level_text = False
                                    game_completed = False
                                    game_completed_alpha = 0
                                    game_completed_timer = 0
                                    showing_try_again = False
                                elif no_rect.collidepoint(event.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    # No: Return to game_mode
                                    try:
                                        pygame.mixer.music.stop()
                                        pygame.mixer.music.load(resource_path("sound/bgmusic.wav"))
                                        pygame.mixer.music.play(-1)
                                    except:
                                        pass
                                    return "game_mode"

                        # Draw the dialog
                        screen.blit(level_backgrounds[current_level], (0,0))
                        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                        overlay.fill((0,0,0,200))
                        screen.blit(overlay, (0,0))

                        screen.blit(try_again_text, try_again_rect)

                        # Draw Yes button with hover effect
                        if yes_hovered:
                            yes_render = yes_no_hover_font.render("Yes", True, (0, 255, 0))
                        else:
                            yes_render = yes_text
                        screen.blit(yes_render, yes_rect)

                        # Draw No button with hover effect
                        if no_hovered:
                            no_render = yes_no_hover_font.render("No", True, (255, 0, 0))
                        else:
                            no_render = no_text
                        screen.blit(no_render, no_rect)

                        pygame.display.update()
                        clock.tick(60)

        pygame.display.update()
        clock.tick(60)



# ------------------- ENEMY SELECTION MENU -------------------
def enemy_selection_menu():
    global selected_enemy_index

    # Enemy characters
    enemy_names = ["Santa", "Labuto", "LengLeng", "Finky", "BBM", "Ralph", "Witch"]
    enemy_images = [load_scaled_image(resource_path("images/{}.png".format(name)), 160, 120) for name in enemy_names]

    # Background and "choose" logo
    background_enemy = load_scaled_image(resource_path("images/background1.0.jpg"), WIDTH, HEIGHT)
    choose_logo = load_scaled_image(resource_path("images/choose.png"), 450, 50)

    # Arrows for selection
    arrow_left_img = load_scaled_image(resource_path("images/arrow_left.png"), 50, 50)
    arrow_right_img = load_scaled_image(resource_path("images/arrow_right.png"), 50, 50)

    # Back button (upper left)
    back_button_img = load_scaled_image(resource_path("images/arrow_left.png"), 50, 50)
    back_button_rect = back_button_img.get_rect(topleft=(20, 20))

    # Main border for enemy image
    border_img = load_scaled_image(resource_path("images/border.png"), 200, 160)

    # Name border
    border_name_img = load_scaled_image(resource_path("images/border2.0.png"), 200, 60)

    # Select/Selected button images
    select_img = load_scaled_image(resource_path("images/select.png"), 120, 40)
    selected_img = load_scaled_image(resource_path("images/selected.png"), 120, 40)

    # Positions
    border_rect = border_img.get_rect(center=(WIDTH//2, HEIGHT//2 - 40))
    arrow_left_rect = arrow_left_img.get_rect(center=(border_rect.left - 60, border_rect.centery))
    arrow_right_rect = arrow_right_img.get_rect(center=(border_rect.right + 60, border_rect.centery))
    choose_rect = choose_logo.get_rect(center=(WIDTH//2, border_rect.top - 60))
    name_rect = border_name_img.get_rect(center=(WIDTH//2, border_rect.bottom + 40))
    select_rect = select_img.get_rect(center=(WIDTH//2, name_rect.bottom + 30))

    # Initialize current index and selection
    if 'selected_enemy_index' not in globals():
        selected_enemy_index = 0
    current_index = selected_enemy_index
    player_selected = False

    font_name = pygame.font.SysFont("Comic Sans MS", 28, bold=True)
    clock = pygame.time.Clock()

    while True:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if arrow_left_rect.collidepoint(event.pos):
                    select_sound.play()
                    current_index = (current_index - 1) % len(enemy_images)
                elif arrow_right_rect.collidepoint(event.pos):
                    select_sound.play()
                    current_index = (current_index + 1) % len(enemy_images)
                elif select_rect.collidepoint(event.pos):
                    select_sound.play()
                    selected_enemy_index = current_index
                    player_selected = True
                    # Removed the return here—now it will fall through to drawing
                elif back_button_rect.collidepoint(event.pos):
                    select_sound.play()
                    return ("back", None)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    select_sound.play()
                    current_index = (current_index - 1) % len(enemy_images)
                elif event.key == pygame.K_RIGHT:
                    select_sound.play()
                    current_index = (current_index + 1) % len(enemy_images)
                elif event.key in [pygame.K_RETURN, pygame.K_KP_ENTER]:
                    select_sound.play()
                    selected_enemy_index = current_index
                    player_selected = True
                    # Removed the return here—now it will fall through to drawing
                elif event.key == pygame.K_ESCAPE:
                    select_sound.play()
                    return ("back", None)

        # DRAW
        screen.blit(background_enemy, (0, 0))
        screen.blit(choose_logo, choose_rect)

        screen.blit(border_img, border_rect)
        enemy_img = enemy_images[current_index]
        enemy_rect = enemy_img.get_rect(center=border_rect.center)
        screen.blit(enemy_img, enemy_rect)

        screen.blit(border_name_img, name_rect)
        name_text = enemy_names[current_index]
        text_surf = font_name.render(name_text, True, (154, 255, 50))
        outline_surf = font_name.render(name_text, True, (0, 0, 0))
        text_rect = text_surf.get_rect(center=name_rect.center)
        for dx, dy in [(-2,-2), (-2,2), (2,-2), (2,2)]:
            screen.blit(outline_surf, (text_rect.x + dx, text_rect.y + dy))
        screen.blit(text_surf, text_rect)

        button_image = selected_img if player_selected and current_index == selected_enemy_index else select_img
        zoom_factor = 1.2 if select_rect.collidepoint(mouse_pos) else 1
        button_scaled = pygame.transform.scale(button_image,
                                               (int(button_image.get_width() * zoom_factor),
                                                int(button_image.get_height() * zoom_factor)))
        button_rect = button_scaled.get_rect(center=select_rect.center)
        screen.blit(button_scaled, button_rect)

        # Draw arrows and back hover
        for arrow_img, arrow_rect in [(arrow_left_img, arrow_left_rect),
                                     (arrow_right_img, arrow_right_rect),
                                     (back_button_img, back_button_rect)]:
            if arrow_rect.collidepoint(mouse_pos):
                hover = pygame.transform.scale(arrow_img, (int(50*1.2), int(50*1.2)))
                if arrow_rect == back_button_rect:
                    hover_rect = hover.get_rect(topleft=(back_button_rect.x - 5, back_button_rect.y - 5))
                else:
                    hover_rect = hover.get_rect(center=arrow_rect.center)
                screen.blit(hover, hover_rect)
            else:
                screen.blit(arrow_img, arrow_rect)

        pygame.display.update()
        clock.tick(60)

        # Now check if we need to return after drawing
        if player_selected:
            return ("select", current_index)


# ------------------- CRAZY MODE INTERFACE -------------------
def crazy_mode_interface():
    global selected_player_index

    import random, time

    # ------------------- 1. ENEMY SELECTION SCREEN -------------------
    action, value = enemy_selection_menu()
    if action == "back":
        return "game_mode"
    elif action == "select":
        enemy_index = value

    # ------------------- 2. MECHANICS SCREEN -------------------
    background = load_scaled_image(resource_path("images/background1.0.jpg"), WIDTH, HEIGHT)
    mechanics_img = load_scaled_image(resource_path("images/mechanics2.0.png"), 450, 220)
    play_button_img = load_scaled_image(resource_path("images/play_button.png"), 180, 60)

    mechanics_rect = mechanics_img.get_rect(center=(WIDTH//2, 200))
    play_button_rect = play_button_img.get_rect(center=(WIDTH//2, 500))

    fade_alpha = 0
    fade_duration = 120
    showing_mechanics = True
    clock = pygame.time.Clock()

    # --- Mechanics Screen Loop ---
    while showing_mechanics:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if play_button_rect.collidepoint(event.pos):
                    showing_mechanics = False
                    try:
                        select_sound.play()
                    except:
                        pass

        mouse_pos = pygame.mouse.get_pos()

        # Hover enlarge effect
        if play_button_rect.collidepoint(mouse_pos):
            button_img_to_draw = load_scaled_image(resource_path("images/play_button.png"), 190, 65)
            hover_rect = button_img_to_draw.get_rect(center=play_button_rect.center)
        else:
            button_img_to_draw = play_button_img
            hover_rect = play_button_rect

        # Draw mechanics window
        screen.blit(background, (0, 0))

        # White transparent overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 150))
        screen.blit(overlay, (0, 0))

        # Fade-in effect
        fade_alpha = min(fade_alpha + 255 / fade_duration, 255)

        temp_mech = mechanics_img.copy()
        temp_mech.set_alpha(fade_alpha)
        screen.blit(temp_mech, mechanics_rect)

        temp_btn = button_img_to_draw.copy()
        temp_btn.set_alpha(fade_alpha)
        screen.blit(temp_btn, hover_rect)

        pygame.display.update()
        clock.tick(60)

    # ------------------- 3. GAME START AFTER MECHANICS -------------------

    # Load backgrounds
    level_backgrounds = [
        load_scaled_image(resource_path("images/background1.0.png"), WIDTH, HEIGHT),
        load_scaled_image(resource_path("images/background2.0.png"), WIDTH, HEIGHT),
        load_scaled_image(resource_path("images/background3.0.png"), WIDTH, HEIGHT)
    ]
    current_level = 0
    level_time = 30
    level_start_time = time.time()
    max_level = 2

    # Player images
    profile_images = [
        load_scaled_image(resource_path("images/MommyOni.png"), 100, 120),
        load_scaled_image(resource_path("images/SarahDu30.png"), 100, 120),
        load_scaled_image(resource_path("images/Sierra.png"), 100, 120),
        load_scaled_image(resource_path("images/Loffy.png"), 100, 120),
        load_scaled_image(resource_path("images/Chappy.png"), 100, 120),
        load_scaled_image(resource_path("images/Rob.png"), 100, 120),
        load_scaled_image(resource_path("images/BotangIna.png"), 100, 120),
    ]
    player_img = profile_images[selected_player_index]
    player_rect = player_img.get_rect(midbottom=(WIDTH//4, HEIGHT - 50))
    player_speed = 7

    # Enemy images
    enemy_images_list = [
        load_scaled_image(resource_path("images/Santa.png"), 100, 120),
        load_scaled_image(resource_path("images/Labuto.png"), 100, 120),
        load_scaled_image(resource_path("images/LengLeng.png"), 100, 120),
        load_scaled_image(resource_path("images/Finky.png"), 100, 120),
        load_scaled_image(resource_path("images/BBM.png"), 100, 120),
        load_scaled_image(resource_path("images/Ralph.png"), 100, 120),
        load_scaled_image(resource_path("images/Witch.png"), 100, 120),
    ]
    enemy_img = enemy_images_list[enemy_index]
    enemy_rect = enemy_img.get_rect(midbottom=(3*WIDTH//4, HEIGHT - 50))

    # Scoreboard pictures
    player1_img = load_scaled_image(resource_path("images/player1.png"), 179, 30)
    player2_img = load_scaled_image(resource_path("images/player2.png"), 179, 30)

    # Base movement speeds
    enemy_base_speed = 5
    enemy_smooth_speed = 3

    # Food & bomb
    food_images = [load_scaled_image(resource_path("images/{}.png".format(f)), 60, 60) for f in
                   ["pizza", "donut", "cupcake", "chocolate", "friedchicken", "sushi", "icecream"]]
    bomb_img = load_scaled_image(resource_path("images/bomb.png"), 45, 45)

    # Hearts
    heart_img = load_scaled_image(resource_path("images/heart.png"), 25, 25)
    max_lives = 5
    player_lives = max_lives
    enemy_lives = max_lives

    # Scores and Missed
    score_player = 0
    score_enemy = 0
    missed_player = 0
    missed_enemy = 0

    # Scoreboard background
    score_board_img = load_scaled_image(resource_path("images/score_board.png"), 170, 60)

    # Fonts
    game_over_font = pygame.font.SysFont("Comic Sans MS", 48, bold=True)
    font_score = pygame.font.SysFont("Comic Sans MS", 20, bold=True)
    font_level = pygame.font.SysFont("Comic Sans MS", 60, bold=True)
    try_again_font = pygame.font.SysFont("Comic Sans MS", 36, bold=True)
    yes_no_font = pygame.font.SysFont("Comic Sans MS", 28, bold=True)
    yes_no_hover_font = pygame.font.SysFont("Comic Sans MS", 32, bold=True)  # Larger font for hover

    # Sounds
    catch_sound = pygame.mixer.Sound(resource_path("sound/catch.wav"))
    bomb_sound = pygame.mixer.Sound(resource_path("sound/bomb.wav"))
    game_over_sound = pygame.mixer.Sound(resource_path("sound/gameover.wav"))
    levelup_sound = pygame.mixer.Sound(resource_path("sound/levelup.wav"))
    win_sound = pygame.mixer.Sound(resource_path("sound/win.wav"))
    lose_sound = pygame.mixer.Sound(resource_path("sound/lose.wav"))
    back_button_sound = pygame.mixer.Sound(resource_path("sound/select.wav"))  # For back button and pause menu

    # Set sound effect volumes based on effects_volume from sound menu
    catch_sound.set_volume(effects_volume)
    bomb_sound.set_volume(effects_volume)
    game_over_sound.set_volume(effects_volume)
    levelup_sound.set_volume(effects_volume)
    win_sound.set_volume(effects_volume)
    lose_sound.set_volume(effects_volume)
    back_button_sound.set_volume(effects_volume)

    # Background music
    pygame.mixer.music.load(resource_path("sound/game_mode.ogg"))
    pygame.mixer.music.set_volume(volume)  # Set to general volume
    pygame.mixer.music.play(-1)

    # Falling objects
    falling_objects = []
    spawn_timer = 0
    spawn_delay = 40
    base_falling_speed = 4

    # AI behavior (made smarter: higher accuracy, faster reaction, better targeting)
    ai_target = None
    ai_target_x = enemy_rect.centerx
    ai_decision_timer = 0
    ai_base_accuracy = 0.9  # Increased from 0.8
    ai_accuracy_variation = 0.2  # Decreased from 0.3 for more consistent accuracy
    ai_miss_offset_max = 50  # Decreased from 70 for less miss offset
    ai_reaction_delay = 4  # Decreased from 6 for faster reaction

    def ai_choose_target():
        nonlocal ai_target, ai_target_x, ai_decision_timer
        if not falling_objects:
            ai_target = None
            return
        candidates_food = [o for o in falling_objects if o[2] == "food"]
        if candidates_food:
            # Prioritize closest food, but also consider bombs if no food nearby
            closest_food = min(candidates_food, key=lambda f: abs(f[1].centerx - enemy_rect.centerx))
            ai_target = closest_food
        else:
            # If no food, target bombs to avoid them
            candidates_bomb = [o for o in falling_objects if o[2] == "bomb"]
            if candidates_bomb:
                ai_target = min(candidates_bomb, key=lambda b: abs(b[1].centerx - enemy_rect.centerx))
            else:
                ai_target = random.choice(falling_objects)

        accuracy = ai_base_accuracy + random.uniform(-ai_accuracy_variation, ai_accuracy_variation)
        accuracy = max(0.0, min(1.0, accuracy))

        if random.random() > accuracy:
            offset = random.randint(-ai_miss_offset_max, ai_miss_offset_max)
            ai_target_x = ai_target[1].centerx + offset
        else:
            ai_target_x = ai_target[1].centerx

        ai_decision_timer = ai_reaction_delay

    def show_level_text(level):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0,0,0,180))
        text = font_level.render(f"Level {level+1}", True, (255,255,255))
        overlay.blit(text, text.get_rect(center=(WIDTH//2, HEIGHT//2)))
        screen.blit(overlay, (0,0))
        pygame.display.update()
        pygame.time.delay(1000)

    # ------------------- TRY AGAIN DIALOG SETUP -------------------
    try_again_text = try_again_font.render("Try again?", True, (255, 255, 255))
    try_again_rect = try_again_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 100))

    yes_text = yes_no_font.render("Yes", True, (0, 255, 0))
    yes_rect = yes_text.get_rect(center=(WIDTH//2 - 50, HEIGHT//2 + 150))

    no_text = yes_no_font.render("No", True, (255, 0, 0))
    no_rect = no_text.get_rect(center=(WIDTH//2 + 50, HEIGHT//2 + 150))

    # ------------------- PAUSE MENU SETUP -------------------
    # Load pause assets (sizes chosen to fit your layout)
    try:
        pause_bg = load_scaled_image(resource_path("images/game_pause.png"), 360, 360)
    except:
        pause_bg = pygame.Surface((360, 360), pygame.SRCALPHA)
        pause_bg.fill((240,240,240, 230))
    pause_rect = pause_bg.get_rect(center=(WIDTH//2, HEIGHT//2))

    try:
        resume_img = load_scaled_image(resource_path("images/game_resume.png"), 220, 75)  # Made larger
    except:
        resume_img = pygame.Surface((220,75), pygame.SRCALPHA)
        resume_img.fill((100,200,100))
    try:
        new_img = load_scaled_image(resource_path("images/game_new.png"), 220, 75)  # Made larger
    except:
        new_img = pygame.Surface((220,75), pygame.SRCALPHA)
        new_img.fill((100,100,200))
    try:
        quit_img = load_scaled_image(resource_path("images/game_quit.png"), 220, 75)  # Made larger
    except:
        quit_img = pygame.Surface((220,75), pygame.SRCALPHA)
        quit_img.fill((200,100,100))

    # Position buttons inside pause bg (stacked: Resume, New Game, Quit) with added spacing
    resume_rect = resume_img.get_rect(center=(pause_rect.centerx, pause_rect.top + 110))
    new_rect = new_img.get_rect(center=(pause_rect.centerx, pause_rect.top + 200))  # Increased spacing
    quit_rect = quit_img.get_rect(center=(pause_rect.centerx, pause_rect.top + 290))  # Increased spacing

    # Helper to draw a hover-scaled button and return its rect for click checks
    def draw_button_with_hover(img, base_rect, hover_scale=1.1):
        mx, my = pygame.mouse.get_pos()
        hovered = base_rect.collidepoint((mx, my))
        if hovered:
            # scale up by hover_scale (keeping center)
            new_w = int(base_rect.width * hover_scale)
            new_h = int(base_rect.height * hover_scale)
            scaled = pygame.transform.smoothscale(img, (new_w, new_h))
            scaled_rect = scaled.get_rect(center=base_rect.center)
            screen.blit(scaled, scaled_rect.topleft)
            return hovered, scaled_rect
        else:
            screen.blit(img, base_rect.topleft)
            return hovered, base_rect

    # Back (arrow) button
    try:
        back_button_img = load_scaled_image(resource_path("images/menu_button.png"), 40, 35)
        back_button_rect = back_button_img.get_rect(topright=(WIDTH - 230, 90))
    except:
        back_button_font = pygame.font.SysFont("Comic Sans MS", 24, bold=True)
        back_button_text = back_button_font.render("Back", True, (255, 255, 255))
        back_button_rect = back_button_text.get_rect(topright=(WIDTH - 10, 10))
        back_button_img = None

    # ---------------- MAIN GAME LOOP ----------------
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if back_button_rect.collidepoint(event.pos):
                    # Instead of directly going to game_mode, open the pause menu
                    try: back_button_sound.play()
                    except: pass

                    # ---- Pause menu loop ----
                    paused = True
                    while paused:
                        for pe in pygame.event.get():
                            if pe.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()
                            elif pe.type == pygame.MOUSEBUTTONDOWN:
                                if resume_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    paused = False
                                    break
                                elif new_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    # Reset game state for new game
                                    current_level = 0
                                    level_start_time = time.time()
                                    player_lives = max_lives
                                    enemy_lives = max_lives
                                    score_player = 0
                                    score_enemy = 0
                                    missed_player = 0
                                    missed_enemy = 0
                                    falling_objects.clear()
                                    ai_target = None
                                    ai_target_x = enemy_rect.centerx
                                    ai_decision_timer = 0
                                    player_rect.x = WIDTH//4 - player_rect.width//2
                                    enemy_rect.x = 3*WIDTH//4 - enemy_rect.width//2
                                    paused = False
                                    break
                                elif quit_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    # stop music, play bgmusic, return to game_mode
                                    try:
                                        pygame.mixer.music.stop()
                                        pygame.mixer.music.load(resource_path("sound/bgmusic.wav"))
                                        pygame.mixer.music.set_volume(volume)
                                        pygame.mixer.music.play(-1)
                                    except:
                                        pass
                                    return "game_mode"

                        # draw pause menu frame
                        screen.blit(level_backgrounds[current_level], (0,0))

                        # dark overlay
                        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                        overlay.fill((0,0,0,150))
                        screen.blit(overlay, (0,0))

                        # pause window
                        screen.blit(pause_bg, pause_rect.topleft)

                        # draw buttons with hover; NO hover sound for these buttons
                        hovered_resume, resume_draw_rect = draw_button_with_hover(resume_img, resume_rect)
                        # Removed hover sound play

                        hovered_new, new_draw_rect = draw_button_with_hover(new_img, new_rect)
                        # Removed hover sound play

                        hovered_quit, quit_draw_rect = draw_button_with_hover(quit_img, quit_rect)
                        # Removed hover sound play

                        pygame.display.update()
                        clock.tick(60)
                    # ---- end pause menu loop ----

            # Allow keyboard to pause with BACKSPACE as before, but now it opens pause menu instead of immediate return
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    try: back_button_sound.play()
                    except: pass
                    # Open same pause menu as above
                    paused = True
                    while paused:
                        for pe in pygame.event.get():
                            if pe.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()
                            elif pe.type == pygame.MOUSEBUTTONDOWN:
                                if resume_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    paused = False
                                    break
                                elif new_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    # Reset game state for new game
                                    current_level = 0
                                    level_start_time = time.time()
                                    player_lives = max_lives
                                    enemy_lives = max_lives
                                    score_player = 0
                                    score_enemy = 0
                                    missed_player = 0
                                    missed_enemy = 0
                                    falling_objects.clear()
                                    ai_target = None
                                    ai_target_x = enemy_rect.centerx
                                    ai_decision_timer = 0
                                    player_rect.x = WIDTH//4 - player_rect.width//2
                                    enemy_rect.x = 3*WIDTH//4 - enemy_rect.width//2
                                    paused = False
                                    break
                                elif quit_rect.collidepoint(pe.pos):
                                    try: back_button_sound.play()
                                    except: pass
                                    try:
                                        pygame.mixer.music.stop()
                                        pygame.mixer.music.load(resource_path("sound/bgmusic.wav"))
                                        pygame.mixer.music.set_volume(volume)
                                        pygame.mixer.music.play(-1)
                                    except:
                                        pass
                                    return "game_mode"

                        # draw pause menu frame (same as above)
                        screen.blit(level_backgrounds[current_level], (0,0))
                        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                        overlay.fill((0,0,0,150))
                        screen.blit(overlay, (0,0))

                        hovered_resume, resume_draw_rect = draw_button_with_hover(resume_img, resume_rect)
                        # Removed hover sound play

                        hovered_new, new_draw_rect = draw_button_with_hover(new_img, new_rect)
                        # Removed hover sound play

                        hovered_quit, quit_draw_rect = draw_button_with_hover(quit_img, quit_rect)
                        # Removed hover sound play

                        pygame.display.update()
                        clock.tick(60)

        # Player movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:  player_rect.x -= player_speed
        if keys[pygame.K_RIGHT]: player_rect.x += player_speed

        player_rect.x = max(0, min(WIDTH//2 - player_rect.width, player_rect.x))

        # Level progression
        elapsed_time = time.time() - level_start_time
        if elapsed_time >= level_time:
            if current_level < max_level:
                current_level += 1
                falling_objects.clear()
                level_start_time = time.time()
                try: levelup_sound.play()
                except: pass
                show_level_text(current_level)
            else:
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((0,0,0,180))
                text = game_over_font.render("GAME COMPLETED", True, (0,255,0))
                overlay.blit(text, text.get_rect(center=(WIDTH//2, HEIGHT//2)))
                screen.blit(overlay, (0,0))
                pygame.display.update()
                pygame.time.delay(1500)

                pygame.mixer.music.stop()
                pygame.mixer.music.load(resource_path("sound/bgmusic.wav"))
                pygame.mixer.music.set_volume(volume)  # Ensure volume is set when switching back
                pygame.mixer.music.play(-1)
                return "game_mode"

        # Falling speed increases per level
        falling_speed = base_falling_speed + current_level * 2

        # Spawn falling objects
        spawn_timer += 1
        if spawn_timer >= spawn_delay:
            spawn_timer = 0
            is_bomb = random.randint(1, 8) == 1
            surf = bomb_img.copy() if is_bomb else random.choice(food_images).copy()
            obj_type = "bomb" if is_bomb else "food"
            rect = surf.get_rect(midtop=(random.randint(20, WIDTH-20), -50))
            angle = random.uniform(0, 360)
            ang_speed = random.choice([-1,1]) * random.randint(3, 10)
            h_speed = 0
            obj_id = id(rect) ^ random.getrandbits(16)
            falling_objects.append([surf, rect, obj_type, angle, ang_speed, obj_id, h_speed])

        # AI decision making
        ai_decision_timer -= 1
        if ai_decision_timer <= 0 or ai_target not in falling_objects:
            ai_choose_target()

        # Update objects
        for obj in falling_objects[:]:
            surf, rect, obj_type, angle, ang_speed, _, h_speed = obj
            rect.y += falling_speed
            rect.x += h_speed
            angle = (angle + ang_speed) % 360
            obj[3] = angle
            rotated = pygame.transform.rotate(surf, angle)
            rotated_rect = rotated.get_rect(center=rect.center)

            # Player collision
            if rotated_rect.colliderect(player_rect):
                if obj_type == "bomb":
                    player_lives -= 1
                    try: bomb_sound.play()
                    except: pass
                else:
                    score_player += 1
                    try: catch_sound.play()
                    except: pass
                if obj in falling_objects: falling_objects.remove(obj)

            # Enemy collision
            if rotated_rect.colliderect(enemy_rect):
                if obj_type == "bomb":
                    enemy_lives -= 1
                    try: bomb_sound.play()
                    except: pass
                else:
                    score_enemy += 1
                    try: catch_sound.play()
                    except: pass
                if obj in falling_objects: falling_objects.remove(obj)

            # Missed food does not decrease lives anymore
            if rect.top > HEIGHT:
                if obj_type == "food":
                    # Remove lives decrement; only update missed counters
                    if rect.centerx < WIDTH//2:
                        missed_player += 1
                    else:
                        missed_enemy += 1
                if obj in falling_objects: falling_objects.remove(obj)

        # Game over
        if player_lives <= 0 or enemy_lives <= 0:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0,0,0,180))

            if enemy_lives <= 0:
                msg = "You Win!"
                try: win_sound.play()
                except: pass
            else:
                msg = "Enemy Win!"
                try: lose_sound.play()
                except: pass

            text_green = game_over_font.render(msg, True, (0,255,0))
            text_black = game_over_font.render(msg, True, (0,0,0))
            center = (WIDTH//2, HEIGHT//2)

            for dx, dy in [(-2,-2), (-2,2), (2,-2), (2,2), (0,-2), (0,2), (-2,0), (2,0)]:
                overlay.blit(text_black, text_black.get_rect(center=(center[0]+dx, center[1]+dy)))

            overlay.blit(text_green, text_green.get_rect(center=center))
            screen.blit(overlay, (0,0))
            pygame.display.update()
            pygame.time.delay(1500)  # Show the win/lose message briefly

            # Show Try Again dialog
            showing_try_again = True
            while showing_try_again:
                mouse_pos = pygame.mouse.get_pos()
                yes_hovered = yes_rect.collidepoint(mouse_pos)
                no_hovered = no_rect.collidepoint(mouse_pos)

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        if yes_rect.collidepoint(event.pos):
                            try: back_button_sound.play()
                            except: pass
                            # Yes: Reset for new game
                            current_level = 0
                            level_start_time = time.time()
                            player_lives = max_lives
                            enemy_lives = max_lives
                            score_player = 0
                            score_enemy = 0
                            missed_player = 0
                            missed_enemy = 0
                            falling_objects.clear()
                            ai_target = None
                            ai_target_x = enemy_rect.centerx
                            ai_decision_timer = 0
                            player_rect.x = WIDTH//4 - player_rect.width//2
                            enemy_rect.x = 3*WIDTH//4 - enemy_rect.width//2
                            showing_try_again = False
                        elif no_rect.collidepoint(event.pos):
                            try: back_button_sound.play()
                            except: pass
                            # No: Return to game_mode
                            pygame.mixer.music.stop()
                            pygame.mixer.music.load(resource_path("sound/bgmusic.wav"))
                            pygame.mixer.music.set_volume(volume)
                            pygame.mixer.music.play(-1)
                            return "game_mode"

                # Draw the dialog
                screen.blit(level_backgrounds[current_level], (0,0))
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((0,0,0,200))
                screen.blit(overlay, (0,0))

                screen.blit(try_again_text, try_again_rect)

                # Draw Yes button with hover effect
                if yes_hovered:
                    yes_render = yes_no_hover_font.render("Yes", True, (0, 255, 0))
                else:
                    yes_render = yes_text
                screen.blit(yes_render, yes_rect)

                # Draw No button with hover effect
                if no_hovered:
                    no_render = yes_no_hover_font.render("No", True, (255, 0, 0))
                else:
                    no_render = no_text
                screen.blit(no_render, no_rect)

                pygame.display.update()
                clock.tick(60)

        # AI movement
        if ai_target is None:
            desired_x = 3*WIDTH//4
        else:
            try:
                desired_x = ai_target[1].centerx
            except:
                desired_x = ai_target_x

        dx = desired_x - enemy_rect.centerx
        step = max(-enemy_base_speed, min(enemy_base_speed, dx))
        enemy_rect.x += int(step * (enemy_smooth_speed / enemy_base_speed))
        enemy_rect.x = max(WIDTH//2, min(WIDTH - enemy_rect.width, enemy_rect.x))

        # ---------------- DRAW EVERYTHING ----------------
        screen.blit(level_backgrounds[current_level], (0,0))

        # Players
        screen.blit(player_img, player_rect)
        screen.blit(enemy_img, enemy_rect)

        # Falling objects
        for surf, rect, obj_type, angle, ang_speed, _, _ in falling_objects:
            rotated = pygame.transform.rotate(surf, angle)
            screen.blit(rotated, rotated.get_rect(center=rect.center).topleft)

        # Hearts (Left = player, Right = enemy)
        for i in range(max_lives):
            if i < player_lives:
                screen.blit(heart_img, (10 + i*30, 10))
            if i < enemy_lives:
                screen.blit(heart_img, (WIDTH - (i+1)*30 - 10, 10))

        # --- Scoreboards ---

        # Player scoreboard
        screen.blit(score_board_img, (10, 40))
        small_player_img = pygame.transform.scale(player_img, (40, 48))
        screen.blit(small_player_img, (15, 41))
        score_text = font_score.render(f"Score: {score_player}", True, (0,0,0))
        screen.blit(score_text, (60, 55))

        # Missed board for player
        screen.blit(score_board_img, (10, 110))
        missed_text_player = font_score.render(f"Missed: {missed_player}", True, (0,0,0))
        screen.blit(missed_text_player, ( 28, 125))

        player1_rect = player1_img.get_rect()
        player1_rect.midtop = (10 + 170//2, 175)
        screen.blit(player1_img, player1_rect)

        # Enemy scoreboard
        screen.blit(score_board_img, (WIDTH - 180, 40))
        small_enemy_img = pygame.transform.scale(enemy_img, (40, 48))
        screen.blit(small_enemy_img, (WIDTH - 55, 41))
        score_text_enemy = font_score.render(f"Score: {score_enemy}", True, (0,0,0))
        screen.blit(score_text_enemy, (WIDTH - 155, 55))

        # Missed board for enemy
        screen.blit(score_board_img, (WIDTH - 180, 110))
        missed_text_enemy = font_score.render(f"Missed: {missed_enemy}", True, (0,0,0))
        screen.blit(missed_text_enemy, (WIDTH - 155, 125))

        player2_rect = player2_img.get_rect()
        player2_rect.midtop = (WIDTH - 180 + 170//2, 175)
        screen.blit(player2_img, player2_rect)

        # BACK BUTTON (arrow) with hover effect
        mouse_pos = pygame.mouse.get_pos()
        back_hovered = back_button_rect.collidepoint(mouse_pos)
        if back_hovered:
            # Scale up for hover
            hover_scale = 1.1
            if back_button_img:
                scaled_back = pygame.transform.smoothscale(back_button_img, (int(back_button_img.get_width() * hover_scale), int(back_button_img.get_height() * hover_scale)))
                scaled_rect = scaled_back.get_rect(center=back_button_rect.center)
                screen.blit(scaled_back, scaled_rect.topleft)
            else:
                # For text fallback, make it larger
                hover_font = pygame.font.SysFont("Comic Sans MS", 28, bold=True)
                hover_text = hover_font.render("Back", True, (255, 255, 255))
                hover_rect = hover_text.get_rect(center=back_button_rect.center)
                screen.blit(hover_text, hover_rect.topleft)
        else:
            try:
                screen.blit(back_button_img, back_button_rect.topleft)
            except:
                pygame.draw.rect(screen,(0,0,0),back_button_rect)
                screen.blit(back_button_text,back_button_rect.topleft)

        pygame.display.update()
        clock.tick(60)

# ------------------- SOUND MENU -------------------
def sound_menu():
    global volume, effects_volume, dragging, handle_x, dragging_effects, handle_x_effects
    background_settings = load_scaled_image(resource_path("images/background1.0.jpg"), WIDTH, HEIGHT)

    SLIDER_WIDTH, SLIDER_HEIGHT, slider_handle_radius = 300, 10, 12
    slider_x = WIDTH//2

    # Sliders positions
    general_slider_y = HEIGHT//2 - 50
    slider_rect_general = pygame.Rect(slider_x - SLIDER_WIDTH//2, general_slider_y, SLIDER_WIDTH, SLIDER_HEIGHT)
    handle_x = slider_rect_general.left + int(volume*SLIDER_WIDTH)
    dragging = False

    effects_slider_y = HEIGHT//2 + 80
    slider_rect_effects = pygame.Rect(slider_x - SLIDER_WIDTH//2, effects_slider_y, SLIDER_WIDTH, SLIDER_HEIGHT)
    handle_x_effects = slider_rect_effects.left + int(effects_volume*SLIDER_WIDTH)
    dragging_effects = False

    slider_font = pygame.font.SysFont("Arial", 20)
    popup_font = pygame.font.SysFont("Comic Sans MS", 22, bold=True)
    save_message_timer = 0

    # Buttons
    profile_btn_local = Button(WIDTH//4, HEIGHT//2 - 200, pygame.transform.scale(btn_profile, (120,50)))
    sounds_btn_local = Button(3*WIDTH//4, HEIGHT//2 - 200, pygame.transform.scale(btn_sounds, (120,50)))
    general_btn_local = Button(WIDTH//2, HEIGHT//2 - 90, pygame.transform.scale(load_scaled_image(resource_path("images/general.png"), 170,70), (170,70)))
    effects_btn_local = Button(WIDTH//2, HEIGHT//2 + 40, pygame.transform.scale(load_scaled_image(resource_path("images/effects.png"), 170,70), (170,70)))
    save_btn_local = Button(WIDTH//4, HEIGHT//2 + 190, btn_save)
    exit_btn_local = Button(3*WIDTH//4, HEIGHT//2 + 190, btn_exit)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit(); sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                # Dragging sliders
                if slider_rect_general.inflate(slider_handle_radius*2, slider_handle_radius*2).collidepoint(event.pos):
                    dragging = True
                if slider_rect_effects.inflate(slider_handle_radius*2, slider_handle_radius*2).collidepoint(event.pos):
                    dragging_effects = True

                # Buttons
                if profile_btn_local.is_clicked(event):
                    select_sound.play()
                    return "profile"

                if sounds_btn_local.is_clicked(event):
                    select_sound.play()

                if general_btn_local.is_clicked(event):
                    select_sound.play()

                if effects_btn_local.is_clicked(event):
                    select_sound.play()

                # SAVE SETTINGS
                if save_btn_local.is_clicked(event):
                    select_sound.play()
                    settings["music_volume"] = volume
                    settings["effects_volume"] = effects_volume
                    save_settings(settings)
                    save_message_timer = 120

                # EXIT → MAIN MENU
                if exit_btn_local.is_clicked(event):
                    select_sound.play()
                    return "intro"  

            if event.type == pygame.MOUSEBUTTONUP:
                dragging = dragging_effects = False

            if event.type == pygame.MOUSEMOTION:
                if dragging:
                    handle_x = max(slider_rect_general.left, min(event.pos[0], slider_rect_general.right))
                    volume = (handle_x - slider_rect_general.left) / SLIDER_WIDTH
                    pygame.mixer.music.set_volume(volume)

                if dragging_effects:
                    handle_x_effects = max(slider_rect_effects.left, min(event.pos[0], slider_rect_effects.right))
                    effects_volume = (handle_x_effects - slider_rect_effects.left) / SLIDER_WIDTH
                    select_sound.set_volume(effects_volume)

        # Draw background
        screen.blit(background_settings, (0,0))

        # Draw buttons
        for btn in [profile_btn_local, sounds_btn_local, general_btn_local, effects_btn_local, save_btn_local, exit_btn_local]:
            btn.draw(screen)

        # Draw sliders
        for rect, handle_x_pos in [(slider_rect_general, handle_x), (slider_rect_effects, handle_x_effects)]:
            pygame.draw.rect(screen, (200,200,200), rect, border_radius=5)
            pygame.draw.rect(screen, (150,200,50), (rect.left, rect.top, handle_x_pos-rect.left, SLIDER_HEIGHT), border_radius=5)
            pygame.draw.circle(screen, (255,255,255), (handle_x_pos, rect.centery), slider_handle_radius)
            pygame.draw.circle(screen, (0,0,0), (handle_x_pos, rect.centery), slider_handle_radius, 2)
            screen.blit(slider_font.render("Silent", True, (255,255,255)), (rect.left-20, rect.top-25))
            screen.blit(slider_font.render("Loud", True, (255,255,255)), (rect.right-40, rect.top-25))

        # Saved popup
        if save_message_timer > 0:
            feedback_surf = popup_font.render("Saved Successfully", True, (0, 0, 0))
            feedback_pos = (WIDTH // 2, HEIGHT // 2 + 250)
            screen.blit(feedback_surf, feedback_surf.get_rect(center=feedback_pos))
            save_message_timer -= 1

        pygame.display.update()
        clock.tick(60)

# ------------------- PROFILE MENU -------------------
def profile_menu():
    global selected_player_index

    background_profile = load_scaled_image(resource_path("images/background1.0.jpg"), WIDTH, HEIGHT)

    # Load images
    border_img = load_scaled_image(resource_path("images/border.png"), 200, 160)
    arrow_left_img = load_scaled_image(resource_path("images/arrow_left.png"), 50, 50)
    arrow_right_img = load_scaled_image(resource_path("images/arrow_right.png"), 50, 50)
    border2_img = load_scaled_image(resource_path("images/border2.0.png"), 200, 70)
    select_img = load_scaled_image(resource_path("images/select.png"), 100, 30)
    selected_img = load_scaled_image(resource_path("images/selected.png"), 100, 28)

    # Top buttons
    profile_button = Button(WIDTH//4, HEIGHT//2 - 200, pygame.transform.scale(btn_profile, (120,50)))
    sounds_button = Button(3*WIDTH//4, HEIGHT//2 - 200, pygame.transform.scale(btn_sounds, (120,50)))
    save_button = Button(WIDTH//4, HEIGHT//2 + 190, btn_save)
    exit_button = Button(3*WIDTH//4, HEIGHT//2 + 190, btn_exit)
    profile_buttons = [profile_button, sounds_button, save_button, exit_button]

    shift_up = 40
    border_rect = border_img.get_rect(center=(WIDTH//2, HEIGHT//2 - shift_up))
    arrow_left_rect = arrow_left_img.get_rect(center=(border_rect.left - 40, border_rect.centery))
    arrow_right_rect = arrow_right_img.get_rect(center=(border_rect.right + 40, border_rect.centery))
    border2_rect = border2_img.get_rect(center=(WIDTH//2, border_rect.bottom + 40))
    select_rect = border2_img.get_rect(center=(WIDTH//2, border2_rect.bottom + 25))

    profile_images = [
        load_scaled_image(resource_path("images/MommyOni.png"), 160, 120),
        load_scaled_image(resource_path("images/SarahDu30.png"), 160, 120),
        load_scaled_image(resource_path("images/Sierra.png"), 160, 120),
        load_scaled_image(resource_path("images/Loffy.png"), 160, 120),
        load_scaled_image(resource_path("images/Chappy.png"), 160, 120),
        load_scaled_image(resource_path("images/Rob.png"), 160, 120),
        load_scaled_image(resource_path("images/BotangIna.png"), 160, 120),
    ]
    profile_names = ["MommyOni", "SarahDu30", "Sierra", "Loffy", "Chappy", "Rob", "BotangIna"]

    current_index = selected_player_index
    font_name = pygame.font.SysFont("Comic Sans MS", 28, bold=True)

    # ---------- SAVE SUCCESS POPUP ----------
    popup_font = pygame.font.SysFont("Comic Sans MS", 22, bold=True)  # match sound menu
    save_message_timer = 0

    while True:
        mouse_pos = pygame.mouse.get_pos()
        select_clicked = (current_index == selected_player_index)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    select_sound.play()
                    current_index = (current_index - 1) % len(profile_images)
                if event.key == pygame.K_RIGHT:
                    select_sound.play()
                    current_index = (current_index + 1) % len(profile_images)

            if event.type == pygame.MOUSEBUTTONDOWN:

                # Switch to SOUND MENU
                if sounds_button.is_clicked(event):
                    select_sound.play()
                    return "sound"

                # Back to intro
                if exit_button.is_clicked(event):
                    select_sound.play()
                    return "intro"

                # Arrows
                if arrow_left_rect.collidepoint(event.pos):
                    select_sound.play()
                    current_index = (current_index - 1) % len(profile_images)

                if arrow_right_rect.collidepoint(event.pos):
                    select_sound.play()
                    current_index = (current_index + 1) % len(profile_images)

                # Clicking the profile image
                if border_rect.collidepoint(event.pos):
                    select_sound.play()
                    clicked_index = profile_detail_menu(current_index, profile_images, profile_names)
                    if clicked_index is not None:
                        select_sound.play()
                        current_index = clicked_index

                # SELECT character
                if select_rect.collidepoint(event.pos):
                    select_sound.play()
                    selected_player_index = current_index
                    select_clicked = True

                # ---------- SAVE BUTTON ----------
                if save_button.is_clicked(event):
                    select_sound.play()   # click sound
                    select_sound.play()   # save sound effect (reuse or separate)

                    # Save JSON
                    with open("selected_profile.json", "w") as f:
                        json.dump({"player_index": selected_player_index}, f)

                    save_message_timer = 120  # show popup ~2 seconds

        # Draw background & UI
        screen.blit(background_profile, (0, 0))
        screen.blit(border_img, border_rect)

        # Profile graphic
        profile_img = profile_images[current_index]
        profile_img_rect = profile_img.get_rect(center=border_rect.center)
        screen.blit(profile_img, profile_img_rect)

        # Name border + name
        screen.blit(border2_img, border2_rect)
        name_text = profile_names[current_index]
        text_surf = font_name.render(name_text, True, (154, 255, 50))
        outline_surf = font_name.render(name_text, True, (0, 0, 0))
        name_rect = text_surf.get_rect(center=border2_rect.center)
        for dx, dy in [(-2,-2), (-2,2), (2,-2), (2,2)]:
            screen.blit(outline_surf, (name_rect.x + dx, name_rect.y + dy))
        screen.blit(text_surf, name_rect)

        # Hover arrows
        for arrow_img, arrow_rect in [(arrow_left_img, arrow_left_rect), (arrow_right_img, arrow_right_rect)]:
            if arrow_rect.collidepoint(mouse_pos):
                hover = pygame.transform.scale(arrow_img, (int(50*1.2), int(50*1.2)))
                hover_rect = hover.get_rect(center=arrow_rect.center)
                screen.blit(hover, hover_rect)
            else:
                screen.blit(arrow_img, arrow_rect)

        # SELECT button
        select_image = selected_img if select_clicked else select_img
        if select_rect.collidepoint(mouse_pos):
            scale_factor = 1.2
            img_to_draw = pygame.transform.scale(
                select_image,
                (int(select_image.get_width()*scale_factor),
                 int(select_image.get_height()*scale_factor))
            )
        else:
            img_to_draw = select_image

        img_rect = img_to_draw.get_rect(center=select_rect.center)
        screen.blit(img_to_draw, img_rect)

        # Top buttons
        for btn in profile_buttons:
            btn.draw(screen)

        # ---------- DRAW "SAVED SUCCESSFULLY" ----------
        if save_message_timer > 0:
            feedback_surf = popup_font.render("Saved Successfully", True, (0, 0, 0))  # match sound menu
            feedback_pos = (WIDTH // 2, HEIGHT // 2 + 250)  # same position
            screen.blit(feedback_surf, feedback_surf.get_rect(center=feedback_pos))
            save_message_timer -= 1

        pygame.display.update()
        clock.tick(60)


# ------------------ PROFILE DETAIL MENU -------------------
def profile_detail_menu(current_index, profile_images, profile_names):
    background_detail = load_scaled_image(resource_path("images/background1.0.jpg"), WIDTH, HEIGHT)
    border_img = load_scaled_image(resource_path("images/border.png"), 140, 120)
    profile_logo = load_scaled_image(resource_path("images/profile.png"), 150, 50)

    start_x, start_y = 80, 200
    gap_x, gap_y = 160, 160
    positions = []
    for i in range(len(profile_images)):
        if i < 3:
            positions.append((start_x + i*gap_x, start_y))
        elif i < 6:
            positions.append((start_x + (i-3)*gap_x, start_y + gap_y))
        else:
            positions.append((WIDTH//2, start_y + 2*gap_y))

    profile_scaled_images = [pygame.transform.scale(img, (120, 100)) for img in profile_images]
    font_name = pygame.font.SysFont("Comic Sans MS", 22, bold=True)

    while True:
        mouse_pos = pygame.mouse.get_pos()
        clicked_index = None
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                for idx, pos in enumerate(positions):
                    rect = border_img.get_rect(center=pos)
                    if rect.collidepoint(event.pos):
                        clicked_index = idx
                        break
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None

        if clicked_index is not None:
            select_sound.play()
            return clicked_index

        # Draw background
        screen.blit(background_detail, (0,0))
        first_row_y = positions[0][1]
        logo_rect = profile_logo.get_rect(center=(WIDTH//2, first_row_y - 90))
        screen.blit(profile_logo, logo_rect)

        for img, name, pos in zip(profile_scaled_images, profile_names, positions):
            rect = border_img.get_rect(center=pos)
            screen.blit(border_img, rect)
            img_rect = img.get_rect(center=rect.center)
            screen.blit(img, img_rect)
            text_surf = font_name.render(name, True, (0,0,0))
            text_rect = text_surf.get_rect(center=(rect.centerx, rect.bottom + 15))
            screen.blit(text_surf, text_rect)

        pygame.display.update()
        clock.tick(60)

# ------------------- MAIN LOOP -------------------
if __name__ == "__main__":
    state = "intro"
    while state != "quit":
        if state == "intro": state = intro_menu()
        elif state == "game_mode": state = game_mode_menu()
        elif state == "profile": state = profile_menu()
        elif state == "sound": state = sound_menu()
        elif state == "timecatcher": state = time_catcher_interface()
        elif state == "healthy_foods": state = healthy_foods_interface()
        elif state == "crazy_mode": state = crazy_mode_interface()
    pygame.quit()
    sys.exit()