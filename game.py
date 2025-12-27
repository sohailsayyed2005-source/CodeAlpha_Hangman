import pygame
import random
import json
import os
import math




# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

# Colors - Bright and modern palette
SKY_BLUE = (135, 206, 250)
DARK_BLUE = (70, 130, 180)
YELLOW = (255, 223, 0)
WHITE = (255, 255, 255)
ORANGE = (255, 165, 0)
GREEN = (50, 205, 50)
RED = (255, 69, 58)
PURPLE = (147, 112, 219)
LIGHT_GRAY = (240, 240, 245)
DARK_GRAY = (60, 60, 60)

# Word list embedded in the file
WORD_LIST = [
    "PYTHON", "PYGAME", "COMPUTER", "PROGRAMMING", "DEVELOPER",
    "KEYBOARD", "MONITOR", "ALGORITHM", "DATABASE", "FUNCTION",
    "VARIABLE", "INTERFACE", "SOFTWARE", "HARDWARE", "NETWORK",
    "INTERNET", "BROWSER", "WEBSITE", "APPLICATION", "FRAMEWORK",
    "LIBRARY", "MODULE", "PACKAGE", "COMPILER", "DEBUGGER",
    "ELEPHANT", "GIRAFFE", "BUTTERFLY", "MOUNTAIN", "RAINBOW",
    "TREASURE", "ADVENTURE", "CHAMPION", "DIAMOND", "FESTIVAL"
]

# Scoreboard file
SCORE_FILE = "hangman_scores.json"


class ScoreManager:
    """Manages game scores and statistics"""
    
    def __init__(self):
        self.wins = 0
        self.losses = 0
        self.total_games = 0
        self.load_scores()
    
    def load_scores(self):
        """Load scores from file"""
        if os.path.exists(SCORE_FILE):
            try:
                with open(SCORE_FILE, 'r') as f:
                    data = json.load(f)
                    self.wins = data.get('wins', 0)
                    self.losses = data.get('losses', 0)
                    self.total_games = data.get('total_games', 0)
            except:
                pass
    
    def save_scores(self):
        """Save scores to file"""
        data = {
            'wins': self.wins,
            'losses': self.losses,
            'total_games': self.total_games
        }
        with open(SCORE_FILE, 'w') as f:
            json.dump(data, f)
    
    def add_win(self):
        """Record a win"""
        self.wins += 1
        self.total_games += 1
        self.save_scores()
    
    def add_loss(self):
        """Record a loss"""
        self.losses += 1
        self.total_games += 1
        self.save_scores()


class Button:
    """Interactive button with hover animations"""
    
    def __init__(self, x, y, width, height, text, color, hover_color, text_color=WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.current_color = color
        self.hover_progress = 0
        self.scale = 1.0
    
    def draw(self, screen, font):
        """Draw button with smooth animations"""
        mouse_pos = pygame.mouse.get_pos()
        is_hovered = self.rect.collidepoint(mouse_pos)
        
        # Smooth color transition
        if is_hovered:
            self.hover_progress = min(1.0, self.hover_progress + 0.1)
            self.scale = min(1.05, self.scale + 0.01)
        else:
            self.hover_progress = max(0.0, self.hover_progress - 0.1)
            self.scale = max(1.0, self.scale - 0.01)
        
        # Interpolate color
        r = int(self.color[0] + (self.hover_color[0] - self.color[0]) * self.hover_progress)
        g = int(self.color[1] + (self.hover_color[1] - self.color[1]) * self.hover_progress)
        b = int(self.color[2] + (self.hover_color[2] - self.color[2]) * self.hover_progress)
        self.current_color = (r, g, b)
        
        # Draw scaled button with shadow
        scaled_width = int(self.rect.width * self.scale)
        scaled_height = int(self.rect.height * self.scale)
        scaled_rect = pygame.Rect(
            self.rect.centerx - scaled_width // 2,
            self.rect.centery - scaled_height // 2,
            scaled_width,
            scaled_height
        )
        
        # Shadow
        shadow_rect = scaled_rect.copy()
        shadow_rect.y += 4
        pygame.draw.rect(screen, (0, 0, 0, 50), shadow_rect, border_radius=15)
        
        # Button
        pygame.draw.rect(screen, self.current_color, scaled_rect, border_radius=15)
        
        # Text
        text_surface = font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=scaled_rect.center)
        screen.blit(text_surface, text_rect)
    
    def is_clicked(self, event):
        """Check if button was clicked"""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False


