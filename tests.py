import pytest
from unittest.mock import patch 
from game_logic import Game, Snake, Point, Direction, Food


@pytest.fixture
def default_snake():
    return Snake(start_pos=Point(5, 5))

@pytest.fixture
def game_20x20():
    with patch('random.randint', side_effect=[10, 10]):
        return Game(width=20, height=20)



def test_snake_initialization_and_move(default_snake):
    """Testa se a cobra começa no lugar certo e se move."""
    snake = default_snake
    assert snake.get_head_position() == Point(5, 5)
    assert snake.direction == Direction.RIGHT # Direção inicial padrão
    
    snake.move_to(Point(6, 5))
    assert snake.get_head_position() == Point(6, 5)
    assert len(snake.body) == 1

def test_snake_grow(default_snake):

    snake = default_snake
    snake.grow()
    
    
    assert snake._grow_pending is True
    
    
    snake.move_to(Point(6, 5))
    
    assert len(snake.body) == 2
    assert snake.body[0] == Point(6, 5)
    assert snake.body[1] == Point(5, 5)
    assert snake._grow_pending is False 

def test_snake_self_collision_check(default_snake):

    snake = default_snake
    
    snake.body = [Point(5, 5), Point(6, 5), Point(6, 6), Point(5, 6)]
    
    
    assert snake.check_self_collision(Point(4, 5)) is False
    
    

    assert snake.check_self_collision(Point(5, 6)) is True



def test_game_snake_wraps_around_screen(game_20x20):
    
    game = game_20x20 

    # 1. Borda Direita -> Esquerda
    game.snake.body = [Point(19, 5)] 
    game.snake.direction = Direction.RIGHT
    next_head = game._calculate_next_head()
    assert next_head == Point(0, 5)

    # 2. Borda Esquerda -> Direita
    game.snake.body = [Point(0, 5)] # Cabeça na borda esquerda
    game.snake.direction = Direction.LEFT
    next_head = game._calculate_next_head()
    assert next_head == Point(19, 5)

    # 3. Borda Inferior -> Superior
    game.snake.body = [Point(5, 19)] # Cabeça na borda inferior
    game.snake.direction = Direction.DOWN
    next_head = game._calculate_next_head()
    assert next_head == Point(5, 0)

    # 4. Borda Superior -> Inferior
    game.snake.body = [Point(5, 0)] # Cabeça na borda superior
    game.snake.direction = Direction.UP
    next_head = game._calculate_next_head()
    assert next_head == Point(5, 19)

def test_game_over_on_self_collision(game_20x20):
    game = game_20x20
    game.snake.body = [Point(5, 5), Point(6, 5), Point(6, 6), Point(5, 6)]
    game.snake.direction = Direction.DOWN
    
    game.update() # A atualização deve detectar a colisão
    
    assert game.game_over is True

def test_snake_eats_fruit_and_grows(game_20x20):
    game = game_20x20
    game.snake.body = [Point(5, 5)]
    game.snake.direction = Direction.RIGHT
    
    # Força a comida a estar na frente da cobra
    game.food_list = [Food(Point(6, 5))]
    
    initial_score = game.score
    

    with patch.object(game, '_ensure_correct_fruit_count'): 
        game.update()
    
    assert game.score == initial_score + 1
    
    assert len(game.snake.body) == 2
    assert game.snake.body[0] == Point(6, 5)
    assert game.snake.body[1] == Point(5, 5)
    assert len(game.food_list) == 0 # A fruta foi comida
    assert game.game_over is False

def test_target_fruit_count_scales_with_snake_size(game_20x20):

    game = game_20x20

    # Tamanho < 10 (ex: 9) -> 1 fruta
    game.snake.body = [Point(i, 0) for i in range(9)] # Tamanho 9
    assert game._get_target_fruit_count() == 1

    # Tamanho 10-19 (ex: 10) -> 2 frutas
    game.snake.body = [Point(i, 0) for i in range(10)] # Tamanho 10
    assert game._get_target_fruit_count() == 2
    
    # Tamanho 10-19 (ex: 19) -> 2 frutas
    game.snake.body = [Point(i, 0) for i in range(19)] # Tamanho 19
    assert game._get_target_fruit_count() == 2

    # Tamanho 20-29 (ex: 20) -> 3 frutas
    game.snake.body = [Point(i, 0) for i in range(20)] # Tamanho 20
    assert game._get_target_fruit_count() == 3

def test_game_spawns_correct_number_of_fruits(game_20x20, mocker):
    game = game_20x20
    
    
    game.snake.body = [Point(i, 0) for i in range(20)]
    game.food_list = [] # Começa sem frutas

    call_count = [0]
    def mock_spawn_food_impl():
        call_count[0] += 1
        game.food_list.append(Food(Point(19, 19 - call_count[0])))
    
    mock_spawn = mocker.patch.object(game, '_spawn_food', side_effect=mock_spawn_food_impl)
    
    # 
    game._ensure_correct_fruit_count()
    
    # Deve ter chamado a função 3 vezes para chegar à meta
    assert mock_spawn.call_count == 3

