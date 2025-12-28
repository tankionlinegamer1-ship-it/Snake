import pygame
import sys
import time
from collections import deque
import heapq

# Initialize pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 1000, 800
GRID_SIZE = 20
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE
FPS = 60

# Colors
BACKGROUND = (0, 0, 0)
GRID_COLOR = (40, 50, 70)
SNAKE_HEAD = (0, 200, 100)
SNAKE_BODY = (0, 150, 80)
FOOD_COLOR = (220, 60, 60)
OBSTACLE_COLOR = (100, 100, 120)
VISITED_COLOR = (30, 80, 150)
FRONTIER_COLOR = (80, 150, 220)
PATH_COLOR = (255, 215, 0)
TEXT_COLOR = ( 255 , 255, 255)
UI_BG = (0, 0, 0)
BUTTON_COLOR = (50, 120, 180)
BUTTON_HOVER = (70, 160, 220)
TEXT_COLOR2 = (255 , 0 , 0)
TEXT_COLOR3 = (0 , 255 , 255)

# Directions
DIRECTIONS = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # right, down, left, up

class SnakeGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("BFS Algorithm - Snake Pathfinding")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('Arial', 18)
        self.title_font = pygame.font.SysFont('Arial', 32, bold=True)
        
        # Game state
        self.reset_game()
        
        # UI buttons
        self.buttons = {
            'start': pygame.Rect(WIDTH - 150, 40, 70, 40),
            'reset': pygame.Rect(WIDTH - 150, 90, 70, 40),
            'step': pygame.Rect(WIDTH - 150, 140, 70, 40)
        }
        
        # Algorithm state
        self.is_running = False
        self.step_by_step = False
        self.path_found = False
        self.path = []
        
    def reset_game(self):
        # Initialize snake (head only for simplicity)
        self.snake = [(GRID_WIDTH // 4, GRID_HEIGHT // 2)]
        
        # Initialize food at random position
        self.food = self.generate_food()
        
        # Initialize obstacles
        self.obstacles = self.generate_obstacles()
        
        # BFS data structures
        self.queue = deque([self.snake[0]])
        self.visited = {self.snake[0]}
        self.parent = {self.snake[0]: None}
        self.frontier = [self.snake[0]]
        
        # Reset algorithm state
        self.is_running = False
        self.step_by_step = False
        self.path_found = False
        self.path = []
        self.steps = 0
        
    def generate_food(self):
        """Generate food at a random position not occupied by snake"""
        while True:
            food_pos = (pygame.time.get_ticks() % (GRID_WIDTH - 13) + 1, 
                       pygame.time.get_ticks() % (GRID_HEIGHT - 13) + 1)
            if food_pos not in self.snake:
                return food_pos
    
    def generate_obstacles(self):
        """Generate random obstacles"""
        obstacles = set()
        num_obstacles = (GRID_WIDTH * GRID_HEIGHT) // 6       
        for _ in range(num_obstacles):
            while True:
                obstacle = (pygame.time.get_ticks() % GRID_WIDTH, 
                           (pygame.time.get_ticks() * 7) % GRID_HEIGHT)
                # Don't place obstacles on snake or food
                if (obstacle not in self.snake and 
                    obstacle != self.food and 
                    obstacle not in obstacles):
                    obstacles.add(obstacle)
                    break
                    
        return obstacles
    
    def is_valid_move(self, pos):
        """Check if a move is valid (within bounds and not hitting obstacles)"""
        x, y = pos
        return (0 <= x < GRID_WIDTH and 
                0 <= y < GRID_HEIGHT and 
                pos not in self.obstacles)
    
    def bfs_step(self):
        """Perform one step of BFS algorithm"""
        if not self.queue or self.path_found:
            return
            
        current = self.queue.popleft()
        self.frontier.remove(current)
        
        # Check if we found the food
        if current == self.food:
            self.path_found = True
            # Reconstruct path
            self.path = []
            node = current
            while node is not None:
                self.path.append(node)
                node = self.parent[node]
            self.path.reverse()
            return
        
        # Explore neighbors
        for dx, dy in DIRECTIONS:
            neighbor = (current[0] + dx, current[1] + dy)
            
            if (self.is_valid_move(neighbor) and 
                neighbor not in self.visited):
                
                self.visited.add(neighbor)
                self.queue.append(neighbor)
                self.frontier.append(neighbor)
                self.parent[neighbor] = current
                
        self.steps += 1
    
    def run_bfs(self):
        """Run BFS algorithm to completion"""
        while self.queue and not self.path_found:
            self.bfs_step()
            # Draw intermediate state
            self.draw()
            pygame.display.flip()
            if self.step_by_step:
                time.sleep(0.2)
            else:
                time.sleep(0.05)
    
    def draw_grid(self):
        """Draw the grid lines"""
        for x in range(0, WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, GRID_COLOR, (x, 0), (x, HEIGHT), 1)
        for y in range(0, HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, GRID_COLOR, (0, y), (WIDTH, y), 1)
    
    def draw_cell(self, pos, color, border=0):
        """Draw a cell at grid position"""
        x, y = pos
        rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(self.screen, color, rect, border)
    
    def draw_ui(self):
        """Draw UI elements"""
        # Draw UI background
        ui_rect = pygame.Rect(WIDTH - 200, 0, 200, HEIGHT)
        pygame.draw.rect(self.screen, UI_BG, ui_rect)
        
        # Draw title
        title = self.title_font.render("BFS SNAKE", True, TEXT_COLOR2)
        self.screen.blit(title, (WIDTH - 190, 2))
        
        # Draw algorithm info
        info_lines = [
            f"Steps: {self.steps}",
            f"Visited: {len(self.visited)}",
            f"Frontier: {len(self.queue)}",
            f"Path found: {self.path_found}",
            "",
            "BFS Algorithm:",
            "1. Start at snake head",
            "2. Explore neighbors",
            "3. Mark visited cells",
            "4. Find shortest path",
            "5. Avoid obstacles"
        ]
        
        for i, line in enumerate(info_lines):
            text = self.font.render(line, True, TEXT_COLOR3)
            self.screen.blit(text, (WIDTH - 190, 180 + i * 25))
        
        # Draw buttons
        for button_name, button_rect in self.buttons.items():
            mouse_pos = pygame.mouse.get_pos()
            hover = button_rect.collidepoint(mouse_pos)
            
            color = BUTTON_HOVER if hover else BUTTON_COLOR
            pygame.draw.rect(self.screen, color, button_rect, border_radius=5)
            pygame.draw.rect(self.screen, (255, 255, 255), button_rect, 2, border_radius=5)
            
            # Button text
            text = self.font.render(button_name.capitalize(), True, (255, 255, 255))
            text_rect = text.get_rect(center=button_rect.center)
            self.screen.blit(text, text_rect)
    
    def draw(self):
        """Draw the entire game state"""
        self.screen.fill(BACKGROUND)
        
        # Draw visited cells
        for cell in self.visited:
            self.draw_cell(cell, VISITED_COLOR)
        
        # Draw frontier cells
        for cell in self.frontier:
            self.draw_cell(cell, FRONTIER_COLOR)
        
        # Draw obstacles
        for obstacle in self.obstacles:
            self.draw_cell(obstacle, OBSTACLE_COLOR)
        
        # Draw path
        if self.path_found:
            for cell in self.path:
                self.draw_cell(cell, PATH_COLOR)
        
        # Draw snake
        for i, cell in enumerate(self.snake):
            color = SNAKE_HEAD if i == 0 else SNAKE_BODY
            self.draw_cell(cell, color)
            pygame.draw.rect(self.screen, (0, 0, 0), 
                            (cell[0] * GRID_SIZE, cell[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE), 1)
        
        # Draw food
        self.draw_cell(self.food, FOOD_COLOR)
        # Draw food as an apple-like shape
        food_rect = pygame.Rect(
            self.food[0] * GRID_SIZE + GRID_SIZE // 4,
            self.food[1] * GRID_SIZE + GRID_SIZE // 4,
            GRID_SIZE // 2,
            GRID_SIZE // 2
        )
        pygame.draw.rect(self.screen, (150, 30, 30), food_rect, border_radius=3)
        
        # Draw grid lines
        self.draw_grid()
        
        # Draw UI
        self.draw_ui()
        
        # Draw algorithm status
        status_text = "BFS Running..." if self.is_running else "BFS Paused"
        status_color = (100, 255, 100) if self.is_running else (255, 100, 100)
        status = self.font.render(status_text, True, status_color)
        self.screen.blit(status, (10, 10))
        
        # Draw instructions
        instructions = [
            "Snake Probem",
            "    BY      ",
            "Pyae Sone Thet Khaing",
            " ",
            "Green: Snake head",
            "Red: Food",
            "Gray: Obstacles",
            "Blue: Visited cells",
            "Light Blue: Frontier cells",
            "Yellow: Shortest path (if found)"
        ]
        
        for i, instruction in enumerate(instructions):
            text = self.font.render(instruction, True, TEXT_COLOR)
            self.screen.blit(text, (800, HEIGHT - 250 + i * 25))
    
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                
                # Check button clicks
                if self.buttons['start'].collidepoint(mouse_pos):
                    self.is_running = not self.is_running
                    if self.is_running and not self.path_found:
                        self.step_by_step = False
                        
                elif self.buttons['reset'].collidepoint(mouse_pos):
                    self.reset_game()
                    
                elif self.buttons['step'].collidepoint(mouse_pos):
                    if not self.path_found:
                        self.bfs_step()
                        self.is_running = False
                        self.step_by_step = True
    
    def run(self):
        """Main game loop"""
        while True:
            self.handle_events()
            
            # Run BFS algorithm if active
            if self.is_running and not self.path_found:
                self.bfs_step()
                if self.step_by_step:
                    self.is_running = False
            
            # Draw everything
            self.draw()
            
            # Update display
            pygame.display.flip()
            self.clock.tick(FPS)

# Run the game
if __name__ == "__main__":
    game = SnakeGame()
    game.run()