import os
import pygame
import sys
from typing import Optional, Dict, Any
from game_logic import Game, Direction, Point

GRID_SIZE = 20
CELL_SIZE = 25
SCREEN_WIDTH = GRID_SIZE * CELL_SIZE
SCREEN_HEIGHT = GRID_SIZE * CELL_SIZE

COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_GREEN = (0, 150, 0)
COLOR_GREEN_HEAD = (0, 220, 0)
COLOR_RED = (200, 0, 0)
COLOR_GREY = (30, 30, 30)

ASSETS_DIR = os.path.join(os.path.dirname(__file__), 'Graphics')


def load_image(name: str, size: int) -> Optional[pygame.Surface]:
    path = os.path.join(ASSETS_DIR, name)
    try:
        img = pygame.image.load(path)
        img = img.convert_alpha()
        img = pygame.transform.smoothscale(img, (size, size))
        return img
    except Exception:
        return None

ASSETS: Dict[str, Any] = {
    'background': None,
    'head_up': None,
    'head_down': None,
    'head_left': None,
    'head_right': None,
    'tail_up': None,
    'tail_down': None,
    'tail_left': None,
    'tail_right': None,
    'body_vertical': None,
    'body_horizontal': None,
    'body_topleft': None,
    'body_topright': None,
    'body_bottomleft': None,
    'body_bottomright': None,
    'food': None,
}

def draw_grid(screen):
    for x in range(0, SCREEN_WIDTH, CELL_SIZE):
        pygame.draw.line(screen, COLOR_GREY, (x, 0), (x, SCREEN_HEIGHT))
    for y in range(0, SCREEN_HEIGHT, CELL_SIZE):
        pygame.draw.line(screen, COLOR_GREY, (0, y), (SCREEN_WIDTH, y))

def to_pixel_rect(pos: Point) -> pygame.Rect:
    return pygame.Rect(pos.x * CELL_SIZE, pos.y * CELL_SIZE, CELL_SIZE, CELL_SIZE)

def draw_snake(screen, snake_body: list[Point], direction: Optional[Direction] = None):
    if not snake_body:
        return
    head = snake_body[0]

    head_rect = to_pixel_rect(head)
    head_img = None
    if direction == Direction.UP:
        head_img = ASSETS.get('head_up')
    elif direction == Direction.DOWN:
        head_img = ASSETS.get('head_down')
    elif direction == Direction.LEFT:
        head_img = ASSETS.get('head_left')
    else:
        head_img = ASSETS.get('head_right')

    if head_img:
        screen.blit(head_img, head_rect.topleft)
    else:
        pygame.draw.rect(screen, COLOR_GREEN_HEAD, head_rect)
    for i in range(1, len(snake_body) - 1):
        prev_seg = snake_body[i - 1]
        seg = snake_body[i]
        next_seg = snake_body[i + 1]
        seg_rect = to_pixel_rect(seg)

        v_prev = (prev_seg.x - seg.x, prev_seg.y - seg.y)
        v_next = (next_seg.x - seg.x, next_seg.y - seg.y)

    
        if v_prev[0] == 0 and v_next[0] == 0:
            body_img = ASSETS.get('body_vertical')
        # If straight horizontal
        elif v_prev[1] == 0 and v_next[1] == 0:
            body_img = ASSETS.get('body_horizontal')
        else:
            # Corner: create a set of the two vectors (order-independent)
            s = {v_prev, v_next}
            if s == {(0, -1), (-1, 0)}:
                body_img = ASSETS.get('body_topleft')
            elif s == {(0, -1), (1, 0)}:
                body_img = ASSETS.get('body_topright')
            elif s == {(0, 1), (-1, 0)}:
                body_img = ASSETS.get('body_bottomleft')
            elif s == {(0, 1), (1, 0)}:
                body_img = ASSETS.get('body_bottomright')
            else:
                body_img = ASSETS.get('body_horizontal')

        if body_img:
            screen.blit(body_img, seg_rect.topleft)
        else:
            pygame.draw.rect(screen, COLOR_GREEN, seg_rect)

    if len(snake_body) >= 2:
        tail = snake_body[-1]
        before_tail = snake_body[-2]
        tail_rect = to_pixel_rect(tail)
        v = (tail.x - before_tail.x, tail.y - before_tail.y)
        tail_img = None
        if v == (0, -1):
            tail_img = ASSETS.get('tail_up')
        elif v == (0, 1):
            tail_img = ASSETS.get('tail_down')
        elif v == (-1, 0):
            tail_img = ASSETS.get('tail_left')
        elif v == (1, 0):
            tail_img = ASSETS.get('tail_right')

        if tail_img:
            screen.blit(tail_img, tail_rect.topleft)
        else:
            pygame.draw.rect(screen, COLOR_GREEN, tail_rect)

