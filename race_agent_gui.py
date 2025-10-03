#!/usr/bin/env python3
"""
Monte Carlo Racetrack Agent - Modern Pygame Interface
Generates extreme R-shaped tracks and trains Monte Carlo agent with modern UI
"""

import pygame
import sys
import random
import numpy as np
from agent_modules.mc_agent import MCAgent
from agent_modules.models import AgentConfig, State
from Sim_env_modules.racetrack import Racetrack
from Sim_env_modules.models import RacetrackConfig

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)

CELL_SIZE = 20
MARGIN = 10
UI_PANEL_HEIGHT = 200

class ModernAgentApp:
    def __init__(self):
        # Initialize pygame
        pygame.init()
        
        # Window dimensions
        self.window_width = 1200
        self.window_height = 900
        
        self.screen = pygame.display.set_mode((self.window_width, self.window_height))
        pygame.display.set_caption("Monte Carlo Racetrack Agent - Modern UI")
        
        # Fonts
        pygame.font.init()
        self.font_title = pygame.font.Font(None, 48)
        self.font_large = pygame.font.Font(None, 32)
        self.font_medium = pygame.font.Font(None, 24)
        self.font_small = pygame.font.Font(None, 18)
        
        # UI state
        self.current_screen = "main_menu"  # main_menu, training, track_gen, settings
        
        # Track generation parameters (fixed 30x30)
        self.grid_width_input = 30
        self.grid_height_input = 30
        self.track_config = None
        
        # Agent parameters
        self.episodes = 2000
        self.discount_factor = 0.95
        self.epsilon = 0.1
        
        # Training state
        self.is_training = False
        self.is_paused = True
        self.current_episode = 0
        self.current_step = 0
        
        # Agent and environment
        self.agent = None
        self.racetrack = None
        
        # Animation
        self.clock = pygame.time.Clock()
        self.fps = 60
        self.animation_speed = 5.0
        self.last_step_time = 0
        
        # Modern UI Colors
        self.bg_primary = (12, 18, 28)      # Dark navy
        self.bg_secondary = (22, 28, 38)   # Slightly lighter navy  
        self.accent_primary = (0, 162, 255)  # Bright blue
        self.accent_secondary = (0, 255, 150) # Cyan-green
        self.accent_danger = (255, 85, 85)    # Red
        self.accent_success = (85, 255, 128)  # Green
        self.text_primary = (255, 255, 255)
        self.text_secondary = (180, 185, 200)
        self.button_default = (45, 52, 70)
        self.button_hover = (65, 72, 90)
        self.button_active = self.accent_primary
        self.border_color = (80, 85, 100)
        self.input_bg = (35, 42, 60)
        
        # UI interaction state
        self.mouse_over_button = None
        self.input_focused = None
        
    def generate_extreme_r_track(self):
        """Generate extreme R-shaped track: start at bottom-left, finish at top-right"""
        width = 30  # Fixed 30x30 grid
        height = 30
        
        # Create empty grid (all out of bounds)
        grid = [[-1 for _ in range(width)] for _ in range(height)]
        
        random.seed()
        
        # Proper R-shape path: Start at top-left, finish at bottom-right
        #                       finish (bottom-right)
        #                    ___|___|<-- curl section
        #                           | |
        #                           | | <- horizontal section  
        #                           |___
        #                           | (vertical backbone)
        #                    start | (top-left)
        
        path_width = max(2, min(4, width // 4))
        
        # 1. Top-left start area (left third of top edge)
        start_y = 0
        start_x_min = 0
        start_x_max = width // 3
        start_positions = []
        
        for x in range(start_x_min, start_x_max):
            grid[start_y][x] = 0
            start_positions.append((x, start_y))
        
        # 2. Vertical backbone (left side, goes down from start)
        backbone_x = start_x_min + 1
        backbone_end_y = height * 2 // 3  # Go down to 2/3 height
        
        for y in range(start_y + 1, backbone_end_y):
            for dx in range(path_width):
                x = backbone_x + dx
                if 0 <= x < width and 0 <= y < height:
                    grid[y][x] = 1
        
        # 3. Horizontal section (middle-left to middle-right)
        horizontal_y = backbone_end_y
        horizontal_start_x = backbone_x + path_width // 2
        horizontal_end_x = width * 3 // 4  # Go 3/4 across
        
        for x in range(horizontal_start_x, horizontal_end_x):
            for dy in range(path_width):
                y = horizontal_y + dy
                if 0 <= x < width and 0 <= y < height:
                    grid[y][x] = 1
        
        # 4. Right-side vertical connector (down from horizontal end)
        right_conn_x = horizontal_end_x
        right_conn_start_y = horizontal_y + path_width
        right_conn_end_y = horizontal_y + path_width * 3
        
        for y in range(right_conn_start_y, min(right_conn_end_y, height - 1)):
            for dx in range(path_width):
                x = right_conn_x + dx
                if 0 <= x < width and 0 <= y < height:
                    grid[y][x] = 1
        
        # 5. Curl section (down-right diagonal to create R-bottom curve)
        curl_start_x = right_conn_x + path_width // 2
        curl_start_y = right_conn_end_y - path_width
        curl_distance = min(width // 4, height // 4)
        for i in range(curl_distance):
            curl_x = curl_start_x + i
            curl_y = curl_start_y + i // 2  # Gentle diagonal
            
            for dx in range(path_width):
                x = curl_x + dx
                y = curl_y
                if 0 <= x < width and 0 <= y < height:
                    grid[y][x] = 1
        
        # 6. Bottom-right connection (horizontal, connects curl to right edge)
        bottom_conn_y = curl_start_y + curl_distance // 2
        bottom_conn_end_x = width
        
        for x in range(curl_start_x + curl_distance - path_width, bottom_conn_end_x):
            for dy in range(path_width):
                y = bottom_conn_y + dy
                if 0 <= x < width and 0 <= y < height:
                    grid[y][x] = 1
        
        # 7. Right-side vertical path (bottom-right up to finish area)
        final_vertical_x = bottom_conn_end_x - 1
        final_vertical_top_y = height * 3 // 4
        
        for y in range(bottom_conn_y + path_width, final_vertical_top_y, -1):
            for dx in range(path_width):
                x = final_vertical_x + dx
                if 0 <= x < width and 0 <= y < height:
                    grid[y][x] = 1
        
        # 8. Bottom-right finish area (bottom half of right edge)
        finish_x = width - 1
        finish_y_min = height * 2 // 3  # Bottom third of the track
        finish_y_max = height
        finish_line_positions = []
        
        # Create finish line within grid bounds (don't go beyond width)
        # Make finish line taller since path is narrow
        finish_line_height = height - finish_y_min
        
        for y in range(finish_y_min, finish_y_max):
            if 0 <= finish_x < width and 0 <= y < height:
                grid[y][finish_x] = 2
                finish_line_positions.append((finish_x, y))
        
        
        # 9. Connect finish line to main vertical path with FULL connection
        # Ensure there's NO gap between the vertical path and finish line
        
        # Extend vertical path all the way down to meet finish line exactly
        vertical_end_y = finish_y_min  # Exactly where finish line starts
        
        # Connect from the vertical path down to finish line (stay within bounds)
        for y in range(final_vertical_top_y, vertical_end_y + 1):
            for dx in range(path_width):  # Use actual path width
                x = final_vertical_x + dx
                if 0 <= x < width and 0 <= y < height:
                    grid[y][x] = 1
        
        # Ensure connection reaches the finish line edge
        # Add one more row to make sure we reach finish_y_min exactly
        for dx in range(path_width):
            x = final_vertical_x + dx
            if 0 <= x < width and 0 <= vertical_end_y < height:
                grid[vertical_end_y][x] = 1
        
        # 10. Fill gaps to ensure PERFECT connectivity
        for _ in range(5):  # More passes for better connectivity
            for y in range(1, height - 1):
                for x in range(1, width - 1):
                    if grid[y][x] == -1:  # Empty cell
                        # Count connected neighbors
                        track_neighbors = 0
                        for dy in [-1, 0, 1]:
                            for dx in [-1, 0, 1]:
                                if dx == 0 and dy == 0:
                                    continue
                                nx, ny = x + dx, y + dy
                                if (0 <= nx < width and 0 <= ny < height and 
                                    grid[ny][nx] in [0, 1, 2]):
                                    track_neighbors += 1
                        
                        # More aggressive gap filling, especially near finish line
                        is_near_finish = (y >= height * 2 // 2 and x >= width - 10)  # Bottom-right area (closer to edge)
                        
                        if is_near_finish:
                            # Very aggressive filling near finish line
                            if track_neighbors >= 2:
                                grid[y][x] = 1
                        else:
                            # Normal gap filling elsewhere
                            if track_neighbors >= 3 and random.random() < 0.5:
                                grid[y][x] = 1
        
        print(f"Generated R-track: {width}x{height}")
        print(f"Start positions: {len(start_positions)}")
        print(f"Finish positions: {len(finish_line_positions)}")
        
        return grid, start_positions, finish_line_positions
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_mouse_click(event)
            elif event.type == pygame.MOUSEMOTION:
                self.handle_mouse_motion(event)
        return True
    
    def handle_keydown(self, event):
        if self.current_screen == "main_menu":
            if event.key == pygame.K_1:
                self.current_screen = "track_gen"
            elif event.key == pygame.K_2 and self.track_config is not None:
                self.start_training()
                self.current_screen = "training"
            elif event.key == pygame.K_3:
                self.current_screen = "settings"
        elif self.current_screen == "track_gen":
            if event.key == pygame.K_ESCAPE:
                self.current_screen = "main_menu"
            elif event.key == pygame.K_RETURN:
                self.generate_new_track()
            elif self.input_focused == "width" and event.unicode.isdigit():
                # Append digit to width
                try:
                    self.grid_width_input = max(self.min_grid_size, min(self.max_grid_size, 
                        int(str(self.grid_width_input) + event.unicode)))
                except ValueError:
                    pass
            elif self.input_focused == "height" and event.unicode.isdigit():
                # Append digit to height  
                try:
                    self.grid_height_input = max(self.min_grid_size, min(self.max_grid_size,
                        int(str(self.grid_height_input) + event.unicode)))
                except ValueError:
                    pass
            elif event.key == pygame.K_BACKSPACE:
                # Remove last digit
                if self.input_focused == "width":
                    self.grid_width_input = max(self.min_grid_size, self.grid_width_input // 10)
                elif self.input_focused == "height":
                    self.grid_height_input = max(self.min_grid_size, self.grid_height_input // 10)
        elif self.current_screen == "settings":
            if event.key == pygame.K_ESCAPE:
                self.current_screen = "main_menu"
        elif self.current_screen == "training":
            if event.key == pygame.K_SPACE:
                self.is_paused = not self.is_paused
            elif event.key == pygame.K_r:
                self.reset_episode()
            elif event.key == pygame.K_ESCAPE:
                self.current_screen = "main_menu"
    
    def handle_mouse_click(self, event):
        mouse_pos = pygame.mouse.get_pos()
        
        if self.current_screen == "main_menu":
            self.handle_main_menu_click()
        elif self.current_screen == "track_gen":
            self.handle_track_gen_click()
        elif self.current_screen == "settings":
            self.handle_settings_click()
    
    def handle_mouse_motion(self, event):
        mouse_pos = pygame.mouse.get_pos()
        
        # Update hover states
        if self.current_screen == "main_menu":
            self.mouse_over_button = None
            # Check button bounds for main menu
        elif self.current_screen == "track_gen":
            self.mouse_over_button = self.check_button_bounds(mouse_pos, 350, 200, 250, 60)
        elif self.current_screen == "settings":
            # Check various settings buttons
            pass
    
    def check_button_bounds(self, mouse_pos, x, y, width, height):
        mx, my = mouse_pos
        if x <= mx <= x + width and y <= my <= y + height:
            return (x, y, width, height)
        return None
    
    def handle_main_menu_click(self):
        """Handle main menu button clicks"""
        center_x = self.window_width // 2
        start_y = 250
        button_height = 60
        button_spacing = 80
        
        mouse_y = pygame.mouse.get_pos()[1]
        
        # Calculate which button was clicked
        if 250 <= mouse_y <= 310:  # Generate Track button
            self.current_screen = "track_gen"
        elif 330 <= mouse_y <= 390:  # Start Training button
            if self.track_config is not None:
                self.start_training()
                self.current_screen = "training"
            else:
                print("Please generate a track first!")
        elif 410 <= mouse_y <= 470:  # Settings button
            self.current_screen = "settings"
    
    def handle_track_gen_click(self):
        x, y = pygame.mouse.get_pos()
        
        # Generate button (centered)
        center_x = self.window_width // 2
        button_y = 150  # Fixed position since no inputs needed
        if center_x - 100 <= x <= center_x + 100 and button_y <= y <= button_y + 60:
            self.generate_new_track()
            return True
        
        return False
    
    def handle_settings_click(self):
        mouse_pos = pygame.mouse.get_pos()
        # Handle settings clicks
        
    def generate_new_track(self):
        """Generate a new extreme R-shaped track"""
        try:
            track_matrix, start_positions, finish_positions = self.generate_extreme_r_track()
            
            self.track_config = {
                'track_matrix': track_matrix,
                'start_positions': start_positions,
                'finish_line_positions': finish_positions
            }
            
            self.current_screen = "main_menu"  # Go back to main menu
        except Exception as e:
            print(f"Error generating track: {e}")
    
    def start_training(self):
        """Initialize agent and start training"""
        if not self.track_config:
            return
        
        try:
            # Create racetrack and agent
            self.racetrack = Racetrack(RacetrackConfig(**self.track_config))
            agent_config = AgentConfig(
                racetrack=self.racetrack,
                episodes=self.episodes,
                discount_factor=self.discount_factor,
                epsilon=self.epsilon
            )
            self.agent = MCAgent(agent_config)
            
            self.is_training = True
            self.is_paused = False
            self.current_episode = 0
            self.current_step = 0
            self.current_screen = "training"
            
            print("Training started!")
        except Exception as e:
            print(f"Error starting training: {e}")
    
    def reset_episode(self):
        """Reset to start of new episode"""
        if not self.racetrack or not self.agent:
            return
            
        try:
            self.racetrack.car_position = self.racetrack.random_start_position()
            self.racetrack.velocity = (0, 0)
            self.agent.environment = self.racetrack
            self.current_step = 0
        except Exception as e:
            print(f"Error resetting episode: {e}")
    
    def step_training(self):
        """Run one episode using agent's generate_episode method"""
        try:
            if self.current_episode >= self.episodes:
                self.is_training = False
                print("Training completed!")
                return
            
            # Reset car to start position for new episode
            
            print(f"Starting episode {self.current_episode + 1}...")
            
            # Hook into agent's generate_episode with visual feedback
            self.episode_step_count = 0
            self.agent.visual_mode = True  # Signal that we want visual updates
            self.agent.visual_callback = self.update_visual_step
            
            # Use the actual agent's generate_episode method
            reached_finish_line = self.agent.generate_episode()
            
            print(f"Episode {self.current_episode + 1} completed!")
            if reached_finish_line:
                print(f"Episode {self.current_episode + 1} reached finish line!")
            else:
                print(f"Episode {self.current_episode + 1} did not reach finish line!")
            self.current_episode += 1
            
        except Exception as e:
            print(f"Training step error: {e}")
            import traceback
            traceback.print_exc()
            self.is_paused = True
    
    def update_visual_step(self):
        """Callback to update visual display during episode"""
        self.episode_step_count += 1
        self.current_step = self.episode_step_count
        
        # Draw current state
        self.draw()
        pygame.display.flip()
        
        # Small delay to see movement
        pygame.time.wait(10)  # 50ms delay
    
    
    def draw_modern_button(self, x, y, width, height, text, color=None, hover_color=None):
        """Draw a modern styled button"""
        if color is None:
            color = self.button_default
        if hover_color is None:
            hover_color = self.button_hover
            
        # Check if this button is being hovered
        button_rect = pygame.Rect(x, y, width, height)
        mouse_pos = pygame.mouse.get_pos()
        
        if button_rect.collidepoint(mouse_pos):
            fill_color = hover_color
            self.mouse_over_button = (x, y, width, height)
        else:
            fill_color = color
        
        # Draw button shadow
        shadow_rect = pygame.Rect(x + 2, y + 2, width, height)
        pygame.draw.rect(self.screen, (0, 0, 0, 50), shadow_rect)
        
        # Draw main button
        pygame.draw.rect(self.screen, fill_color, button_rect)
        
        # Draw border
        pygame.draw.rect(self.screen, self.border_color, button_rect, 2)
        
        # Center text
        text_surface = self.font_medium.render(text, True, self.text_primary)
        text_rect = text_surface.get_rect(center=button_rect.center)
        self.screen.blit(text_surface, text_rect)
        
        return button_rect
    
    def draw_input_field(self, x, y, width, height, label, value, focused=False):
        """Draw a modern input field"""
        # Input background
        input_color = self.input_bg if focused else self.button_default
        border_color = self.accent_primary if focused else self.border_color
        
        # Draw button-like appearance
        pygame.draw.rect(self.screen, input_color, (x, y, width, height))
        pygame.draw.rect(self.screen, border_color, (x, y, width, height), 3)
        
        # Label
        label_surface = self.font_small.render(label, True, self.text_secondary)
        self.screen.blit(label_surface, (x, y - 25))
        
        # Value with cursor if focused
        value_text = str(value)
        if focused:
            value_text += "|"  # Add cursor
        
        value_surface = self.font_medium.render(value_text, True, self.text_primary)
        self.screen.blit(value_surface, (x + 10, y + 8))
    
    def draw_modern_main_menu(self):
        """Draw the modern main menu"""
        self.screen.fill(self.bg_primary)
        
        # Gradient background effect
        for y in range(self.window_height):
            color_intensity = int(15 + (y / self.window_height) * 15)
            pygame.draw.line(self.screen, (color_intensity, color_intensity + 20, color_intensity + 35), 
                           (0, y), (self.window_width, y))
        
        # Title
        title_surface = self.font_title.render("Monte Carlo Racetrack", True, self.accent_primary)
        subtitle_surface = self.font_medium.render("Extreme R-Shape Agent Training", True, self.text_secondary)
        
        title_rect = title_surface.get_rect(centerx=self.window_width // 2, y=100)
        subtitle_rect = subtitle_surface.get_rect(centerx=self.window_width // 2, y=140)
        
        self.screen.blit(title_surface, title_rect)
        self.screen.blit(subtitle_surface, subtitle_rect)
        
        # Main action buttons
        button_y = 250
        button_spacing = 80
        
        # 1. Generate Track
        self.draw_modern_button(
            self.window_width // 2 - 150, button_y, 300, 60, 
            "1️⃣ Generate R-Track", 
            self.button_active if self.track_config is None else self.accent_success
        )
        
        # 2. Start Training
        button_color = self.button_default
        if self.track_config is None:
            button_color = (60, 60, 60)  # Disabled
        
        self.draw_modern_button(
            self.window_width // 2 - 150, button_y + button_spacing, 300, 60,
            "2️⃣ Start Training" + (" ✅" if self.track_config else " ⚠️"),
            button_color
        )
        
        # 3. Settings
        self.draw_modern_button(
            self.window_width // 2 - 150, button_y + button_spacing * 2, 300, 60,
            "3️⃣ Settings",
            self.button_default
        )
        
        # Track status
        if self.track_config:
            track_matrix = self.track_config['track_matrix']
            status_text = f"Track Ready: {len(track_matrix[0])} × {len(track_matrix)} | Start: {len(self.track_config['start_positions'])} | Finish: {len(self.track_config['finish_line_positions'])}"
            status_surface = self.font_small.render(status_text, True, self.accent_success)
            status_rect = status_surface.get_rect(centerx=self.window_width // 2, y=80)
            self.screen.blit(status_surface, status_rect)
        else:
            status_text = "No track generated yet"
            status_surface = self.font_small.render(status_text, True, self.accent_danger)
            status_rect = status_surface.get_rect(centerx=self.window_width // 2, y=80)
            self.screen.blit(status_surface, status_rect)
        
        # Instructions
        instructions = ["Press 1, 2, or 3 to navigate", "ESC to exit at any time"]
        for i, instruction in enumerate(instructions):
            inst_surface = self.font_small.render(instruction, True, self.text_secondary)
            inst_rect = inst_surface.get_rect(centerx=self.window_width // 2, y=self.window_height - 60 + i * 20)
            self.screen.blit(inst_surface, inst_rect)
    
    def draw_modern_track_gen(self):
        """Draw the modern track generation screen"""
        self.screen.fill(self.bg_secondary)
        
        # Title
        title_surface = self.font_large.render("🎮 Track Generator", True, self.text_primary)
        title_rect = title_surface.get_rect(centerx=self.window_width // 2, y=30)
        self.screen.blit(title_surface, title_rect)
        
        # Generate button (moved up since no inputs needed)
        section_y = 120
        
        preview_section_y = section_y  # Define the variable
        
        preview_header_surface = self.font_medium.render("Track Preview", True, self.accent_primary)
        self.screen.blit(preview_header_surface, (50, preview_section_y))
        
        if self.track_config:
            preview_y = 200  # Fixed preview position
            self.draw_track_preview(50, preview_y)
        else:
            preview_y = 200
            no_track_surface = self.font_small.render("Generate a track to see preview", True, self.text_secondary)
            self.screen.blit(no_track_surface, (50, preview_y))
        
        # Generative button
        button_y = 150  # Fixed position for 30x30 grid
        self.draw_modern_button(
            self.window_width // 2 - 100, button_y, 200, 60,
            "🚀 Generate 30x30 Track", self.button_active
        )
        
        # Track description
        description_y = 220
        desc_text = [
            "🎯 Proper R-Shape Track:",
            "• Start: Top-left area (left third)",
            "• Finish: Bottom-right area (right third)", 
            "• Path: Top → Down → Right → Curl → Bottom",
            "• Random variations for training variety"
        ]
        
        for i, line in enumerate(desc_text):
            desc_surface = self.font_small.render(line, True, self.text_secondary)
            self.screen.blit(desc_surface, (50, description_y + i * 20))
        
        # Instructions
        inst_text = "ENTER: Generate | ESC: Back to Menu"
        inst_surface = self.font_small.render(inst_text, True, self.text_secondary)
        self.screen.blit(inst_surface, (50, self.window_height - 40))
    
    def draw_modern_settings(self):
        """Draw the modern settings screen"""
        self.screen.fill(self.bg_secondary)
        
        # Title
        title_surface = self.font_large.render("⚙️ Settings", True, self.text_primary)
        title_rect = title_surface.get_rect(centerx=self.window_width // 2, y=30)
        self.screen.blit(title_surface, title_rect)
        
        # Agent settings section
        settings_y = 100
        
        # Episodes
        self.draw_input_field(50, settings_y, 120, 35, "Episodes:", self.episodes)
        
        # Discount factor
        self.draw_input_field(200, settings_y, 120, 35, "Discount:", self.discount_factor)
        
        # Epsilon
        self.draw_input_field(350, settings_y, 120, 35, "Epsilon:", self.epsilon)
        
        # Instructions
        inst_text = "ESC: Back to Menu"
        inst_surface = self.font_small.render(inst_text, True, self.text_secondary)
        self.screen.blit(inst_surface, (50, self.window_height - 40))
    
    def draw_track_preview(self, start_x, start_y):
        """Draw a small preview of the current track"""
        if not self.track_config:
            return
        
        track_matrix = self.track_config['track_matrix']
        preview_size = 15
        cell_size = 10
        
        # Scale down track for preview
        scale_x = len(track_matrix[0]) / preview_size
        scale_y = len(track_matrix) / preview_size
        
        for py in range(preview_size):
            for px in range(preview_size):
                tx = min(int(px * scale_x), len(track_matrix[0]) - 1)
                ty = min(int(py * scale_y), len(track_matrix) - 1)
                
                cell_type = track_matrix[ty][tx]
                screen_y = start_y + (preview_size - 1 - py) * cell_size  # Flip Y coordinate
                rect = pygame.Rect(start_x + px * cell_size, screen_y, cell_size, cell_size)
                
                if cell_type == -1:  # Out of bounds
                    color = BLACK
                elif cell_type == 0:  # Start
                    color = self.accent_success
                elif cell_type == 1:  # Track
                    color = self.accent_primary
                elif cell_type == 2:  # Finish
                    color = self.accent_danger
                
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, self.border_color, rect, 1)
        
        # Legend
        legend_y = start_y + preview_size * cell_size + 10
        legend_items = [
            ("Start", self.accent_success),
            ("Track", self.accent_primary), 
            ("Finish", self.accent_danger),
            ("Out-of-Bounds", BLACK)
        ]
        
        for i, (label, color) in enumerate(legend_items):
            pygame.draw.rect(self.screen, color, (start_x + i * 60, legend_y, 15, 15))
            legend_surface = self.font_small.render(label, True, self.text_secondary)
            self.screen.blit(legend_surface, (start_x + i * 60 + 20, legend_y))
    
    def draw_modern_training(self):
        """Draw the modern training visualization"""
        self.screen.fill(self.bg_primary)
        
        if not self.track_config or not self.racetrack:
            error_surface = self.font_large.render("No track or agent loaded!", True, self.accent_danger)
            error_rect = error_surface.get_rect(centerx=self.window_width // 2, centery=self.window_height // 2)
            self.screen.blit(error_surface, error_rect)
            return
        
        track_matrix = self.track_config['track_matrix']
        track_width = len(track_matrix[0])
        track_height = len(track_matrix)
        
        # Calculate offset to center track
        track_screen_width = track_width * CELL_SIZE
        track_screen_height = track_height * CELL_SIZE
        offset_x = (self.window_width - track_screen_width) // 2
        offset_y = (self.window_height - track_screen_height - UI_PANEL_HEIGHT) // 2
        
        # Draw track background
        track_bg = pygame.Rect(offset_x - 5, offset_y - 5, track_screen_width + 10, track_screen_height + 10)
        pygame.draw.rect(self.screen, self.bg_secondary, track_bg)
        pygame.draw.rect(self.screen, self.border_color, track_bg, 2)
        
        # Draw track cells (flip Y coordinates)
        for y in range(track_height):
            for x in range(track_width):
                screen_y = offset_y + (track_height - 1 - y) * CELL_SIZE
                rect = pygame.Rect(offset_x + x * CELL_SIZE, screen_y, CELL_SIZE, CELL_SIZE)
                
                if track_matrix[y][x] == -1:  # Out of bounds
                    pygame.draw.rect(self.screen, BLACK, rect)
                elif track_matrix[y][x] == 0:  # Start
                    pygame.draw.rect(self.screen, self.accent_success, rect)
                elif track_matrix[y][x] == 1:  # Track
                    pygame.draw.rect(self.screen, self.accent_primary, rect)
                elif track_matrix[y][x] == 2:  # Finish
                    pygame.draw.rect(self.screen, self.accent_danger, rect)
                
                pygame.draw.rect(self.screen, self.border_color, rect, 1)
        
        # Draw car (with flipped Y coordinates)
        if self.racetrack:
            car_pos = self.racetrack.get_car_position()
            car_x = offset_x + car_pos[0] * CELL_SIZE + CELL_SIZE // 2
            car_y = offset_y + (track_height - 1 - car_pos[1]) * CELL_SIZE + CELL_SIZE // 2
            
            # Draw car as circle with glow effect
            pygame.draw.circle(self.screen, RED, (car_x, car_y), CELL_SIZE // 2)
            pygame.draw.circle(self.screen, self.text_primary, (car_x, car_y), CELL_SIZE // 2, 3)
            
            # Draw velocity vector (flip Y component)
            velocity = self.racetrack.get_velocity()
            if velocity != (0, 0):
                arrow_length = 20
                end_x = car_x + velocity[0] * arrow_length
                end_y = car_y - velocity[1] * arrow_length
                
                pygame.draw.line(self.screen, RED, (car_x, car_y), (end_x, end_y), 4)
        
        # Draw modern info panel
        self.draw_modern_training_info()
    
    def draw_modern_training_info(self):
        """Draw modern training information panel"""
        panel_y = self.window_height - UI_PANEL_HEIGHT
        panel_rect = pygame.Rect(0, panel_y, self.window_width, UI_PANEL_HEIGHT)
        
        pygame.draw.rect(self.screen, self.bg_secondary, panel_rect)
        pygame.draw.rect(self.screen, self.border_color, panel_rect, 2)
        
        # Episode info
        episode_text = f"Episode: {self.current_episode}/{self.episodes}"
        step_text = f"Step: {self.current_step}"
        text_surface = self.font_large.render(episode_text, True, self.text_primary)
        step_surface = self.font_medium.render(step_text, True, self.text_primary)
        
        self.screen.blit(text_surface, (30, panel_y + 20))
        self.screen.blit(step_surface, (30, panel_y + 50))
        
        # Position info
        if self.racetrack:
            pos = self.racetrack.get_car_position()
            pos_text = f"Position: ({pos[0]}, {pos[1]})"
            text_surface = self.font_medium.render(pos_text, True, self.text_primary)
            self.screen.blit(text_surface, (30, panel_y + 80))
            
            vel = self.racetrack.get_velocity()
            vel_text = f"Velocity: ({vel[0]}, {vel[1]})"
            text_surface = self.font_medium.render(vel_text, True, self.text_primary)
            self.screen.blit(text_surface, (30, panel_y + 105))
        
        # Status indicator
        status_text = "🎯 TRAINING" if not self.is_paused else "⏸️ PAUSED"
        status_color = self.accent_success if not self.is_paused else self.accent_danger
        text_surface = self.font_medium.render(status_text, True, status_color)
        self.screen.blit(text_surface, (self.window_width // 2, panel_y + 20))
        
        # Controls
        controls_text = "SPACE: Pause/Resume | R: Reset | ESC: Menu"
        controls_surface = self.font_small.render(controls_text, True, self.text_secondary)
        self.screen.blit(controls_surface, (self.window_width // 2, panel_y + 50))
    
    def draw(self):
        """Draw the current screen"""
        if self.current_screen == "main_menu":
            self.draw_modern_main_menu()
        elif self.current_screen == "track_gen":
            self.draw_modern_track_gen()
        elif self.current_screen == "settings":
            self.draw_modern_settings()
        elif self.current_screen == "training":
            self.draw_modern_training()
    
    def run(self):
        """Main game loop"""
        self.is_running = True
        print("🚗 Monte Carlo Racetrack Agent - Modern UI!")
        print("Navigation:")
        print("  Main Menu: 1 (Generate), 2 (Train), 3 (Settings)")
        print("  Track Gen: ENTER (Generate), ESC (Back)")
        print("  Training: SPACE (Pause), R (Reset), ESC (Back)")
        
        while self.is_running:
            current_time = pygame.time.get_ticks()
            
            # Handle events
            if not self.handle_events():
                break
            
            # Run episode if training is active and paused for a moment
            if (not self.is_paused and self.current_screen == "training" and 
                current_time - self.last_step_time >= 1000):  # 1 second between episodes
                self.step_training()
                self.last_step_time = current_time
            
            # Draw everything
            self.draw()
            pygame.display.flip()
            self.clock.tick(self.fps)
        
        pygame.quit()

def main():
    app = ModernAgentApp()
    app.run()

if __name__ == "__main__":
    main()
