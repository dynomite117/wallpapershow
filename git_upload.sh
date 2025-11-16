#!/usr/bin/env bash
# Helper script to initialize git repo and push to GitHub
# Usage:
#   1. Install git on your system
#   2. Run: ./git_upload.sh https://github.com/USERNAME/wallpapershow.git

set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "Usage: $0 <git_remote_url>"
  echo "Example: $0 https://github.com/USERNAME/wallpapershow.git"
  exit 1
fi

REMOTE_URL="$1"

# Ensure script runs in project dir
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check for git
if ! command -v git >/dev/null 2>&1; then
  echo "git is not installed. Please install git and re-run this script."
  exit 2
fi

# Initialize repo if needed
if [ ! -d ".git" ]; then
  git init
  echo "Initialized empty Git repository"
fi

# Configure user if not set
if ! git config user.name >/dev/null 2>&1 || [ -z "$(git config user.name)" ]; then
  echo "Git user.name is not set. Please run: git config --global user.name \"Your Name\""
fi
if ! git config user.email >/dev/null 2>&1 || [ -z "$(git config user.email)" ]; then
  echo "Git user.email is not set. Please run: git config --global user.email \"you@example.com\""
fi

# Add files and commit
git add .
if git diff --cached --quiet; then
  echo "No changes to commit"
else
  git commit -m "Initial commit: Raspberry Pi wallpaper cycling application"
  echo "Committed files"
fi

# Add remote and push
if git remote get-url origin >/dev/null 2>&1; then
  echo "Remote 'origin' already exists. Updating URL to $REMOTE_URL"
  git remote set-url origin "$REMOTE_URL"
else
  git remote add origin "$REMOTE_URL"
  echo "Added remote origin: $REMOTE_URL"
fi

# Ensure main branch name
git branch -M main || true

# Push
echo "Pushing to remote..."
git push -u origin main

echo "Done. If the push failed due to authentication, configure your Git credentials or use SSH remote." 
