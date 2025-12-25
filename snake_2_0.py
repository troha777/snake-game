import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="pygame")

import pygame
import random
import os
import json
import sys
from math import sin

pygame.init()

# === ДОПОЛНИТЕЛЬНЫЕ ЦВЕТА ===
white = (255, 255, 255)
yellow = (255, 255, 0)

# === ПУТИ ===
SETTINGS_FILE = "settings.json"
EAT_SOUND_PATH = r"eat.wav"
DIE_SOUND_PATH = r"die.wav"
MUSIC_PATH = r"music.mp3"

# === ПРОВЕРКА ФАЙЛОВ ===
for path in [EAT_SOUND_PATH, DIE_SOUND_PATH, MUSIC_PATH]:
    if os.path.exists(path):
        print(f"✅ Файл найден: {path}")
    else:
        print(f"❌ Файл не найден: {path}")

# === ЗАГРУЗКА НАСТРОЕК ===
default_settings = {
    "god_mode": False,
    "music_volume": 100,
    "sfx_volume": 100,
    "theme": "dark",
    "snake_color": "green",
    "controls": "arrows",
    "music_enabled": True,
    "sfx_enabled": True,
    "high_score": 0,
    "num_food": 1,
    "achievements": {
        "master": False,
        "gold_lover": False,
        "not_honest": False
    },
    "gold_apples_eaten": 0,
    "game_mode": "classic"
}

if os.path.exists(SETTINGS_FILE):
    try:
        with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
            settings = json.load(f)
        for k, v in default_settings.items():
            if k not in settings:
                settings[k] = v
    except Exception as e:
        print(f"❌ Ошибка загрузки settings.json: {e}")
        settings = default_settings
else:
    settings = default_settings

# === ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ ===
god_mode = settings["god_mode"]
music_volume = settings["music_volume"]
sfx_volume = settings["sfx_volume"]
theme = settings["theme"]
snake_color = settings["snake_color"]
controls = settings["controls"]
music_enabled = settings["music_enabled"]
sfx_enabled = settings["sfx_enabled"]
high_score = settings["high_score"]
num_food = settings["num_food"]
achievements = settings["achievements"]
gold_apples_eaten = settings["gold_apples_eaten"]
game_mode = settings["game_mode"]
# --- Инициализация размеров экрана ---
dis_width = 1920
dis_height = 1080

# === ИНИЦИАЛИЗАЦИЯ ОКНА ===
def update_display():
    global dis
    dis = pygame.display.set_mode((dis_width, dis_height))
    pygame.display.set_caption('Ну просто змейка (автор:Трофим)')

update_display()

# === ЦВЕТА ПО ТЕМЕ ===
if theme == "dark":
    bg_menu = (20, 30, 60)
    bg_game = (50, 153, 213)
    text_color = (255, 255, 102)
    button_normal = (70, 130, 180)
    button_hover = (100, 160, 220)
else:
    bg_menu = (220, 230, 255)
    bg_game = (200, 240, 255)
    text_color = (0, 0, 0)
    button_normal = (100, 140, 200)
    button_hover = (70, 110, 180)

# === ЦВЕТА ЗМЕЙКИ ===
color_map = {
    "green": (0, 255, 0),
    "blue": (0, 100, 255),
    "yellow": (255, 255, 0),
    "red": (255, 0, 0),
    "purple": (128, 0, 128)
}
snake_color_rgb = color_map.get(snake_color, (0, 255, 0))

# === ИНИЦИАЛИЗАЦИЯ МИКШЕРА ===
pygame.mixer.quit()
try:
    pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
except pygame.error as e:
    print(f"❌ Ошибка инициализации микшера: {e}")

# === ЗАГРУЗКА ЗВУКОВ ===
def load_sound(path):
    if os.path.exists(path) and sfx_enabled:
        try:
            sound = pygame.mixer.Sound(path)
            sound.set_volume((sfx_volume / 100) if sfx_enabled else 0)
            return sound
        except Exception as e:
            print(f"❌ Не удалось загрузить звук: {path} | Ошибка: {e}")
            return None
    return None

eat_sound = load_sound(EAT_SOUND_PATH)
die_sound = load_sound(DIE_SOUND_PATH)

# === ОБНОВЛЕНИЕ ГРОМКОСТИ ===
def update_sfx_volume():
    global eat_sound, die_sound
    if eat_sound:
        eat_sound.set_volume((sfx_volume / 100) if sfx_enabled else 0)
    if die_sound:
        die_sound.set_volume((sfx_volume / 100) if sfx_enabled else 0)

# === ВОСПРОИЗВЕДЕНИЕ ЗВУКА ===
def play_sound(sound):
    if sound and sfx_enabled:
        try:
            sound.play()
        except Exception as e:
            print(f"❌ Ошибка воспроизведения звука: {e}")

# === МУЗЫКА ===
if os.path.exists(MUSIC_PATH) and music_enabled:
    try:
        pygame.mixer.music.load(MUSIC_PATH)
        pygame.mixer.music.set_volume((music_volume / 100) if music_enabled else 0)
        pygame.mixer.music.play(-1)
        print(f"🎵 Музыка запущена: громкость {music_volume}%")
    except Exception as e:
        print(f"❌ Ошибка воспроизведения музыки: {e}")

# === ЧАСЫ ===
clock = pygame.time.Clock()
snake_block = 10

# === ШРИФТЫ ===
font_style = pygame.font.SysFont("bahnschrift", 25)
score_font = pygame.font.SysFont("comicsansms", 35)
menu_font = pygame.font.SysFont("bahnschrift", 40)
achievement_font = pygame.font.SysFont("bahnschrift", 20)

# === ТИПЫ ЕДЫ ===
food_types = [
    {"color": (255, 0, 0), "weight": 70, "effect": 1, "lifetime": 100},
    {"color": (255, 215, 0), "weight": 20, "effect": 3, "lifetime": 60},
    {"color": (0, 255, 0), "weight": 10, "effect": -1, "lifetime": 50}
]
# === СОХРАНЕНИЕ НАСТРОЕК ===
def save_settings():
    settings.update({
        "god_mode": god_mode,
        "music_volume": music_volume,
        "sfx_volume": sfx_volume,
        "theme": theme,
        "snake_color": snake_color,
        "controls": controls,
        "music_enabled": music_enabled,
        "sfx_enabled": sfx_enabled,
        "high_score": high_score,
        "num_food": num_food,
        "achievements": achievements,
        "gold_apples_eaten": gold_apples_eaten,
        "game_mode": game_mode
    })
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=4)
        print("💾 Настройки сохранены")
    except Exception as e:
        print(f"❌ Ошибка сохранения: {e}")

# === ФУНКЦИИ ОТРИСОВКИ ===
def Your_score(score):
    value = score_font.render(f"Счёт: {score} | Рекорд: {high_score}", True, text_color)
    dis.blit(value, [0, 0])

def get_rainbow_color(step):
    r = (sin(step) * 127 + 128)
    g = (sin(step + 2) * 127 + 128)
    b = (sin(step + 4) * 127 + 128)
    return (r, g, b)

def our_snake(snake_block, snake_list):
    if god_mode:
        step = pygame.time.get_ticks() / 200
        for x in snake_list:
            color = get_rainbow_color(step)
            pygame.draw.rect(dis, color, [x[0], x[1], snake_block, snake_block])
            step += 0.3
    else:
        for x in snake_list:
            pygame.draw.rect(dis, snake_color_rgb, [x[0], x[1], snake_block, snake_block])