class HangmanDrawing:
    """Animated hangman drawing"""
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.parts = []
        self.animation_progress = []
        self.max_wrong = 6
    
    def add_part(self):
        """Add a new body part with animation"""
        if len(self.parts) < self.max_wrong:
            self.parts.append(len(self.parts))
            self.animation_progress.append(0.0)
    
    def update(self):
        """Update animations"""
        for i in range(len(self.animation_progress)):
            if self.animation_progress[i] < 1.0:
                self.animation_progress[i] = min(1.0, self.animation_progress[i] + 0.08)
    
    def draw(self, screen):
        """Draw hangman with animations"""
        # Base and pole
        pygame.draw.rect(screen, DARK_GRAY, (self.x, self.y + 200, 120, 10))  # Base
        pygame.draw.rect(screen, DARK_GRAY, (self.x + 20, self.y, 10, 210))  # Pole
        pygame.draw.rect(screen, DARK_GRAY, (self.x + 20, self.y, 80, 10))  # Top
        pygame.draw.rect(screen, DARK_GRAY, (self.x + 90, self.y, 10, 40))  # Rope
        
        # Draw body parts with animation
        for i, part in enumerate(self.parts):
            progress = self.animation_progress[i]
            alpha = int(255 * progress)
            
            if part == 0:  # Head
                radius = int(20 * progress)
                pygame.draw.circle(screen, ORANGE, (self.x + 95, self.y + 60), radius, 3)
                if progress > 0.5:
                    # Eyes
                    pygame.draw.circle(screen, DARK_GRAY, (self.x + 88, self.y + 55), 2)
                    pygame.draw.circle(screen, DARK_GRAY, (self.x + 102, self.y + 55), 2)
            
            elif part == 1:  # Body
                end_y = self.y + 80 + int(50 * progress)
                pygame.draw.line(screen, ORANGE, (self.x + 95, self.y + 80), (self.x + 95, end_y), 3)
            
            elif part == 2:  # Left arm
                end_x = self.x + 95 - int(25 * progress)
                end_y = self.y + 90 + int(15 * progress)
                pygame.draw.line(screen, ORANGE, (self.x + 95, self.y + 90), (end_x, end_y), 3)
            
            elif part == 3:  # Right arm
                end_x = self.x + 95 + int(25 * progress)
                end_y = self.y + 90 + int(15 * progress)
                pygame.draw.line(screen, ORANGE, (self.x + 95, self.y + 90), (end_x, end_y), 3)
            
            elif part == 4:  # Left leg
                end_x = self.x + 95 - int(20 * progress)
                end_y = self.y + 130 + int(30 * progress)
                pygame.draw.line(screen, ORANGE, (self.x + 95, self.y + 130), (end_x, end_y), 3)
            
            elif part == 5:  # Right leg
                end_x = self.x + 95 + int(20 * progress)
                end_y = self.y + 130 + int(30 * progress)
                pygame.draw.line(screen, ORANGE, (self.x + 95, self.y + 130), (end_x, end_y), 3)
    
    def reset(self):
        """Reset the drawing"""
        self.parts = []
        self.animation_progress = []


