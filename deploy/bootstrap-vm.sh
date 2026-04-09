#!/usr/bin/env bash
# Run ON the Ubuntu VCM after your first SSH login (as cg402).
# Usage:
#   chmod +x bootstrap-vm.sh
#   ./bootstrap-vm.sh 'https://gitlab.oit.duke.edu/GROUP/REPO.git' main
#
# Installs packages, clones/updates ~/portfoliolab, venv, pip, .env with random SECRET_KEY.

set -euo pipefail

REPO_URL="${1:?Pass Git clone URL as first argument}"
BRANCH="${2:-main}"
APP_DIR="${HOME}/portfoliolab"

echo "==> apt packages (needs sudo)"
sudo apt-get update -qq
sudo apt-get install -y python3-pip python3.12-venv git

if [[ -d "$APP_DIR/.git" ]]; then
  echo "==> pull existing repo"
  git -C "$APP_DIR" fetch origin
  git -C "$APP_DIR" checkout "$BRANCH"
  git -C "$APP_DIR" pull origin "$BRANCH"
else
  echo "==> clone -> $APP_DIR"
  git clone "$REPO_URL" "$APP_DIR"
  git -C "$APP_DIR" checkout "$BRANCH"
fi

cd "$APP_DIR"

echo "==> venv + pip"
python3 -m venv .venv
# shellcheck source=/dev/null
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "==> .env"
if [[ ! -f .env ]]; then
  cp .env.example .env
fi
mkdir -p data
if ! grep -qE '^SECRET_KEY=.+' .env; then
  KEY="$(openssl rand -hex 32)"
  if grep -q '^SECRET_KEY=' .env; then
    sed -i "s/^SECRET_KEY=.*/SECRET_KEY=$KEY/" .env
  else
    echo "SECRET_KEY=$KEY" >> .env
  fi
fi

echo ""
echo "Done. Next:"
echo "  1) Edit optional keys:  nano $APP_DIR/.env"
echo "  2) Smoke test:           cd $APP_DIR && source .venv/bin/activate && gunicorn --bind 0.0.0.0:5000 --workers 2 run:app"
echo "  3) systemd:              $APP_DIR/deploy/install-systemd.sh"
echo ""