def draw_achievements(score):
    achs = []
    if score >= 100 and not achievements["master"]:
        achs.append("Мастер")
    if gold_apples_eaten >= 10 and not achievements["gold_lover"]:
        achs.append("Любитель золота")
    if god_mode and score >= 100 and not achievements["not_honest"]:
        achs.append("Не честный мастер")

    for i, name in enumerate(achs):
        text = achievement_font.render(f"[ДОСТИЖЕНИЕ] {name}", True, yellow)
        y = dis_height - 40 - i * 30
        dis.blit(text, [dis_width - text.get_width() - 20, y])

def message(msg, color):
    mesg = font_style.render(msg, True, color)
    dis.blit(mesg, [dis_width / 6, dis_height / 3])

def draw_button(text, x, y, width, height, hover=False):
    base_width, base_height = width, height
    if hover:
        width = int(width * 1.05)
        height = int(height * 1.05)
        x = x - (width - base_width) // 2
        y = y - (height - base_height) // 2

    color = button_hover if hover else button_normal
    pygame.draw.rect(dis, color, [x, y, width, height], border_radius=12)
    pygame.draw.rect(dis, text_color, [x, y, width, height], 3, border_radius=12)

    font_size = 40
    while font_size > 10:
        font = pygame.font.SysFont("bahnschrift", font_size)
        text_surf = font.render(text, True, text_color)
        if text_surf.get_width() < width - 20:
            break
        font_size -= 2

    text_rect = text_surf.get_rect(center=(x + width / 2, y + height / 2))
    dis.blit(text_surf, text_rect)
# === МЕНЮ ВЫБОРА СКОРОСТИ ===
def speed_menu():
    speeds = {"Медленно": 10, "Средне": 15, "быстро": 20, "Очень быстро": 25}
    keys = list(speeds.keys())
    selected = 1

    while True:
        dis.fill(bg_menu)
        title = menu_font.render("СКОРОСТЬ", True, text_color)
        dis.blit(title, [dis_width / 2 - title.get_width() / 2, 100])

        for i, key in enumerate(keys):
            color = button_hover if selected == i else text_color
            text = menu_font.render(f"> {key} <", True, color) if selected == i else font_style.render(key, True, text_color)
            dis.blit(text, [dis_width / 2 - text.get_width() / 2, 200 + i * 60])

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_settings()
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(keys)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(keys)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    return speeds[keys[selected]]
                elif event.key == pygame.K_ESCAPE:
                    return speeds[keys[selected]]
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                for i, key in enumerate(keys):
                    text = menu_font.render(f"> {key} <", True, text_color) if i == selected else font_style.render(key, True, text_color)
                    rect = pygame.Rect(dis_width / 2 - text.get_width() / 2, 200 + i * 60, text.get_width(), text.get_height())
                    if rect.collidepoint(mx, my):
                        return speeds[key]

# === МЕНЮ СЛОЖНОСТИ ===
def difficulty_menu():
    difficulties = ["easy", "medium", "hard", "extreme"]
    labels = ["Лёгкая", "Средняя", "Сложная", "Экстремальная"]
    selected = 1

    while True:
        dis.fill(bg_menu)
        title = menu_font.render("СЛОЖНОСТЬ", True, text_color)
        dis.blit(title, [dis_width / 2 - title.get_width() / 2, 100])

        for i, label in enumerate(labels):
            color = button_hover if selected == i else text_color
            text = menu_font.render(f"> {label} <", True, color) if selected == i else font_style.render(label, True, text_color)
            dis.blit(text, [dis_width / 2 - text.get_width() / 2, 200 + i * 60])

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_settings()
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(difficulties)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(difficulties)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    return difficulties[selected]
                elif event.key == pygame.K_ESCAPE:
                    return difficulties[selected]
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                for i, label in enumerate(labels):
                    text = menu_font.render(f"> {label} <", True, text_color) if i == selected else font_style.render(label, True, text_color)
                    rect = pygame.Rect(dis_width / 2 - text.get_width() / 2, 200 + i * 60, text.get_width(), text.get_height())
                    if rect.collidepoint(mx, my):
                        return difficulties[i]

# === МЕНЮ СПРАВКИ ===
def help_menu():
    while True:
        dis.fill(bg_menu)
        title = menu_font.render("СПРАВКА", True, text_color)
        dis.blit(title, [dis_width / 2 - title.get_width() / 2, 40])

        lines = [
            "УПРАВЛЕНИЕ:",
            "",
            "  Стрелки / WASD — движение",
            "  P — пауза",
            "  Пробел — ускорение",
            "",
            "ЕДА:",
            "   Красное яблоко — +1",
            "   Золотое — +3 (редко)",
            "   Ядовитое — -1 (осторожно!)",
            "",
            "ШУТЕР:",
            "   F — стрелять",
            "",
            "Новые изменения:",
            "  • В бессмертии — радужная змейка",
            "  • Ядовитое яблоко — снижает скорость",
            "",
            "В МЕНЮ:",
            "  Клик мышкой — выбор",
            "  Esc — выход из паузы",
            "",
            "НАСТРОЙКИ:",
            "  [B] — Бессмертие",
            "  [T] — Тема",
            "  [C] — Цвет змейки",
            "  [U] — Управление",
            "  [N] — Количество яблок",
            "  [M] — Музыка",
            "  [S] — Звуки",
            "  [G] — Режим игры",
            "",
            "Нажмите Esc или кликните",
            "вне кнопки, чтобы выйти"
        ]

        y_offset = 120
        for line in lines:
            if line.strip() in ["УПРАВЛЕНИЕ:", "ЕДА:", "ШУТЕР:", "В МЕНЮ:", "НАСТРОЙКИ:"]:
                label = font_style.render(line, True, button_hover)
            else:
                label = font_style.render(line, True, text_color)
            dis.blit(label, [dis_width / 2 - label.get_width() / 2, y_offset])
            y_offset += 40

        back_rect = pygame.Rect(dis_width / 2 - 100, y_offset + 30, 200, 50)
        mx, my = pygame.mouse.get_pos()
        back_hover = back_rect.collidepoint(mx, my)
        draw_button("Назад", dis_width / 2 - 100, y_offset + 30, 200, 50, back_hover)

        pygame.display.update()

        clock.tick(30)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_settings()
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_hover:
                    return
                if not back_rect.collidepoint(mx, my):
                    return
