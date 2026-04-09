#!/usr/bin/env bash
# Run ON the VCM (as cg402). Installs systemd unit for ~/portfoliolab. Needs sudo.

set -euo pipefail
APP_DIR="${HOME}/portfoliolab"
UNIT_SRC="${APP_DIR}/deploy/portfoliolab.service.cg402.example"
UNIT_DST="/etc/systemd/system/portfoliolab.service"

if [[ ! -f "$UNIT_SRC" ]]; then
  echo "Missing $UNIT_SRC — run from cloned repo."
  exit 1
fi

# Adjust paths in a temp file if home is not /home/cg402
USER_NAME="$(id -un)"
if [[ "$USER_NAME" != "cg402" ]]; then
  echo "Warning: unit file assumes user cg402; you are $USER_NAME"
  echo "Edit $UNIT_SRC copies manually: User= and paths."
fi

sudo cp "$UNIT_SRC" "$UNIT_DST"
sudo systemctl daemon-reload
sudo systemctl enable portfoliolab
sudo systemctl restart portfoliolab
sudo systemctl status portfoliolab --no-pager

echo ""
echo "Browser: http://$(hostname -f):5000/"
echo "Logs:    journalctl -u portfoliolab -e"
