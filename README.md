# Raspberry Pi Wallpaper Show

A fullscreen image cycling application for Raspberry Pi that automatically displays wallpapers and launches on boot.

## Features

- 🖼️ Cycles through images in fullscreen
- ⚡ Automatically launches on Raspberry Pi boot
- ⏱️ Configurable display duration per image
- ⌨️ Keyboard controls (arrow keys to navigate, ESC to exit)
- 🎯 Maintains aspect ratio and centers images
- 📁 Support for multiple image formats (JPG, PNG, BMP, GIF)
- 🔄 Optional recursive subdirectory scanning
- 📝 Comprehensive logging

## Requirements

- Raspberry Pi with Raspbian/Raspberry Pi OS
- Python 3.7+
- pygame
- Pillow (PIL)

## Installation

### 1. Install Dependencies

```bash
sudo apt-get update
sudo apt-get install python3-pip python3-pygame
pip3 install pillow
```

### 2. Clone/Download the Application

```bash
cd ~/wallpapershow
```

### 3. Run the Installation Script

```bash
chmod +x install.sh
sudo ./install.sh
```

The installation script will:
- Install the main application to `/usr/local/bin/wallpaper_show`
- Create a config directory at `~/.config/wallpaper_show/`
- Set up the systemd service for autostart
- Enable the service

### 4. Add Your Images

Place your images in:
```bash
~/Pictures
```

Or specify a custom directory in the configuration file (see Configuration section).

### 5. Configure Settings (Optional)

Edit the configuration file:
```bash
nano ~/.config/wallpaper_show/config.ini
```

See Configuration section below.

### 6. Start the Service

```bash
sudo systemctl start wallpaper-show
```

The application will now start automatically on every boot!

## Configuration

Edit `~/.config/wallpaper_show/config.ini`:

```ini
[wallpaper_show]
# Directory containing images to display
images_dir = ~/Pictures

# Duration to display each image (in seconds)
duration = 10

# Search subdirectories for images (true/false)
recursive = false
```

### Configuration Options

- **images_dir**: Path to directory containing images. Supports `~` for home directory.
- **duration**: Number of seconds to display each image before moving to the next one.
- **recursive**: If `true`, searches all subdirectories for images.

## Usage

### Manual Start
```bash
python3 /usr/local/bin/wallpaper_show
```

### Keyboard Controls
- **Right Arrow** - Skip to next image
- **Left Arrow** - Go to previous image
- **ESC** - Exit application

### View Logs
```bash
journalctl -u wallpaper-show -f
```

### Stop the Service
```bash
sudo systemctl stop wallpaper-show
```

### Disable Autostart
```bash
sudo systemctl disable wallpaper-show
```

## Troubleshooting

### Images not found
Check the `images_dir` setting in your config file. Make sure the directory exists and contains supported image files.

### Application doesn't start on boot
Check the service status:
```bash
sudo systemctl status wallpaper-show
```

View detailed logs:
```bash
journalctl -u wallpaper-show -n 50
```

### Display not fullscreen
Make sure you're using a Raspberry Pi with a connected display. The application uses pygame which requires a display manager.

### Permission denied when installing
Remember to use `sudo` when running the installation script.

## Image Formats Supported

- JPEG (.jpg, .jpeg)
- PNG (.png)
- BMP (.bmp)
- GIF (.gif)

## Performance Tips

- Use images with resolutions close to your display's native resolution
- If experiencing lag, try increasing the frame rate in the config
- For large image collections, consider using the `recursive` option carefully to avoid loading too many images

## Uninstall

```bash
sudo systemctl disable wallpaper-show
sudo systemctl stop wallpaper-show
sudo rm /etc/systemd/system/wallpaper-show.service
sudo rm /usr/local/bin/wallpaper_show
sudo systemctl daemon-reload
rm -rf ~/.config/wallpaper_show
```

## License

MIT License - Feel free to modify and distribute as needed.

## Support

For issues or feature requests, refer to the logs:
```bash
tail -f ~/.wallpaper_show.log
journalctl -u wallpaper-show -f
```
