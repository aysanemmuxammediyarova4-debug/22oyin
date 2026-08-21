import pygame
import random
import sys

pygame.init()

# Ekran o'lchamlari va sozlamalar
COLUMNS, ROWS = 10, 20
CELL_SIZE = 30
WIDTH, HEIGHT = COLUMNS * CELL_SIZE + 150, ROWS * CELL_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tetris")

# Ranglar
BLACK = (20, 20, 30)
GRAY = (50, 50, 60)
WHITE = (255, 255, 255)
RED = (231, 76, 60)

SHAPE_COLORS = [
    (46, 204, 113), (52, 152, 219), (155, 89, 182),
    (241, 196, 15), (230, 126, 34), (26, 188, 156), (231, 76, 60)
]

# Tetris shakllari
SHAPES = [
    [[1, 1, 1, 1]], # I
    [[1, 1], [1, 1]], # O
    [[0, 1, 0], [1, 1, 1]], # T
    [[1, 0, 0], [1, 1, 1]], # L
    [[0, 0, 1], [1, 1, 1]], # J
    [[0, 1, 1], [1, 1, 0]], # S
    [[1, 1, 0], [0, 1, 1]]  # Z
]

clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 22, bold=True)

class Piece:
    def __init__(self):
        self.shape = random.choice(SHAPES)
        self.color = random.choice(SHAPE_COLORS)
        self.x = COLUMNS // 2 - len(self.shape[0]) // 2
        self.y = 0

    def rotate(self):
        self.shape = [list(r) for r in zip(*self.shape[::-1])]

def create_grid(locked_pos={}):
    grid = [[BLACK for _ in range(COLUMNS)] for _ in range(ROWS)]
    for (x, y), color in locked_pos.items():
        if y >= 0:
            grid[y][x] = color
    return grid

def valid_space(piece, grid):
    accepted_pos = [(c, r) for r in range(ROWS) for c in range(COLUMNS) if grid[r][c] == BLACK]
    formatted = []
    for r, row in enumerate(piece.shape):
        for c, val in enumerate(row):
            if val == 1:
                formatted.append((piece.x + c, piece.y + r))
    for pos in formatted:
        if pos not in accepted_pos:
            if pos[1] >= 0:
                return False
    return True

def clear_rows(grid, locked):
    inc = 0
    for r in range(ROWS - 1, -1, -1):
        if BLACK not in grid[r]:
            inc += 1
            for c in range(COLUMNS):
                del locked[(c, r)]
            for (x, y) in sorted(list(locked.keys()), key=lambda k: k[1])[::-1]:
                if y < r:
                    locked[(x, y + 1)] = locked.pop((x, y))
    return inc

locked_pos = {}
current_piece = Piece()
fall_time = 0
fall_speed = 0.4
score = 0
game_over = False

while True:
    grid = create_grid(locked_pos)
    fall_time += clock.get_rawtime()
    clock.tick()

    if fall_time / 1000 >= fall_speed and not game_over:
        fall_time = 0
        current_piece.y += 1
        if not valid_space(current_piece, grid) and current_piece.y > 0:
            current_piece.y -= 1
            for r, row in enumerate(current_piece.shape):
                for c, val in enumerate(row):
                    if val == 1:
                        locked_pos[(current_piece.x + c, current_piece.y + r)] = current_piece.color
            current_piece = Piece()
            score += clear_rows(grid, locked_pos) * 10
            if not valid_space(current_piece, grid):
                game_over = True

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN and not game_over:
            if event.key == pygame.K_LEFT:
                current_piece.x -= 1
                if not valid_space(current_piece, grid):
                    current_piece.x += 1
            elif event.key == pygame.K_RIGHT:
                current_piece.x += 1
                if not valid_space(current_piece, grid):
                    current_piece.x -= 1
            elif event.key == pygame.K_DOWN:
                current_piece.y += 1
                if not valid_space(current_piece, grid):
                    current_piece.y -= 1
            elif event.key == pygame.K_UP:
                current_piece.rotate()
                if not valid_space(current_piece, grid):
                    for _ in range(3): current_piece.rotate()

        if event.type == pygame.KEYDOWN and game_over and event.key == pygame.K_r:
            locked_pos.clear()
            score = 0
            game_over = False
            current_piece = Piece()

    # Shaklni gridga qo'shib chizish
    if not game_over:
        for r, row in enumerate(current_piece.shape):
            for c, val in enumerate(row):
                if val == 1 and current_piece.y + r >= 0:
                    grid[current_piece.y + r][current_piece.x + c] = current_piece.color

    screen.fill(BLACK)

    # Doska
    for r in range(ROWS):
        for c in range(COLUMNS):
            pygame.draw.rect(screen, grid[r][c], (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE))
            pygame.draw.rect(screen, GRAY, (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)

    # Panel
    score_text = font.render(f"Ochko: {score}", True, WHITE)
    screen.blit(score_text, (COLUMNS * CELL_SIZE + 10, 20))

    if game_over:
        msg = font.render("O'YIN TUGADI!", True, RED)
        restart = font.render("Qayta: 'R'", True, WHITE)
        screen.blit(msg, (COLUMNS * CELL_SIZE + 10, 100))
        screen.blit(restart, (COLUMNS * CELL_SIZE + 10, 130))

    pygame.display.flip()