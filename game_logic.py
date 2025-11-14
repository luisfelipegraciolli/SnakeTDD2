import random
from collections import namedtuple
from enum import Enum


Point = namedtuple('Point', ['x', 'y'])

class Direction(Enum):
    RIGHT = 1
    LEFT = 2
    UP = 3
    DOWN = 4


class Snake:
    def __init__(self, start_pos: Point):
        self.body = [start_pos]
        self.direction = Direction.RIGHT
        self._grow_pending = False

    def get_head_position(self) -> Point:
        return self.body[0]

    def move_to(self, new_head_pos: Point):
        """Move a cabeça da cobra para a nova posição."""
        self.body.insert(0, new_head_pos)

        if self._grow_pending:
            # Cresceu: não remove a cauda e reseta o flag
            self._grow_pending = False
        else:
            # Não cresceu: remove a cauda
            self.body.pop()

    def grow(self):
        """Sinaliza para a cobra crescer no próximo movimento."""
        self._grow_pending = True

    def change_direction(self, new_direction: Direction):
        """Muda a direção, impedindo a inversão de 180 graus."""
        if (new_direction == Direction.RIGHT and self.direction != Direction.LEFT) or \
           (new_direction == Direction.LEFT and self.direction != Direction.RIGHT) or \
           (new_direction == Direction.UP and self.direction != Direction.DOWN) or \
           (new_direction == Direction.DOWN and self.direction != Direction.UP):
            self.direction = new_direction

    def check_self_collision(self, next_head: Point) -> bool:
        """Verifica se a 'next_head' colidirá com o corpo atual."""
        return next_head in self.body[0:]


class Food:
    """Classe simples para armazenar a posição da comida."""
    def __init__(self, position: Point):
        self.position = position


class Game:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height

        start_pos = Point((self.width // 2) - 1, (self.height // 2) - 1)
        self.snake = Snake(start_pos)

        self.food_list = []
        self.score = 0
        self.game_over = False

        self._ensure_correct_fruit_count()

    def _get_target_fruit_count(self) -> int:

        length = len(self.snake.body)
        if length < 10:
            return 1
        
        return (length // 10) + 1

    def _spawn_food(self):

        snake_positions = set(self.snake.body)
        food_positions = {food.position for food in self.food_list}
        
        while True:
            x = random.randint(0, self.width - 1)
            y = random.randint(0, self.height - 1)
            new_pos = Point(x, y)
            
            
            if new_pos not in snake_positions and new_pos not in food_positions:
                self.food_list.append(Food(new_pos))
                break

    def _ensure_correct_fruit_count(self):
        
        target_count = self._get_target_fruit_count()
        while len(self.food_list) < target_count:
            self._spawn_food()

    def _calculate_next_head(self) -> Point:
        
        head = self.snake.get_head_position()
        direction = self.snake.direction
        x, y = head.x, head.y

        if direction == Direction.RIGHT:
            x += 1
        elif direction == Direction.LEFT:
            x -= 1
        elif direction == Direction.DOWN:
            y += 1
        elif direction == Direction.UP:
            y -= 1

        x = x % self.width
        y = y % self.height
        
        return Point(x, y)

    def update(self):

        if self.game_over:
            return

        next_head = self._calculate_next_head()


        if next_head in self.snake.body[1:]:
            self.game_over = True
            return

        
        eaten_food = None
        for food in self.food_list:
            if next_head == food.position:
                eaten_food = food
                self.score += 1
                self.snake.grow() 
                break
        
        if eaten_food:
            self.food_list.remove(eaten_food)

       
        self.snake.move_to(next_head)

        
        self._ensure_correct_fruit_count()