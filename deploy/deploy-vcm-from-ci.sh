#!/usr/bin/env bash
# Run ON the VCM over SSH from GitLab CI.
# Expects:
#   VCM_APP_DIR        default /home/cg402/portfoliolab
#   VCM_DEPLOY_BRANCH  default main

set -euo pipefail

APP_DIR="${VCM_APP_DIR:-/home/cg402/portfoliolab}"
BRANCH="${VCM_DEPLOY_BRANCH:-main}"

if [[ ! -d "$APP_DIR/.git" ]]; then
  echo "Missing git checkout at $APP_DIR. Bootstrap the VM first."
  exit 1
fi

echo "==> Deploy branch: $BRANCH"
echo "==> App dir:       $APP_DIR"

git -C "$APP_DIR" fetch origin "$BRANCH"
git -C "$APP_DIR" checkout "$BRANCH"
git -C "$APP_DIR" pull --ff-only origin "$BRANCH"

cd "$APP_DIR"

if [[ ! -d .venv ]]; then
  echo "Missing .venv in $APP_DIR. Run deploy/bootstrap-vm.sh once on the VM."
  exit 1
fi

# shellcheck source=/dev/null
source .venv/bin/activate
pip install -r requirements.txt
mkdir -p data

# `sudo -n` fails fast if the one-time sudoers setup has not been done.
sudo -n /usr/bin/systemctl restart portfoliolab
sudo -n /usr/bin/systemctl status portfoliolab --no-pager

# Gunicorn can take a couple of seconds to bind port 5000 after systemctl
# returns, so retry the health check for up to ~30s before giving up.
for i in $(seq 1 30); do
  if curl -fsS -I http://127.0.0.1:5000 >/dev/null 2>&1; then
    echo "==> Health check passed on http://127.0.0.1:5000 (after ${i}s)"
    exit 0
  fi
  sleep 1
done

echo "==> Health check FAILED: gunicorn did not answer on 127.0.0.1:5000 within 30s"
sudo -n /usr/bin/systemctl status portfoliolab --no-pager || true
exit 1
