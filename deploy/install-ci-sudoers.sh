#!/usr/bin/env bash
# Run ON the VCM once (as cg402). Grants passwordless restart/status only for
# the PortfolioLab systemd unit so GitLab CI can deploy non-interactively.
#
# After installing the rule this script *also* verifies that the rule is
# actually effective -- some Duke VCM images ship with a trailing
# "cg402 ALL=(ALL) ALL" line in /etc/sudoers that is evaluated AFTER
# /etc/sudoers.d/ and silently shadows our NOPASSWD rule. If that happens,
# the script prints a clear next step instead of exiting "successfully"
# while CI keeps failing with "sudo: a password is required".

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

sudo install -m 440 -o root -g root "$TMP_FILE" /etc/sudoers.d/portfoliolab-ci
rm -f "$TMP_FILE"

sudo visudo -cf /etc/sudoers.d/portfoliolab-ci
echo "Installed /etc/sudoers.d/portfoliolab-ci"

# ---- verify the rule is actually effective -----------------------------------
echo
echo "==> Verifying NOPASSWD rule takes effect (sudo -l && sudo -n test)..."
sudo -k

if sudo -n /usr/bin/systemctl status portfoliolab --no-pager >/dev/null 2>&1; then
  echo "==> OK: 'sudo -n systemctl status portfoliolab --no-pager' works without a password."
  echo "    CI should now be able to run restart/status unattended."
  exit 0
fi

cat <<'MSG'

!! Rule installed but still NOT effective: sudo still wants a password.

This almost always means /etc/sudoers contains a trailing line like

    cg402 ALL=(ALL) ALL

placed AFTER the "@includedir /etc/sudoers.d" directive. Because sudo uses
the LAST matching rule, that blanket line overrides our NOPASSWD entries.

Fix it once with visudo and append the three NOPASSWD lines to the END of
/etc/sudoers itself (after the existing blanket line):

    sudo visudo
    # append at bottom:
    cg402 ALL=(root) NOPASSWD: /usr/bin/systemctl restart portfoliolab
    cg402 ALL=(root) NOPASSWD: /usr/bin/systemctl status portfoliolab
    cg402 ALL=(root) NOPASSWD: /usr/bin/systemctl status portfoliolab --no-pager

Then re-verify:

    sudo -k
    sudo -n /usr/bin/systemctl status portfoliolab --no-pager   # must not prompt

See deploy/VCM.md section 9.2 for background.
MSG

exit 1