def draw_food(screen, food_list: list):
    for food in food_list:
        rect = to_pixel_rect(food.position)
        if ASSETS.get('food'):
            screen.blit(ASSETS['food'], rect.topleft)
        else:
            pygame.draw.rect(screen, COLOR_RED, rect)

def draw_score(screen, score: int):
    font = pygame.font.SysFont('Arial', 24)
    text = font.render(f'Score: {score}', True, COLOR_WHITE)
    screen.blit(text, (10, 10))

def draw_game_over(screen):
    font = pygame.font.SysFont('Arial', 40, bold=True)
    text = font.render('GAME OVER', True, COLOR_WHITE)
    text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
    screen.blit(text, text_rect)
    
    font_small = pygame.font.SysFont('Arial', 20)
    text_restart = font_small.render('Pressione R para reiniciar', True, COLOR_WHITE)
    text_restart_rect = text_restart.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40))
    screen.blit(text_restart, text_restart_rect)


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(f'Snake TDD - Score: 0')
    clock = pygame.time.Clock()

    game = Game(width=GRID_SIZE, height=GRID_SIZE)
    try:
        bg_path = os.path.join(ASSETS_DIR, 'background.png')
        bg_img = pygame.image.load(bg_path)
        bg_img = bg_img.convert_alpha()
        ASSETS['background'] = pygame.transform.smoothscale(bg_img, (SCREEN_WIDTH, SCREEN_HEIGHT))
    except Exception:
        ASSETS['background'] = None

    ASSETS['head_up'] = load_image('head_up.png', CELL_SIZE)
    ASSETS['head_down'] = load_image('head_down.png', CELL_SIZE)
    ASSETS['head_left'] = load_image('head_left.png', CELL_SIZE)
    ASSETS['head_right'] = load_image('head_right.png', CELL_SIZE)

    ASSETS['tail_up'] = load_image('tail_up.png', CELL_SIZE)
    ASSETS['tail_down'] = load_image('tail_down.png', CELL_SIZE)
    ASSETS['tail_left'] = load_image('tail_left.png', CELL_SIZE)
    ASSETS['tail_right'] = load_image('tail_right.png', CELL_SIZE)

    ASSETS['body_vertical'] = load_image('body_vertical.png', CELL_SIZE)
    ASSETS['body_horizontal'] = load_image('body_horizontal.png', CELL_SIZE)
    ASSETS['body_topleft'] = load_image('body_topleft.png', CELL_SIZE)
    ASSETS['body_topright'] = load_image('body_topright.png', CELL_SIZE)
    ASSETS['body_bottomleft'] = load_image('body_bottomleft.png', CELL_SIZE)
    ASSETS['body_bottomright'] = load_image('body_bottomright.png', CELL_SIZE)

    ASSETS['food'] = load_image('apple.png', CELL_SIZE)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    game.snake.change_direction(Direction.UP)
                elif event.key == pygame.K_DOWN:
                    game.snake.change_direction(Direction.DOWN)
                elif event.key == pygame.K_LEFT:
                    game.snake.change_direction(Direction.LEFT)
                elif event.key == pygame.K_RIGHT:
                    game.snake.change_direction(Direction.RIGHT)

                if event.key == pygame.K_r and game.game_over:
                    game = Game(width=GRID_SIZE, height=GRID_SIZE)

        if not game.game_over:
            game.update()

        bg = ASSETS.get('background')
        if bg:
            screen.blit(bg, (0, 0))
        else:
            screen.fill(COLOR_BLACK)
            draw_grid(screen)
        draw_snake(screen, game.snake.body, game.snake.direction)
        draw_food(screen, game.food_list)
        draw_score(screen, game.score)
        
        pygame.display.set_caption(f'Snake TDD - Score: {game.score}')

        if game.game_over:
            draw_game_over(screen)

        pygame.display.flip()

        clock.tick(10 + (game.score // 5))

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()