# === МЕНЮ ПАУЗЫ ===
def pause_menu(score):
    while True:
        overlay = pygame.Surface((dis_width, dis_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        dis.blit(overlay, (0, 0))

        title = menu_font.render("ПАУЗА", True, text_color)
        dis.blit(title, [dis_width / 2 - 100, dis_height / 4])

        score_text = score_font.render(f"Ваш счёт: {score}", True, text_color)
        dis.blit(score_text, [dis_width / 2 - score_text.get_width() / 2, dis_height / 4 + 60])

        button_width = 300
        button_height = 60
        resume_y = dis_height / 2 + 20
        settings_y = dis_height / 2 + 100
        menu_y = dis_height / 2 + 180

        mx, my = pygame.mouse.get_pos()
        resume_hover = pygame.Rect(dis_width/2 - button_width/2, resume_y, button_width, button_height).collidepoint(mx, my)
        settings_hover = pygame.Rect(dis_width/2 - button_width/2, settings_y, button_width, button_height).collidepoint(mx, my)
        menu_hover = pygame.Rect(dis_width/2 - button_width/2, menu_y, button_width, button_height).collidepoint(mx, my)

        draw_button("Продолжить", dis_width/2 - button_width/2, resume_y, button_width, button_height, resume_hover)
        draw_button("Настройки", dis_width/2 - button_width/2, settings_y, button_width, button_height, settings_hover)
        draw_button("В меню", dis_width/2 - button_width/2, menu_y, button_width, button_height, menu_hover)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_settings()
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    return True
            if event.type == pygame.MOUSEBUTTONDOWN:
                if resume_hover:
                    return True
                if settings_hover:
                    settings_menu()
                if menu_hover:
                    save_settings()
                    main_menu()
                    return False

# === МЕНЮ НАСТРОЕК ===
def apply_settings(god, thm, col, ctrl, mus_en, sfx_en, mus_vol, sfx_vol, nf, mode):
    global god_mode, theme, snake_color, controls, music_enabled, sfx_enabled
    global music_volume, sfx_volume, bg_menu, bg_game, text_color, button_normal, button_hover, snake_color_rgb
    global num_food, game_mode

    god_mode = god
    theme = thm
    snake_color = col
    controls = ctrl
    music_enabled = mus_en
    sfx_enabled = sfx_en
    music_volume = mus_vol
    sfx_volume = sfx_vol
    num_food = nf
    game_mode = mode

    if theme == "dark":
        bg_menu = (20, 30, 60)
        bg_game = (50, 153, 213)
        text_color = (255, 255, 102)
        button_normal = (70, 130, 180)
        button_hover = (100, 160, 220)
    else:
        bg_menu = (220, 230, 255)
        bg_game = (200, 240, 255)
        text_color = (0, 0, 0)
        button_normal = (100, 140, 200)
        button_hover = (70, 110, 180)

    snake_color_rgb = color_map.get(snake_color, (0, 255, 0))
    pygame.mixer.music.set_volume((music_volume / 100) if music_enabled else 0)
    update_sfx_volume()
    save_settings()

def draw_setting_label(text, x, y):
    label = font_style.render(text, True, text_color)
    dis.blit(label, (x, y))

def draw_switch(x, y, state):
    color = (0, 200, 0) if state else (200, 0, 0)
    pygame.draw.rect(dis, color, (x, y, 60, 30), border_radius=15)
    pos = x + 38 if state else x + 12
    pygame.draw.circle(dis, white, (pos, y + 15), 10)

def draw_slider(x, y, value):
    pygame.draw.rect(dis, (100, 100, 100), (x, y, 200, 10), border_radius=5)
    knob_x = x + (value / 100) * 200
    pygame.draw.circle(dis, yellow, (knob_x, y + 5), 12)

def settings_menu():
    global god_mode, music_volume, sfx_volume, theme, snake_color, controls, music_enabled, sfx_enabled, high_score
    global bg_menu, text_color, button_normal, button_hover, snake_color_rgb, bg_game, num_food, game_mode

    temp_god = god_mode
    temp_theme = theme
    temp_snake_color = snake_color
    temp_controls = controls
    temp_music_enabled = music_enabled
    temp_sfx_enabled = sfx_enabled
    temp_music_vol = music_volume
    temp_sfx_vol = sfx_volume
    temp_num_food = num_food
    temp_game_mode = game_mode

    color_options = ["green", "blue", "yellow", "red", "purple"]
    color_positions = {}
    slider_drag = None

    while True:
        dis.fill(bg_menu)
        title = menu_font.render("НАСТРОЙКИ", True, text_color)
        dis.blit(title, [dis_width / 2 - title.get_width() / 2, 40])

        spacing = 70
        y_start = 100
        col_x = dis_width / 2 - 250
        val_x = dis_width / 2 - 50
        slider_x = dis_width / 2 + 50

        mx, my = pygame.mouse.get_pos()

        # [B] Бессмертие
        draw_setting_label("[B] Бессмертие", col_x, y_start)
        draw_switch(val_x, y_start, temp_god)
        god_switch_rect = pygame.Rect(val_x, y_start - 10, 60, 30)

        # [T] Тема
        draw_setting_label("[T] Тема", col_x, y_start + spacing)
        theme_text = "Тёмная" if temp_theme == "dark" else "Светлая"
        theme_surf = font_style.render(theme_text, True, text_color)
        dis.blit(theme_surf, (val_x, y_start + spacing))
        theme_rect = pygame.Rect(val_x - 10, y_start + spacing, 120, 40)

        # [C] Цвет змейки
        draw_setting_label("[C] Цвет змейки", col_x, y_start + 2 * spacing)
        cx = val_x
        for i, c in enumerate(color_options):
            rect = pygame.Rect(cx + i * 50, y_start + 2 * spacing, 40, 40)
            pygame.draw.rect(dis, color_map[c], rect, border_radius=20)
            if temp_snake_color == c:
                pygame.draw.rect(dis, white, rect, width=4, border_radius=20)
            color_positions[c] = rect

        # [U] Управление
        draw_setting_label("[U] Управление", col_x, y_start + 3 * spacing)
        ctrl_text = "WASD" if temp_controls == "wasd" else "Стрелки"
        ctrl_surf = font_style.render(ctrl_text, True, text_color)
        dis.blit(ctrl_surf, (val_x, y_start + 3 * spacing))
        ctrl_rect = pygame.Rect(val_x - 10, y_start + 3 * spacing, 100, 40)

        # [N] Количество яблок
        draw_setting_label("[N] Яблок", col_x, y_start + 4 * spacing)
        food_text = str(temp_num_food)
        food_surf = font_style.render(food_text, True, text_color)
        dis.blit(food_surf, (val_x, y_start + 4 * spacing))
        food_rect = pygame.Rect(val_x - 10, y_start + 4 * spacing, 80, 40)

        # [G] Режим игры
        draw_setting_label("[G] Режим игры", col_x, y_start + 5 * spacing)
        mode_text = "Шутер" if temp_game_mode == "shooter" else "Классика"
        mode_surf = font_style.render(mode_text, True, text_color)
        dis.blit(mode_surf, (val_x, y_start + 5 * spacing))
        game_mode_rect = pygame.Rect(val_x - 10, y_start + 5 * spacing, 120, 40)

        # [M] Музыка
        draw_setting_label("[M] Музыка", col_x, y_start + 6 * spacing)
        draw_switch(val_x, y_start + 6 * spacing, temp_music_enabled)
        music_switch_rect = pygame.Rect(val_x, y_start + 6 * spacing - 10, 60, 30)
        draw_slider(slider_x, y_start + 6 * spacing + 10, temp_music_vol)
        music_slider_knob = pygame.Rect(slider_x - 10 + (temp_music_vol / 100) * 200, y_start + 6 * spacing + 5, 20, 20)

        # [S] Звуки
        draw_setting_label("[S] Звуки", col_x, y_start + 7 * spacing)
        draw_switch(val_x, y_start + 7 * spacing, temp_sfx_enabled)
        sfx_switch_rect = pygame.Rect(val_x, y_start + 7 * spacing - 10, 60, 30)
        draw_slider(slider_x, y_start + 7 * spacing + 10, temp_sfx_vol)
        sfx_slider_knob = pygame.Rect(slider_x - 10 + (temp_sfx_vol / 100) * 200, y_start + 7 * spacing + 5, 20, 20)

        # [R] Сброс рекорда
        reset_rect = pygame.Rect(dis_width / 2 - 150, y_start + 8 * spacing, 300, 50)
        reset_text = f"[R] Сбросить рекорд (текущий: {high_score})"
        draw_button(reset_text, dis_width / 2 - 150, y_start + 8 * spacing, 300, 50, reset_rect.collidepoint(mx, my))

        # Кнопки Сохранить/Отмена
        save_rect = pygame.Rect(dis_width / 2 - 220, dis_height - 100, 200, 60)
        cancel_rect = pygame.Rect(dis_width / 2 + 20, dis_height - 100, 200, 60)
        draw_button("Сохранить", dis_width / 2 - 220, dis_height - 100, 200, 60, save_rect.collidepoint(mx, my))
        draw_button("Отмена", dis_width / 2 + 20, dis_height - 100, 200, 60, cancel_rect.collidepoint(mx, my))

        help_text = font_style.render("Нажмите клавишу в скобках или кликните", True, text_color)
        dis.blit(help_text, [dis_width / 2 - help_text.get_width() / 2, dis_height - 40])

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_settings()
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_b:
                    temp_god = not temp_god
                elif event.key == pygame.K_t:
                    temp_theme = "light" if temp_theme == "dark" else "dark"
                elif event.key == pygame.K_u:
                    temp_controls = "wasd" if temp_controls == "arrows" else "arrows"
                elif event.key == pygame.K_m:
                    temp_music_enabled = not temp_music_enabled
                elif event.key == pygame.K_s:
                    temp_sfx_enabled = not temp_sfx_enabled
                elif event.key == pygame.K_g:
                    temp_game_mode = "shooter" if temp_game_mode == "classic" else "classic"
                elif event.key == pygame.K_r:
                    high_score = 0

            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                if god_switch_rect.collidepoint(mx, my):
                    temp_god = not temp_god
                elif theme_rect.collidepoint(mx, my):
                    temp_theme = "light" if temp_theme == "dark" else "dark"
                elif ctrl_rect.collidepoint(mx, my):
                    temp_controls = "wasd" if temp_controls == "arrows" else "arrows"
                elif game_mode_rect.collidepoint(mx, my):
                    temp_game_mode = "shooter" if temp_game_mode == "classic" else "classic"
                elif music_switch_rect.collidepoint(mx, my):
                    temp_music_enabled = not temp_music_enabled
                elif sfx_switch_rect.collidepoint(mx, my):
                    temp_sfx_enabled = not temp_sfx_enabled
                elif food_rect.collidepoint(mx, my):
                    options = [1, 2, 3, 5, 10, 20]
                    idx = options.index(temp_num_food) if temp_num_food in options else 0
                    temp_num_food = options[(idx + 1) % len(options)]
                elif reset_rect.collidepoint(mx, my):
                    high_score = 0
                elif save_rect.collidepoint(mx, my):
                    apply_settings(temp_god, temp_theme, temp_snake_color, temp_controls,
                                  temp_music_enabled, temp_sfx_enabled, temp_music_vol, temp_sfx_vol,
                                  temp_num_food, temp_game_mode)
                    return
                elif cancel_rect.collidepoint(mx, my):
                    return
                else:
                    for c, rect in color_positions.items():
                        if rect.collidepoint(mx, my):
                            temp_snake_color = c
                    if music_slider_knob.collidepoint(mx, my):
                        slider_drag = 'music'
                    elif sfx_slider_knob.collidepoint(mx, my):
                        slider_drag = 'sfx'

            elif event.type == pygame.MOUSEBUTTONUP:
                slider_drag = None

            elif event.type == pygame.MOUSEMOTION and slider_drag:
                mx, my = event.pos
                if slider_drag == 'music':
                    temp_music_vol = max(0, min(100, int((mx - (slider_x - 10)) / 200 * 100)))
                elif slider_drag == 'sfx':
                    temp_sfx_vol = max(0, min(100, int((mx - (slider_x - 10)) / 200 * 100)))

        clock.tick(30)
# === ГЕНЕРАЦИЯ СТЕН ===
def generate_walls(num_walls):
    if num_walls == 0:
        return []
    walls = []
    snake_start_zone = pygame.Rect(dis_width / 2 - 100, dis_height / 2 - 100, 200, 200)
    for _ in range(num_walls):
        while True:
            width = random.randint(50, 200)
            height = random.randint(10, 20)
            if random.choice([True, False]):
                width, height = height, width
            x = random.randint(0, dis_width - width)
            y = random.randint(0, dis_height - height)
            wall_rect = pygame.Rect(x, y, width, height)
            if not wall_rect.colliderect(snake_start_zone):
                walls.append([x, y, width, height])
                break
    return walls

# === ГЕНЕРАЦИЯ ЕДЫ С РАЗНЫМИ ТИПАМИ ===
def spawn_foods(num, current_walls):
    foods = []
    attempts = 0
    max_attempts = 1000
    snake_start_zone = pygame.Rect(dis_width / 2 - 100, dis_height / 2 - 100, 200, 200)

    while len(foods) < num and attempts < max_attempts:
        attempts += 1

        foodx = round(random.randrange(0, dis_width - snake_block) / 10.0) * 10.0
        foody = round(random.randrange(0, dis_height - snake_block) / 10.0) * 10.0
        food_rect = pygame.Rect(foodx, foody, snake_block, snake_block)

        if food_rect.colliderect(snake_start_zone):
            continue

        overlap_with_wall = any(
            pygame.Rect(wall[0], wall[1], wall[2], wall[3]).colliderect(food_rect)
            for wall in current_walls
        )
        if overlap_with_wall:
            continue

        too_close = any(
            abs(fx - foodx) < snake_block and abs(fy - foody) < snake_block
            for fx, fy, _ in foods
        )
        if too_close:
            continue

        food_type = random.choices(food_types, weights=[t["weight"] for t in food_types])[0]
        foods.append((foodx, foody, food_type))

    return foods if foods else [(dis_width / 2, dis_height / 2, food_types[0])]
# === ИГРОВОЙ ЦИКЛ ===
def gameLoop(speed, num_walls):
    global high_score, achievements, gold_apples_eaten
    game_over = False
    game_close = False
    paused = False
    x1 = dis_width / 2
    y1 = dis_height / 2
    x1_change = snake_block
    y1_change = 0
    current_direction = "RIGHT"
    snake_List = []
    Length_of_snake = 1

    walls = generate_walls(num_walls)
    base_speed = speed
    current_speed = speed
    foods = spawn_foods(num_food, walls)
    poison_effect_timer = 0
    POISON_DURATION = 600
    achievement_popup = None
    achievement_timer = 0
    ACHIEVEMENT_DURATION = 180
    level_up_popup = None
    level_up_timer = 0
    LEVEL_UP_DURATION = 180
    current_level = 1
    level_targets = {2: 5, 3: 10, 4: 15, 5: 20, 6: 25, 7: 30, 8: 35, 9: 40, 10: 45}

    while not game_over:
        # === Цикл проигрыша ===
        while game_close:
            dis.fill(bg_game)
            message("Вы проиграли! Q — меню, C — ещё раз", text_color)
            Your_score(Length_of_snake - 1)
            pygame.display.update()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    save_settings()
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        print("✅ Q нажат — в меню")
                        if Length_of_snake - 1 > high_score:
                            high_score = Length_of_snake - 1
                        save_settings()
                        return
                    elif event.key == pygame.K_c:
                        print("✅ C нажат — новая игра")
                        gameLoop(speed, num_walls)
                        return

        # === Основные события ===
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_over = True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = True

        # === Пауза ===
        if paused:
            result = pause_menu(Length_of_snake - 1)
            if not result:
                return
            paused = False
            continue

        # === Управление ===
        keys = pygame.key.get_pressed()
        new_direction = current_direction

        if controls == "wasd":
            if keys[pygame.K_w] and current_direction != "DOWN":
                new_direction = "UP"
            elif keys[pygame.K_s] and current_direction != "UP":
                new_direction = "DOWN"
            elif keys[pygame.K_a] and current_direction != "RIGHT":
                new_direction = "LEFT"
            elif keys[pygame.K_d] and current_direction != "LEFT":
                new_direction = "RIGHT"
        if keys[pygame.K_UP] and current_direction != "DOWN":
            new_direction = "UP"
        elif keys[pygame.K_DOWN] and current_direction != "UP":
            new_direction = "DOWN"
        elif keys[pygame.K_LEFT] and current_direction != "RIGHT":
            new_direction = "LEFT"
        elif keys[pygame.K_RIGHT] and current_direction != "LEFT":
            new_direction = "RIGHT"

        if new_direction != current_direction:
            if new_direction == "LEFT":
                x1_change, y1_change = -snake_block, 0
            elif new_direction == "RIGHT":
                x1_change, y1_change = snake_block, 0
            elif new_direction == "UP":
                x1_change, y1_change = 0, -snake_block
            elif new_direction == "DOWN":
                x1_change, y1_change = 0, snake_block
            current_direction = new_direction

        # === Скорость (ускорение и яд) ===
        base_current = base_speed * 2 if keys[pygame.K_SPACE] else base_speed
        current_speed = base_speed * 0.75 if poison_effect_timer > 0 else base_current
        if poison_effect_timer > 0:
            poison_effect_timer -= 1

        # === Движение ===
        x1 += x1_change
        y1 += y1_change

        # === Проверка границ ===
        if x1 >= dis_width or x1 < 0 or y1 >= dis_height or y1 < 0:
            if not god_mode:
                play_sound(die_sound)
            game_close = True

        # === Проверка стен ===
        head_rect = pygame.Rect(x1, y1, snake_block, snake_block)
        for wall in walls:
            wall_rect = pygame.Rect(wall[0], wall[1], wall[2], wall[3])
            if head_rect.colliderect(wall_rect) and not god_mode:
                play_sound(die_sound)
                game_close = True
                break

        # === Самопересечение ===
        for x in snake_List[:-1]:
            if x == [x1, y1] and not god_mode:
                play_sound(die_sound)
                game_close = True

        # === Отрисовка ===
        dis.fill(bg_game)
        for food in foods:
            foodx, foody, food_type = food
            pygame.draw.rect(dis, food_type["color"], [foodx, foody, snake_block, snake_block])
            if food_type["color"] == (255, 215, 0):
                pygame.draw.circle(dis, yellow, (foodx + 5, foody + 5), 3)
        for wall in walls:
            pygame.draw.rect(dis, (0, 0, 0), wall)

        snake_Head = [x1, y1]
        snake_List.append(snake_Head)
        if len(snake_List) > Length_of_snake:
            del snake_List[0]
        our_snake(snake_block, snake_List)

        Your_score(Length_of_snake - 1)
        draw_achievements(Length_of_snake - 1)

        # === Анимация достижений ===
        if achievement_popup and achievement_timer > 0:
            alpha = 255
            if achievement_timer < ACHIEVEMENT_DURATION // 2:
                alpha = int(255 * (achievement_timer / (ACHIEVEMENT_DURATION // 2)))
            elif achievement_timer > ACHIEVEMENT_DURATION * 0.7:
                alpha = int(255 * (1 - (achievement_timer - ACHIEVEMENT_DURATION * 0.7) / (ACHIEVEMENT_DURATION * 0.3)))
            popup = achievement_font.render(f"[ДОСТИЖЕНИЕ] {achievement_popup}", True, yellow)
            popup_surf = pygame.Surface(popup.get_size(), pygame.SRCALPHA)
            popup_surf.blit(popup, (0, 0))
            popup_surf.set_alpha(alpha)
            popup_x = dis_width // 2 - popup.get_width() // 2
            popup_y = dis_height // 2 - 100
            dis.blit(popup_surf, (popup_x, popup_y))
            achievement_timer -= 1

        # === Анимация уровня ===
        if level_up_timer > 0:
            alpha = 255
            if level_up_timer < LEVEL_UP_DURATION // 2:
                alpha = int(255 * (level_up_timer / (LEVEL_UP_DURATION // 2)))
            elif level_up_timer > LEVEL_UP_DURATION * 0.7:
                alpha = int(255 * (1 - (level_up_timer - LEVEL_UP_DURATION * 0.7) / (LEVEL_UP_DURATION * 0.3)))
            level_msg = menu_font.render(level_up_popup, True, yellow)
            level_surf = pygame.Surface(level_msg.get_size(), pygame.SRCALPHA)
            level_surf.blit(level_msg, (0, 0))
            level_surf.set_alpha(alpha)
            level_x = dis_width // 2 - level_msg.get_width() // 2
            level_y = dis_height // 2
            dis.blit(level_surf, (level_x, level_y))
            level_up_timer -= 1

        pygame.display.update()

        # === Съедание еды ===
        eaten = False
        for i, (foodx, foody, food_type) in enumerate(foods):
            if x1 == foodx and y1 == foody:
                if food_type["effect"] > 0:
                    Length_of_snake += food_type["effect"]
                    play_sound(eat_sound)
                    if food_type["color"] == (255, 215, 0):
                        gold_apples_eaten += 1
                else:
                    Length_of_snake = max(1, Length_of_snake + food_type["effect"])
                    play_sound(die_sound)
                    poison_effect_timer = POISON_DURATION
                foods[i] = spawn_foods(1, walls)[0]
                eaten = True
                break

        score = Length_of_snake - 1

        # === Достижения ===
        if score >= 100 and not achievements["master"]:
            achievements["master"] = True
            achievement_popup = "Мастер"
            achievement_timer = ACHIEVEMENT_DURATION
            save_settings()

        if gold_apples_eaten >= 10 and not achievements["gold_lover"]:
            achievements["gold_lover"] = True
            achievement_popup = "Любитель золота"
            achievement_timer = ACHIEVEMENT_DURATION
            save_settings()

        if god_mode and score >= 100 and not achievements["not_honest"]:
            achievements["not_honest"] = True
            achievement_popup = "Не честный мастер"
            achievement_timer = ACHIEVEMENT_DURATION
            save_settings()

        # === Повышение уровня ===
        if eaten and current_level < 10:
            next_level = current_level + 1
            if next_level in level_targets:
                target_score = level_targets[next_level]
                if score >= target_score:
                    current_level = next_level
                    level_up_popup = "🎉 ФИНАЛ! Уровень 10! 🎉" if current_level == 10 else f"Уровень {current_level}!"
                    level_up_timer = LEVEL_UP_DURATION

                    if current_level == 3:
                        walls.extend(generate_walls(3))
                    elif current_level == 4:
                        base_speed = min(speed + 5, 35)
                    elif current_level == 6:
                        walls.extend(generate_walls(5))
                    elif current_level == 7:
                        base_speed = min(base_speed + 1, 40)
                    elif current_level == 8:
                        walls.extend(generate_walls(8))
                    elif current_level in [9, 10]:
                        base_speed = min(base_speed + 1, 45)

                    if current_level >= 6:
                        foods = spawn_foods(num_food, walls)

        clock.tick(current_speed)

# === РЕЖИМ ШУТЕРА ===
def shooter_game_loop(speed, num_walls):
    global high_score, achievements, gold_apples_eaten
    game_over = False
    game_close = False
    paused = False
    x1 = dis_width / 2
    y1 = dis_height / 2
    x1_change = snake_block
    y1_change = 0
    current_direction = "RIGHT"
    snake_List = []
    Length_of_snake = 1

    bullets = []
    BULLET_SPEED = 20
    enemies = []
    ENEMY_SIZE = 10
    ENEMY_SPEED = 2.5
    num_enemies = max(2, 3 + (num_walls // 5))

    for _ in range(num_enemies):
        x = random.randint(0, dis_width - ENEMY_SIZE)
        y = random.randint(0, dis_height - ENEMY_SIZE)
        while abs(x - x1) < 150 and abs(y - y1) < 150:
            x = random.randint(0, dis_width - ENEMY_SIZE)
            y = random.randint(0, dis_height - ENEMY_SIZE)
        enemies.append({
            'x': x, 'y': y,
            'dx': random.choice([-1, 1]) * ENEMY_SPEED,
            'dy': random.choice([-1, 1]) * ENEMY_SPEED,
            'body': [], 'length': 3,
            'color': (220, 20, 60)
        })

    walls = generate_walls(num_walls)
    base_speed = speed
    current_speed = speed
    foods = spawn_foods(num_food, walls)
    score = 0
    achievement_popup = None
    achievement_timer = 0
    ACHIEVEMENT_DURATION = 180

    while not game_over:
        # === Цикл проигрыша ===
        while game_close:
            dis.fill(bg_game)
            message("Проиграл! Q — меню, C — ещё раз", text_color)
            Your_score(score)
            pygame.display.update()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    save_settings()
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        print("✅ Q нажат — в меню")
                        if score > high_score:
                            high_score = score
                        save_settings()
                        return  # ← ВЫХОД В МЕНЮ
                    elif event.key == pygame.K_c:
                        print("✅ C нажат — новая игра")
                        shooter_game_loop(speed, num_walls)
                        return  # ← РЕКУРСИВНЫЙ ЗАПУСК

        # === Основные события ===
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_over = True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = True
                if event.key == pygame.K_f and not paused:
                    if current_direction == "RIGHT":
                        bullets.append([x1 + snake_block, y1 + snake_block // 2, "right"])
                    elif current_direction == "LEFT":
                        bullets.append([x1, y1 + snake_block // 2, "left"])
                    elif current_direction == "UP":
                        bullets.append([x1 + snake_block // 2, y1, "up"])
                    elif current_direction == "DOWN":
                        bullets.append([x1 + snake_block // 2, y1 + snake_block, "down"])

        # === Пауза ===
        if paused:
            result = pause_menu(score)
            if not result:
                return
            paused = False
            continue

        # === Управление ===
        keys = pygame.key.get_pressed()
        new_direction = current_direction

        if controls == "wasd":
            if keys[pygame.K_w] and current_direction != "DOWN":
                new_direction = "UP"
            elif keys[pygame.K_s] and current_direction != "UP":
                new_direction = "DOWN"
            elif keys[pygame.K_a] and current_direction != "RIGHT":
                new_direction = "LEFT"
            elif keys[pygame.K_d] and current_direction != "LEFT":
                new_direction = "RIGHT"
        if keys[pygame.K_UP] and current_direction != "DOWN":
            new_direction = "UP"
        elif keys[pygame.K_DOWN] and current_direction != "UP":
            new_direction = "DOWN"
        elif keys[pygame.K_LEFT] and current_direction != "RIGHT":
            new_direction = "LEFT"
        elif keys[pygame.K_RIGHT] and current_direction != "LEFT":
            new_direction = "RIGHT"

        if new_direction != current_direction:
            if new_direction == "LEFT":
                x1_change, y1_change = -snake_block, 0
            elif new_direction == "RIGHT":
                x1_change, y1_change = snake_block, 0
            elif new_direction == "UP":
                x1_change, y1_change = 0, -snake_block
            elif new_direction == "DOWN":
                x1_change, y1_change = 0, snake_block
            current_direction = new_direction

        # === Движение ===
        x1 += x1_change
        y1 += y1_change

        if x1 >= dis_width or x1 < 0 or y1 >= dis_height or y1 < 0:
            if not god_mode:
                play_sound(die_sound)
            game_close = True

        # === Пули ===
        for bullet in bullets[:]:
            if bullet[2] == "right":
                bullet[0] += BULLET_SPEED
            elif bullet[2] == "left":
                bullet[0] -= BULLET_SPEED
            elif bullet[2] == "up":
                bullet[1] -= BULLET_SPEED
            elif bullet[2] == "down":
                bullet[1] += BULLET_SPEED

            if (bullet[0] < -10 or bullet[0] > dis_width + 10 or
                bullet[1] < -10 or bullet[1] > dis_height + 10):
                bullets.remove(bullet)

        # === Движение врагов ===
        for enemy in enemies:
            enemy['x'] += enemy['dx']
            enemy['y'] += enemy['dy']
            if enemy['x'] <= 0 or enemy['x'] >= dis_width - ENEMY_SIZE:
                enemy['dx'] *= -1
            if enemy['y'] <= 0 or enemy['y'] >= dis_height - ENEMY_SIZE:
                enemy['dy'] *= -1
            enemy['body'].append([enemy['x'], enemy['y']])
            if len(enemy['body']) > enemy['length']:
                enemy['body'].pop(0)

        # === Попадание пули ===
        for bullet in bullets[:]:
            bullet_rect = pygame.Rect(bullet[0] - 3, bullet[1] - 3, 6, 6)
            for enemy in enemies[:]:
                for part in enemy['body']:
                    enemy_rect = pygame.Rect(part[0], part[1], ENEMY_SIZE, ENEMY_SIZE)
                    if bullet_rect.colliderect(enemy_rect):
                        if bullet in bullets:
                            bullets.remove(bullet)
                        enemies.remove(enemy)
                        score += 10
                        play_sound(eat_sound)
                        x = random.randint(0, dis_width - ENEMY_SIZE)
                        y = random.randint(0, dis_height - ENEMY_SIZE)
                        while abs(x - x1) < 150 and abs(y - y1) < 150:
                            x = random.randint(0, dis_width - ENEMY_SIZE)
                            y = random.randint(0, dis_height - ENEMY_SIZE)
                        enemies.append({
                            'x': x, 'y': y,
                            'dx': random.choice([-1, 1]) * ENEMY_SPEED,
                            'dy': random.choice([-1, 1]) * ENEMY_SPEED,
                            'body': [], 'length': 3,
                            'color': (220, 20, 60)
                        })
                        break
                else:
                    continue
                break

        # === Столкновение с врагом ===
        head_rect = pygame.Rect(x1, y1, snake_block, snake_block)
        for enemy in enemies:
            for part in enemy['body']:
                enemy_rect = pygame.Rect(part[0], part[1], ENEMY_SIZE, ENEMY_SIZE)
                if head_rect.colliderect(enemy_rect) and not god_mode:
                    play_sound(die_sound)
                    game_close = True
                    break

        # === Еда ===
        for i, (foodx, foody, food_type) in enumerate(foods):
            if x1 == foodx and y1 == foody:
                if food_type["effect"] > 0:
                    Length_of_snake += food_type["effect"]
                    play_sound(eat_sound)
                    if food_type["color"] == (255, 215, 0):
                        gold_apples_eaten += 1
                else:
                    Length_of_snake = max(1, Length_of_snake + food_type["effect"])
                    play_sound(die_sound)
                foods[i] = spawn_foods(1, walls)[0]
                break

        # === Отрисовка ===
        dis.fill(bg_game)
        for food in foods:
            foodx, foody, food_type = food
            pygame.draw.rect(dis, food_type["color"], [foodx, foody, snake_block, snake_block])
            if food_type["color"] == (255, 215, 0):
                pygame.draw.circle(dis, yellow, (foodx + 5, foody + 5), 3)
        for wall in walls:
            pygame.draw.rect(dis, (0, 0, 0), wall)
        for bullet in bullets:
            pygame.draw.rect(dis, yellow, [bullet[0] - 3, bullet[1] - 3, 6, 6])
            pygame.draw.circle(dis, white, (bullet[0], bullet[1]), 3)
        for enemy in enemies:
            for part in enemy['body']:
                pygame.draw.rect(dis, enemy['color'], [part[0], part[1], ENEMY_SIZE, ENEMY_SIZE])
                pygame.draw.circle(dis, white, (part[0] + 3, part[1] + 3), 2)
                pygame.draw.circle(dis, white, (part[0] + 7, part[1] + 3), 2)

        snake_Head = [x1, y1]
        snake_List.append(snake_Head)
        if len(snake_List) > Length_of_snake:
            del snake_List[0]
        our_snake(snake_block, snake_List)
        Your_score(score)
        draw_achievements(score)

        hint = font_style.render("F — стрелять | Пробел — ускорение | P — пауза", True, text_color)
        dis.blit(hint, [10, dis_height - 30])

        pygame.display.update()

        # === Достижение "Мастер" ===
        if score >= 100 and not achievements["master"]:
            achievements["master"] = True
            achievement_popup = "Мастер"
            achievement_timer = ACHIEVEMENT_DURATION
            save_settings()

        clock.tick(current_speed)
# ✅ Окончание shooter_game_loop

def multiplayer_game_loop(speed, num_walls):
    global high_score, achievements

    # === Игроки ===
    player1 = {
        'x': dis_width // 3,
        'y': dis_height // 2,
        'x_change': snake_block,
        'y_change': 0,
        'direction': "RIGHT",
        'snake': [],
        'length': 1,
        'color': (0, 255, 0),
        'alive': True,
        'boost': False  # только для логики
    }

    player2 = {
        'x': 2 * dis_width // 3,
        'y': dis_height // 2,
        'x_change': -snake_block,
        'y_change': 0,
        'direction': "LEFT",
        'snake': [],
        'length': 1,
        'color': (255, 0, 255),
        'alive': True,
        'boost': False
    }

    game_over = False
    game_close = False
    paused = False
    walls = generate_walls(num_walls)
    foods = spawn_foods(num_food, walls)
    normal_speed = speed
    boost_speed = int(speed * 1.8)
    current_speed = normal_speed

    # === Основной цикл ===
    while not game_over:

        # === ЭКРАН СМЕРТИ ===
        while game_close:
            dis.fill(bg_game)
            if not player1['alive'] and not player2['alive']:
                message("💥 Ничья!", yellow)
            elif not player1['alive']:
                message("🏆 Победил Игрок 2 (WASD)!", text_color)
            elif not player2['alive']:
                message("🏆 Победил Игрок 1 (Стрелки)!", text_color)

            # Счёт
            score1 = player1['length'] - 1
            score2 = player2['length'] - 1
            score_text = score_font.render(f"Игрок 1: {score1} | Игрок 2: {score2}", True, text_color)
            dis.blit(score_text, [dis_width / 2 - score_text.get_width() // 2, dis_height / 2 + 50])

            # Подсказка
            restart = font_style.render("Q — в меню | C — сыграть ещё раз", True, text_color)
            dis.blit(restart, [dis_width / 2 - restart.get_width() // 2, dis_height / 2 + 100])

            pygame.display.update()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    save_settings()
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        total_score = max(score1, score2)
                        if total_score > high_score:
                            high_score = total_score
                        save_settings()
                        return
                    elif event.key == pygame.K_c:
                        multiplayer_game_loop(speed, num_walls)
                        return

        # === СОБЫТИЯ ===
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_over = True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = True

        if paused:
            overlay = pygame.Surface((dis_width, dis_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            dis.blit(overlay, (0, 0))
            title = menu_font.render("⏸️ ПАУЗА", True, text_color)
            dis.blit(title, [dis_width / 2 - title.get_width() // 2, dis_height / 2])
            pygame.display.update()

            paused_event = True
            while paused_event:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        save_settings()
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_p:
                        paused = False
                        paused_event = False
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        paused = False
                        paused_event = False
                clock.tick(10)
            continue

        # === УПРАВЛЕНИЕ и УСКОРЕНИЕ ===
        keys = pygame.key.get_pressed()
        p1_boost = False
        p2_boost = False

        # --- Игрок 1 (Стрелки + LSHIFT) ---
        if player1['alive']:
            if keys[pygame.K_LSHIFT]:
                p1_boost = True

            if keys[pygame.K_LEFT] and player1['direction'] != "RIGHT":
                player1['x_change'] = -snake_block
                player1['y_change'] = 0
                player1['direction'] = "LEFT"
            elif keys[pygame.K_RIGHT] and player1['direction'] != "LEFT":
                player1['x_change'] = snake_block
                player1['y_change'] = 0
                player1['direction'] = "RIGHT"
            elif keys[pygame.K_UP] and player1['direction'] != "DOWN":
                player1['x_change'] = 0
                player1['y_change'] = -snake_block
                player1['direction'] = "UP"
            elif keys[pygame.K_DOWN] and player1['direction'] != "UP":
                player1['x_change'] = 0
                player1['y_change'] = snake_block
                player1['direction'] = "DOWN"

        # --- Игрок 2 (WASD + Пробел) ---
        if player2['alive']:
            if keys[pygame.K_SPACE]:
                p2_boost = True

            if keys[pygame.K_a] and player2['direction'] != "RIGHT":
                player2['x_change'] = -snake_block
                player2['y_change'] = 0
                player2['direction'] = "LEFT"
            elif keys[pygame.K_d] and player2['direction'] != "LEFT":
                player2['x_change'] = snake_block
                player2['y_change'] = 0
                player2['direction'] = "RIGHT"
            elif keys[pygame.K_w] and player2['direction'] != "DOWN":
                player2['x_change'] = 0
                player2['y_change'] = -snake_block
                player2['direction'] = "UP"
            elif keys[pygame.K_s] and player2['direction'] != "UP":
                player2['x_change'] = 0
                player2['y_change'] = snake_block
                player2['direction'] = "DOWN"

        # === ДВИЖЕНИЕ ===
        if player1['alive']:
            player1['x'] += player1['x_change']
            player1['y'] += player1['y_change']
        if player2['alive']:
            player2['x'] += player2['x_change']
            player2['y'] += player2['y_change']

        # === ПРОВЕРКА ГРАНИЦ (Rect) ===
        if player1['alive']:
            head1 = pygame.Rect(player1['x'], player1['y'], snake_block, snake_block)
            if head1.left < 0 or head1.right > dis_width or head1.top < 0 or head1.bottom > dis_height:
                player1['alive'] = False
                play_sound(die_sound)

        if player2['alive']:
            head2 = pygame.Rect(player2['x'], player2['y'], snake_block, snake_block)
            if head2.left < 0 or head2.right > dis_width or head2.top < 0 or head2.bottom > dis_height:
                player2['alive'] = False
                play_sound(die_sound)

        # === САМОПЕРЕСЕЧЕНИЕ ===
        if player1['alive']:
            head1_pos = [player1['x'], player1['y']]
            for segment in player1['snake'][:-1]:
                if segment == head1_pos:
                    player1['alive'] = False
                    play_sound(die_sound)
            player1['snake'].append(head1_pos)
            if len(player1['snake']) > player1['length']:
                del player1['snake'][0]

        if player2['alive']:
            head2_pos = [player2['x'], player2['y']]
            for segment in player2['snake'][:-1]:
                if segment == head2_pos:
                    player2['alive'] = False
                    play_sound(die_sound)
            player2['snake'].append(head2_pos)
            if len(player2['snake']) > player2['length']:
                del player2['snake'][0]

        # === СТОЛКНОВЕНИЕ ГОЛОВ ===
        if player1['alive'] and player2['alive']:
            head1 = pygame.Rect(player1['x'], player1['y'], snake_block, snake_block)
            head2 = pygame.Rect(player2['x'], player2['y'], snake_block, snake_block)
            if head1.colliderect(head2):
                player1['alive'] = False
                player2['alive'] = False
                play_sound(die_sound)

        # === СТОЛКНОВЕНИЕ СО ЗМЕЙКОЙ ===
        if player1['alive']:
            head1 = pygame.Rect(player1['x'], player1['y'], snake_block, snake_block)
            for part in player2['snake']:
                part_rect = pygame.Rect(part[0], part[1], snake_block, snake_block)
                if head1.colliderect(part_rect):
                    player1['alive'] = False
                    play_sound(die_sound)

        if player2['alive']:
            head2 = pygame.Rect(player2['x'], player2['y'], snake_block, snake_block)
            for part in player1['snake']:
                part_rect = pygame.Rect(part[0], part[1], snake_block, snake_block)
                if head2.colliderect(part_rect):
                    player2['alive'] = False
                    play_sound(die_sound)

        # === СТОЛКНОВЕНИЕ СО СТЕНАМИ ===
        head1 = pygame.Rect(player1['x'], player1['y'], snake_block, snake_block) if player1['alive'] else None
        head2 = pygame.Rect(player2['x'], player2['y'], snake_block, snake_block) if player2['alive'] else None

        for wall in walls:
            wall_rect = pygame.Rect(wall[0], wall[1], wall[2], wall[3])
            if player1['alive'] and head1 and head1.colliderect(wall_rect):
                player1['alive'] = False
                play_sound(die_sound)
            if player2['alive'] and head2 and head2.colliderect(wall_rect):
                player2['alive'] = False
                play_sound(die_sound)

        # === ЕДА ===
        head1_pos = [player1['x'], player1['y']]
        head2_pos = [player2['x'], player2['y']]

        eaten = False
        for i, (foodx, foody, food_type) in enumerate(foods):
            food_rect = pygame.Rect(foodx, foody, snake_block, snake_block)
            if player1['alive'] and not eaten and food_rect.colliderect(head1):
                player1['length'] += food_type["effect"]
                foods[i] = spawn_foods(1, walls)[0]
                play_sound(eat_sound if food_type["effect"] > 0 else die_sound)
                eaten = True
            elif player2['alive'] and not eaten and food_rect.colliderect(head2):
                player2['length'] += food_type["effect"]
                foods[i] = spawn_foods(1, walls)[0]
                play_sound(eat_sound if food_type["effect"] > 0 else die_sound)
                eaten = True

        # === УСТАНОВКА СКОРОСТИ ===
        current_speed = normal_speed
        if (player1['alive'] and p1_boost) or (player2['alive'] and p2_boost):
            current_speed = boost_speed

        # === АКТИВАЦИЯ ЭКРАНА СМЕРТИ ===
        if not player1['alive'] or not player2['alive']:
            game_close = True

        # === ОТРИСОВКА ===
        dis.fill(bg_game)

        # Еда
        for food in foods:
            foodx, foody, food_type = food
            pygame.draw.rect(dis, food_type["color"], [foodx, foody, snake_block, snake_block])
            if food_type["color"] == (255, 215, 0):
                pygame.draw.circle(dis, yellow, (foodx + 5, foody + 5), 3)

        # Стены
        for wall in walls:
            pygame.draw.rect(dis, (0, 0, 0), wall)

        # Змейки
        if player1['alive']:
            for x in player1['snake']:
                pygame.draw.rect(dis, player1['color'], [x[0], x[1], snake_block, snake_block])
        if player2['alive']:
            for x in player2['snake']:
                pygame.draw.rect(dis, player2['color'], [x[0], x[1], snake_block, snake_block])

        # Счёт
        score1 = player1['length'] - 1
        score2 = player2['length'] - 1
        value1 = score_font.render(f"P1: {score1}", True, (0, 255, 0))
        value2 = score_font.render(f"P2: {score2}", True, (255, 0, 255))
        dis.blit(value1, [10, 10])
        dis.blit(value2, [200, 10])

        # Подсказка
        hint = font_style.render("P — пауза | Shift/Пробел — ускорение", True, text_color)
        dis.blit(hint, [dis_width - hint.get_width() - 10, dis_height - 30])

        pygame.display.update()
        clock.tick(current_speed)

# === ГЛАВНОЕ МЕНЮ ===
def main_menu():
    while True:
        dis.fill(bg_menu)
        title = menu_font.render("ЗМЕЙКА", True, text_color)
        dis.blit(title, [dis_width / 2 - title.get_width() / 2, dis_height / 4])

        button_width = 300
        button_height = 60

        # Позиции кнопок
        start_y = dis_height / 2
        multi_y = dis_height / 2 + 80
        settings_y = dis_height / 2 + 160
        help_y = dis_height / 2 + 240
        exit_y = dis_height / 2 + 320

        mx, my = pygame.mouse.get_pos()

        start_hover = pygame.Rect(dis_width/2 - button_width/2, start_y, button_width, button_height).collidepoint(mx, my)
        multi_hover = pygame.Rect(dis_width/2 - button_width/2, multi_y, button_width, button_height).collidepoint(mx, my)
        settings_hover = pygame.Rect(dis_width/2 - button_width/2, settings_y, button_width, button_height).collidepoint(mx, my)
        help_hover = pygame.Rect(dis_width/2 - button_width/2, help_y, button_width, button_height).collidepoint(mx, my)
        exit_hover = pygame.Rect(dis_width/2 - button_width/2, exit_y, button_width, button_height).collidepoint(mx, my)

        # Отрисовка кнопок
        draw_button("Начать игру", dis_width/2 - button_width/2, start_y, button_width, button_height, start_hover)
        draw_button("Мультиплеер", dis_width/2 - button_width/2, multi_y, button_width, button_height, multi_hover)
        draw_button("Настройки", dis_width/2 - button_width/2, settings_y, button_width, button_height, settings_hover)
        draw_button("Справка", dis_width/2 - button_width/2, help_y, button_width, button_height, help_hover)
        draw_button("Выход", dis_width/2 - button_width/2, exit_y, button_width, button_height, exit_hover)

        # Версия
        version = font_style.render("v2.0 • Автор: Трофим", True, text_color)
        dis.blit(version, [dis_width - version.get_width() - 20, dis_height - 30])

        pygame.display.update()

        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_settings()
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if start_hover:
                    speed = speed_menu()
                    difficulty = difficulty_menu()
                    num_walls = {'easy': 0, 'medium': 6, 'hard': 12, 'extreme': 20}[difficulty]
                    if game_mode == "shooter":
                        shooter_game_loop(speed, num_walls)
                    else:
                        gameLoop(speed, num_walls)
                elif multi_hover:
                    speed = speed_menu()
                    difficulty = difficulty_menu()
                    num_walls = {'easy': 0, 'medium': 6, 'hard': 12, 'extreme': 20}[difficulty]
                    multiplayer_game_loop(speed, num_walls)
                elif settings_hover:
                    settings_menu()
                elif help_hover:
                    help_menu()
                elif exit_hover:
                    save_settings()
                    pygame.quit()
                    sys.exit()
# === ЗАПУСК ИГРЫ ===
if __name__ == "__main__":
    main_menu()

 


