#!/bin/bash
# Installation script for Raspberry Pi Wallpaper Show

set -e

echo "Installing Raspberry Pi Wallpaper Show..."

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo "This script must be run as root (use: sudo ./install.sh)"
   exit 1
fi

# Get the Pi username (default to 'pi')
PI_USER="${SUDO_USER:-pi}"
echo "Installing for user: $PI_USER"

# Get the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Copy main script to /usr/local/bin
echo "Installing main application..."
cp "$SCRIPT_DIR/wallpaper_show.py" /usr/local/bin/wallpaper_show
chmod +x /usr/local/bin/wallpaper_show

# Create config directory
echo "Creating configuration directory..."
CONFIG_DIR="/home/$PI_USER/.config/wallpaper_show"
mkdir -p "$CONFIG_DIR"
chown $PI_USER:$PI_USER "$CONFIG_DIR"

# Copy example config if it doesn't exist
if [[ ! -f "$CONFIG_DIR/config.ini" ]]; then
    cp "$SCRIPT_DIR/config.ini.example" "$CONFIG_DIR/config.ini"
    chown $PI_USER:$PI_USER "$CONFIG_DIR/config.ini"
    echo "Created config file at $CONFIG_DIR/config.ini"
fi

# Install systemd service
echo "Installing systemd service..."
cp "$SCRIPT_DIR/wallpaper-show.service" /etc/systemd/system/

# Update service file to use correct user
sed -i "s/User=pi/User=$PI_USER/" /etc/systemd/system/wallpaper-show.service
sed -i "s|/home/pi|/home/$PI_USER|" /etc/systemd/system/wallpaper-show.service

# Enable the service
echo "Enabling autostart..."
systemctl daemon-reload
systemctl enable wallpaper-show.service

echo ""
echo "Installation complete!"
echo ""
echo "Next steps:"
echo "1. Add your images to: /home/$PI_USER/Pictures"
echo "2. Configure settings in: $CONFIG_DIR/config.ini"
echo "3. Start the service with: sudo systemctl start wallpaper-show"
echo "4. View logs with: journalctl -u wallpaper-show -f"
echo ""
echo "The service will automatically start on boot."
