#!/usr/bin/env bash
# Run ON the VCM once (as cg402). Grants passwordless restart/status only for
# the PortfolioLab systemd unit so GitLab CI can deploy non-interactively.

set -euo pipefail

USER_NAME="$(id -un)"
if [[ "$USER_NAME" != "cg402" ]]; then
  echo "Warning: commands below grant rights to user cg402; current user is $USER_NAME."
fi

TMP_FILE="$(mktemp)"
cat >"$TMP_FILE" <<'EOF'
cg402 ALL=(root) NOPASSWD: /usr/bin/systemctl restart portfoliolab
cg402 ALL=(root) NOPASSWD: /usr/bin/systemctl status portfoliolab
cg402 ALL=(root) NOPASSWD: /usr/bin/systemctl status portfoliolab --no-pager
EOF

sudo install -m 440 "$TMP_FILE" /etc/sudoers.d/portfoliolab-ci
rm -f "$TMP_FILE"

sudo visudo -cf /etc/sudoers.d/portfoliolab-ci
echo "Installed /etc/sudoers.d/portfoliolab-ci"