class Game:
    """Main game class"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Modern Hangman Game")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Fonts
        self.title_font = pygame.font.Font(None, 80)
        self.large_font = pygame.font.Font(None, 60)
        self.medium_font = pygame.font.Font(None, 40)
        self.small_font = pygame.font.Font(None, 30)
        
        # Game state
        self.state = "START"  # START, PLAYING, WIN, LOSE
        self.word = ""
        self.guessed_letters = set()
        self.wrong_guesses = 0
        self.max_wrong = 6
        
        # Score manager
        self.score_manager = ScoreManager()
        
        # Hangman drawing
        self.hangman = HangmanDrawing(100, 150)
        
        # Animation variables
        self.fade_alpha = 0
        self.win_lose_scale = 0
        self.confetti = []
        
        # Buttons
        self.start_button = Button(SCREEN_WIDTH // 2 - 100, 400, 200, 60, 
                                   "START GAME", GREEN, (40, 180, 40))
        self.play_again_button = Button(SCREEN_WIDTH // 2 - 120, 500, 240, 60,
                                       "PLAY AGAIN", YELLOW, ORANGE)
    
    def new_game(self):
        """Start a new game"""
        self.word = random.choice(WORD_LIST)
        self.guessed_letters = set()
        self.wrong_guesses = 0
        self.hangman.reset()
        self.state = "PLAYING"
        self.fade_alpha = 0
        self.win_lose_scale = 0
        self.confetti = []
    
    def check_win(self):
        """Check if player has won"""
        return all(letter in self.guessed_letters for letter in self.word)
    
    def check_lose(self):
        """Check if player has lost"""
        return self.wrong_guesses >= self.max_wrong
    
    def make_guess(self, letter):
        """Process a letter guess"""
        if letter in self.guessed_letters:
            return
        
        self.guessed_letters.add(letter)
        
        if letter not in self.word:
            self.wrong_guesses += 1
            self.hangman.add_part()
            
            if self.check_lose():
                self.state = "LOSE"
                self.score_manager.add_loss()
        elif self.check_win():
            self.state = "WIN"
            self.score_manager.add_win()
            self.create_confetti()
    
    def create_confetti(self):
        """Create confetti particles for win animation"""
        for _ in range(100):
            self.confetti.append({
                'x': random.randint(0, SCREEN_WIDTH),
                'y': random.randint(-SCREEN_HEIGHT, 0),
                'speed': random.uniform(2, 6),
                'size': random.randint(5, 10),
                'color': random.choice([YELLOW, ORANGE, GREEN, PURPLE, RED])
            })
    
    def update_confetti(self):
        """Update confetti animation"""
        for particle in self.confetti:
            particle['y'] += particle['speed']
            particle['x'] += math.sin(particle['y'] * 0.05) * 2
        
        self.confetti = [p for p in self.confetti if p['y'] < SCREEN_HEIGHT]
    
    def draw_start_screen(self):
        """Draw the start screen"""
        self.screen.fill(SKY_BLUE)
        
        # Fade in effect
        self.fade_alpha = min(255, self.fade_alpha + 5)
        
        # Title with shadow
        title_text = self.title_font.render("HANGMAN", True, WHITE)
        title_shadow = self.title_font.render("HANGMAN", True, DARK_BLUE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        shadow_rect = title_rect.copy()
        shadow_rect.y += 5
        
        title_text.set_alpha(self.fade_alpha)
        title_shadow.set_alpha(self.fade_alpha // 2)
        
        self.screen.blit(title_shadow, shadow_rect)
        self.screen.blit(title_text, title_rect)
        
        # Subtitle
        subtitle = self.medium_font.render("Guess the word, save the stickman!", True, DARK_BLUE)
        subtitle.set_alpha(self.fade_alpha)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 230))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Scoreboard
        self.draw_scoreboard(SCREEN_WIDTH // 2 - 150, 290)
        
        # Start button
        self.start_button.draw(self.screen, self.medium_font)
        
        # Instructions
        instructions = [
            "Type letters to guess",
            "6 wrong guesses = game over",
            "Good luck!"
        ]
        y = 500
        for instruction in instructions:
            text = self.small_font.render(instruction, True, DARK_BLUE)
            text.set_alpha(self.fade_alpha)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y))
            self.screen.blit(text, text_rect)
            y += 35
    
    def draw_scoreboard(self, x, y):
        """Draw scoreboard panel"""
        # Panel background
        panel_rect = pygame.Rect(x, y, 300, 90)
        pygame.draw.rect(self.screen, WHITE, panel_rect, border_radius=15)
        pygame.draw.rect(self.screen, DARK_BLUE, panel_rect, 3, border_radius=15)
        
        # Stats
        stats = [
            f"Wins: {self.score_manager.wins}",
            f"Losses: {self.score_manager.losses}",
            f"Total: {self.score_manager.total_games}"
        ]
        
        for i, stat in enumerate(stats):
            text = self.small_font.render(stat, True, DARK_BLUE)
            text_rect = text.get_rect(center=(x + 150, y + 20 + i * 25))
            self.screen.blit(text, text_rect)
    
    def draw_playing_screen(self):
        """Draw the main game screen"""
        self.screen.fill(SKY_BLUE)
        
        # Update animations
        self.hangman.update()
        
        # Draw hangman
        self.hangman.draw(self.screen)
        
        # Draw word with blanks
        word_display = ""
        for letter in self.word:
            if letter in self.guessed_letters:
                word_display += letter + " "
            else:
                word_display += "_ "
        
        word_text = self.large_font.render(word_display, True, WHITE)
        word_shadow = self.large_font.render(word_display, True, DARK_BLUE)
        word_rect = word_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        shadow_rect = word_rect.copy()
        shadow_rect.y += 3
        
        self.screen.blit(word_shadow, shadow_rect)
        self.screen.blit(word_text, word_rect)
        
        # Draw used letters
        if self.guessed_letters:
            used_text = self.small_font.render("Used Letters:", True, DARK_BLUE)
            self.screen.blit(used_text, (SCREEN_WIDTH // 2 - 80, 230))
            
            letters_display = " ".join(sorted(self.guessed_letters))
            letters_text = self.medium_font.render(letters_display, True, DARK_GRAY)
            letters_rect = letters_text.get_rect(center=(SCREEN_WIDTH // 2, 280))
            self.screen.blit(letters_text, letters_rect)
        
        # Draw remaining attempts
        remaining = self.max_wrong - self.wrong_guesses
        color = GREEN if remaining > 3 else ORANGE if remaining > 1 else RED
        
        attempts_text = self.medium_font.render(f"Remaining: {remaining}", True, color)
        attempts_rect = attempts_text.get_rect(center=(SCREEN_WIDTH // 2, 350))
        self.screen.blit(attempts_text, attempts_rect)
        
        # Draw scoreboard
        self.draw_scoreboard(SCREEN_WIDTH - 340, 30)
        
        # Instructions
        instruction = self.small_font.render("Press a letter key to guess", True, DARK_BLUE)
        instruction_rect = instruction.get_rect(center=(SCREEN_WIDTH // 2, 420))
        self.screen.blit(instruction, instruction_rect)
    
    def draw_end_screen(self):
        """Draw win/lose screen with animations"""
        self.screen.fill(SKY_BLUE)
        
        # Draw hangman
        self.hangman.draw(self.screen)
        
        # Animate confetti for win
        if self.state == "WIN":
            self.update_confetti()
            for particle in self.confetti:
                pygame.draw.circle(self.screen, particle['color'], 
                                 (int(particle['x']), int(particle['y'])), 
                                 particle['size'])
        
        # Animate scale
        self.win_lose_scale = min(1.2, self.win_lose_scale + 0.02)
        
        # Win/Lose text
        if self.state == "WIN":
            message = "YOU WIN!"
            color = GREEN
        else:
            message = "YOU LOST!"
            color = RED
        
        # Pulsing effect
        pulse = 1.0 + math.sin(pygame.time.get_ticks() * 0.005) * 0.1
        scale = self.win_lose_scale * pulse
        
        font_size = int(80 * scale)
        result_font = pygame.font.Font(None, font_size)
        result_text = result_font.render(message, True, color)
        result_shadow = result_font.render(message, True, (0, 0, 0))
        result_rect = result_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        shadow_rect = result_rect.copy()
        shadow_rect.y += 5
        
        self.screen.blit(result_shadow, shadow_rect)
        self.screen.blit(result_text, result_rect)
        
        # Show the word
        word_text = self.large_font.render(f"The word was: {self.word}", True, DARK_BLUE)
        word_rect = word_text.get_rect(center=(SCREEN_WIDTH // 2, 250))
        self.screen.blit(word_text, word_rect)
        
        # Scoreboard
        self.draw_scoreboard(SCREEN_WIDTH // 2 - 150, 320)
        
        # Play again button
        self.play_again_button.draw(self.screen, self.medium_font)
    
    def handle_events(self):
        """Handle all game events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if self.state == "START":
                if self.start_button.is_clicked(event):
                    self.new_game()
            
            elif self.state == "PLAYING":
                if event.type == pygame.KEYDOWN:
                    if event.unicode.isalpha():
                        letter = event.unicode.upper()
                        self.make_guess(letter)
            
            elif self.state in ["WIN", "LOSE"]:
                if self.play_again_button.is_clicked(event):
                    self.new_game()
    
    def run(self):
        """Main game loop"""
        while self.running:
            self.handle_events()
            
            # Draw based on state
            if self.state == "START":
                self.draw_start_screen()
            elif self.state == "PLAYING":
                self.draw_playing_screen()
            elif self.state in ["WIN", "LOSE"]:
                self.draw_end_screen()
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()