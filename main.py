import time
import random
from pimoroni_bus import SPIBus # type: ignore
from picographics import PicoGraphics, DISPLAY_PICO_DISPLAY_2, PEN_RGB332 # type: ignore
from machine import Pin, ADC, Timer

# ==========================
# DISPLAY
# ==========================
spibus = SPIBus(cs=17, dc=4, sck=18, mosi=19, bl=9)
display = PicoGraphics(display=DISPLAY_PICO_DISPLAY_2, bus=spibus, pen_type=PEN_RGB332, rotate=0)
display.set_backlight(1.0)
WIDTH, HEIGHT = display.get_bounds()

# cores otimizadas para IPS RGB (vivas e contrastantes)
BG = display.create_pen(10,10,30)          # fundo escuro
SNAKE_COLOR = display.create_pen(0,255,128)  # verde vivo
FOOD_COLOR = display.create_pen(255,50,50)   # vermelho chamativo
OBSTACLE_COLOR = display.create_pen(255,165,0) # laranja vibrante
TEXT_COLOR = display.create_pen(255,255,255)  # branco puro
BORDER_COLOR = display.create_pen(0,0,0)      # contorno escuro

# ==========================
# JOYSTICK
# ==========================
adc_x = ADC(Pin(27))
adc_y = ADC(Pin(26))
THRESH_LOW = 1500
THRESH_HIGH = 2500

def read_joystick():
    x = adc_x.read_u16() >> 4
    y = adc_y.read_u16() >> 4
    if x < THRESH_LOW: return "LEFT"
    elif x > THRESH_HIGH: return "RIGHT"
    elif y > THRESH_HIGH: return "UP"
    elif y < THRESH_LOW: return "DOWN"
    return None

# ==========================
# JOGO
# ==========================
CELL_SIZE = 12  # aumentei para melhor visualização
GRID_WIDTH = WIDTH // CELL_SIZE
GRID_HEIGHT = HEIGHT // CELL_SIZE

snake = [(5,5),(4,5),(3,5)]
direction = "RIGHT"
next_direction = "RIGHT"
food = (random.randint(0, GRID_WIDTH-1), random.randint(0, GRID_HEIGHT-1))
score = 0
obstacles = []
rankings = []

# ==========================
# FUNÇÕES AUXILIARES
# ==========================
def draw_cell(x, y, pen, border=False):
    display.set_pen(pen)
    display.rectangle(x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE)
    if border:
        display.set_pen(BORDER_COLOR)
        display.rectangle(x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, 1)  # topo
        display.rectangle(x*CELL_SIZE, y*CELL_SIZE, 1, CELL_SIZE)  # esquerda
        display.rectangle(x*CELL_SIZE, y*CELL_SIZE+CELL_SIZE-1, CELL_SIZE, 1)  # baixo
        display.rectangle(x*CELL_SIZE+CELL_SIZE-1, y*CELL_SIZE, 1, CELL_SIZE)  # direita

def draw_snake():
    for x,y in snake:
        draw_cell(x,y,SNAKE_COLOR,border=True)

def draw_food():
    draw_cell(food[0], food[1], FOOD_COLOR,border=True)

def draw_obstacles():
    for x,y in obstacles:
        draw_cell(x,y,OBSTACLE_COLOR,border=True)

def draw_score():
    display.set_pen(TEXT_COLOR)
    display.text(f"Score: {score}", 5, 5, WIDTH//2)

def reset_game():
    global snake, direction, next_direction, food, score, obstacles
    snake = [(5,5),(4,5),(3,5)]
    direction = "RIGHT"
    next_direction = "RIGHT"
    food = (random.randint(0, GRID_WIDTH-1), random.randint(0, GRID_HEIGHT-1))
    score = 0
    obstacles = []
    display.set_pen(BG)
    display.clear()

def update_obstacles():
    global obstacles
    if score > 0 and score % 5 == 0 and len(obstacles) < (score // 5):
        while True:
            ox = random.randint(0, GRID_WIDTH-1)
            oy = random.randint(0, GRID_HEIGHT-1)
            if (ox,oy) not in snake and (ox,oy) != food:
                obstacles.append((ox,oy))
                break

def check_collision(pos):
    return pos in snake or pos in obstacles

def add_to_rankings(score):
    rankings.append(score)
    rankings.sort(reverse=True)
    if len(rankings) > 5: rankings.pop()

def display_rankings():
    display.set_pen(BG)
    display.clear()
    display.set_pen(TEXT_COLOR)
    display.text("RANKINGS", WIDTH//4, 10, WIDTH//2)
    for i, s in enumerate(rankings):
        display.text(f"{i+1}. {s}", WIDTH//4, 30 + i*20, WIDTH//2)
    display.update()
    time.sleep(3)

# ==========================
# INTERRUPÇÃO PARA MOVIMENTO
# ==========================
def game_tick(timer):
    global snake, direction, next_direction, food, score

    direction = next_direction
    head_x, head_y = snake[0]

    # wrap-around
    if direction=="UP": head_y = (head_y - 1) % GRID_HEIGHT
    elif direction=="DOWN": head_y = (head_y + 1) % GRID_HEIGHT
    elif direction=="LEFT": head_x = (head_x - 1) % GRID_WIDTH
    elif direction=="RIGHT": head_x = (head_x + 1) % GRID_WIDTH

    new_head = (head_x, head_y)

    if check_collision(new_head):
        add_to_rankings(score)
        display_rankings()
        reset_game()
        return

    snake.insert(0,new_head)

    if new_head == food:
        score += 1
        food = (random.randint(0, GRID_WIDTH-1), random.randint(0, GRID_HEIGHT-1))
        update_obstacles()
    else:
        tail = snake.pop()
        draw_cell(tail[0],tail[1],BG)

    draw_snake()
    draw_food()
    draw_obstacles()
    draw_score()
    display.update()

# ==========================
# CONFIGURA TIMER
# ==========================
tick_timer = Timer() # type: ignore
tick_timer.init(freq=5, mode=Timer.PERIODIC, callback=game_tick)

# ==========================
# LOOP PRINCIPAL (joystick)
# ==========================
while True:
    dir_input = read_joystick()
    if dir_input:
        if direction == "UP" and dir_input != "DOWN": next_direction = dir_input
        elif direction == "DOWN" and dir_input != "UP": next_direction = dir_input
        elif direction == "LEFT" and dir_input != "RIGHT": next_direction = dir_input
        elif direction == "RIGHT" and dir_input != "LEFT": next_direction = dir_input
    time.sleep(0.01)
