#!/usr/bin/env python3
"""
Raspberry Pi Wallpaper Show
Cycles through images and displays them fullscreen.
"""

import os
import sys
import time
import pygame
from pathlib import Path
from PIL import Image
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.expanduser('~/.wallpaper_show.log')),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class WallpaperShow:
    """Main application class for displaying wallpapers fullscreen."""
    
    SUPPORTED_FORMATS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif'}
    DEFAULT_DURATION = 10  # seconds per image
    
    def __init__(self, images_dir=None, duration=None, recursive=False):
        """
        Initialize the wallpaper show.
        
        Args:
            images_dir: Directory containing images (default: ~/Pictures)
            duration: Seconds to display each image (default: 10)
            recursive: Search subdirectories for images
        """
        self.images_dir = Path(images_dir or os.path.expanduser('~/Pictures'))
        self.duration = duration or self.DEFAULT_DURATION
        self.recursive = recursive
        self.images = []
        self.current_index = 0
        self.running = True
        self.display = None
        
        logger.info(f"Initialized WallpaperShow: dir={self.images_dir}, duration={self.duration}s")
    
    def load_images(self):
        """Load all supported image files from the directory."""
        if not self.images_dir.exists():
            logger.error(f"Images directory does not exist: {self.images_dir}")
            sys.exit(1)
        
        logger.info(f"Loading images from {self.images_dir}")
        pattern = '**/*' if self.recursive else '*'
        
        for file_path in self.images_dir.glob(pattern):
            if file_path.is_file() and file_path.suffix.lower() in self.SUPPORTED_FORMATS:
                self.images.append(file_path)
        
        self.images.sort()
        
        if not self.images:
            logger.error(f"No images found in {self.images_dir}")
            sys.exit(1)
        
        logger.info(f"Found {len(self.images)} images")
        for i, img in enumerate(self.images):
            logger.info(f"  {i+1}. {img.name}")
    
    def init_pygame(self):
        """Initialize pygame and set up the display."""
        try:
            pygame.init()
            
            # Get screen resolution
            info = pygame.display.Info()
            screen_width = info.current_w
            screen_height = info.current_h
            
            logger.info(f"Screen resolution: {screen_width}x{screen_height}")
            
            # Create fullscreen surface
            self.display = pygame.display.set_mode(
                (screen_width, screen_height),
                pygame.FULLSCREEN
            )
            pygame.display.set_caption("Wallpaper Show")
            
            logger.info("Display initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize display: {e}")
            sys.exit(1)
    
    def scale_image(self, image_path, screen_width, screen_height):
        """
        Load and scale image to fit screen while maintaining aspect ratio.
        
        Args:
            image_path: Path to the image file
            screen_width: Screen width in pixels
            screen_height: Screen height in pixels
            
        Returns:
            Pygame surface with the scaled image
        """
        try:
            # Open image with PIL
            pil_image = Image.open(image_path)
            
            # Calculate aspect ratios
            img_aspect = pil_image.width / pil_image.height
            screen_aspect = screen_width / screen_height
            
            # Scale to fit screen
            if img_aspect > screen_aspect:
                # Image is wider
                new_width = screen_width
                new_height = int(screen_width / img_aspect)
            else:
                # Image is taller
                new_height = screen_height
                new_width = int(screen_height * img_aspect)
            
            pil_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Convert PIL image to pygame surface
            pygame_image = pygame.image.fromstring(
                pil_image.tobytes(),
                pil_image.size,
                pil_image.mode
            )
            
            return pygame_image, (new_width, new_height)
        except Exception as e:
            logger.error(f"Failed to load image {image_path}: {e}")
            return None, None
    
    def display_image(self, image_path):
        """Display an image on the fullscreen display."""
        info = pygame.display.Info()
        screen_width = info.current_w
        screen_height = info.current_h
        
        pygame_image, size = self.scale_image(image_path, screen_width, screen_height)
        
        if pygame_image is None:
            return
        
        # Fill screen with black
        self.display.fill((0, 0, 0))
        
        # Center the image
        x = (screen_width - size[0]) // 2
        y = (screen_height - size[1]) // 2
        self.display.blit(pygame_image, (x, y))
        
        pygame.display.flip()
        logger.info(f"Displaying: {image_path.name}")
    
    def handle_events(self):
        """Handle pygame events (keyboard input, window close)."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_RIGHT:
                    # Next image
                    self.current_index = (self.current_index + 1) % len(self.images)
                    return True  # Force image change
                elif event.key == pygame.K_LEFT:
                    # Previous image
                    self.current_index = (self.current_index - 1) % len(self.images)
                    return True  # Force image change
        
        return False
    
    def run(self):
        """Main application loop."""
        logger.info("Starting wallpaper show")
        
        self.load_images()
        self.init_pygame()
        
        clock = pygame.time.Clock()
        start_time = time.time()
        
        try:
            while self.running:
                # Check for keyboard input
                force_change = self.handle_events()
                
                # Display current image
                self.display_image(self.images[self.current_index])
                
                if force_change:
                    start_time = time.time()
                elif time.time() - start_time >= self.duration:
                    # Move to next image
                    self.current_index = (self.current_index + 1) % len(self.images)
                    start_time = time.time()
                
                # Control frame rate
                clock.tick(30)  # 30 FPS
        
        except KeyboardInterrupt:
            logger.info("Application interrupted by user")
        except Exception as e:
            logger.error(f"Error during execution: {e}", exc_info=True)
        finally:
            pygame.quit()
            logger.info("Application closed")


def load_config():
    """Load configuration from file if it exists."""
    config_path = os.path.expanduser('~/.config/wallpaper_show/config.ini')
    config = {
        'images_dir': os.path.expanduser('~/Pictures'),
        'duration': 10,
        'recursive': False,
    }
    
    if os.path.exists(config_path):
        try:
            import configparser
            parser = configparser.ConfigParser()
            parser.read(config_path)
            
            if parser.has_section('wallpaper_show'):
                if parser.has_option('wallpaper_show', 'images_dir'):
                    config['images_dir'] = parser.get('wallpaper_show', 'images_dir')
                if parser.has_option('wallpaper_show', 'duration'):
                    config['duration'] = parser.getint('wallpaper_show', 'duration')
                if parser.has_option('wallpaper_show', 'recursive'):
                    config['recursive'] = parser.getboolean('wallpaper_show', 'recursive')
        except Exception as e:
            logger.warning(f"Failed to load config: {e}")
    
    return config


if __name__ == '__main__':
    config = load_config()
    app = WallpaperShow(
        images_dir=config['images_dir'],
        duration=config['duration'],
        recursive=config['recursive']
    )
    app.run()
