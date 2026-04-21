#!/usr/bin/env bash
# Promote an existing PortfolioLab user to role='admin'.
#
# Usage (run ON the VM, from the app dir):
#     ./deploy/promote-admin.sh ta-admin@duke.edu
#
# The account must already exist (register it once via /register in the
# browser first). This script only flips the role column; it does NOT
# create users, set passwords, or reveal credentials.

set -euo pipefail

DB_DEFAULT="data/portfoliolab.db"
DB_PATH="${DB_PATH:-$DB_DEFAULT}"

if [[ $# -lt 1 ]]; then
  cat <<'USAGE' >&2
Usage: ./deploy/promote-admin.sh <email>
       DB_PATH=path/to/portfoliolab.db ./deploy/promote-admin.sh <email>

Promotes the user whose email matches <email> to role='admin'.
The email match is exact and case-sensitive.
USAGE
  exit 2
fi

EMAIL="$1"

if ! command -v sqlite3 >/dev/null 2>&1; then
  echo "error: sqlite3 CLI is not installed. Install with: sudo apt install -y sqlite3" >&2
  exit 1
fi

if [[ ! -f "$DB_PATH" ]]; then
  echo "error: database not found at '$DB_PATH'. Start the app once so it initializes, or set DB_PATH=..." >&2
  exit 1
fi

# Show current state.
CURRENT=$(sqlite3 "$DB_PATH" \
  "SELECT id || '|' || username || '|' || email || '|' || role || '|' || is_active
   FROM users WHERE email = '$(printf '%s' "$EMAIL" | sed "s/'/''/g")' LIMIT 1;")

if [[ -z "$CURRENT" ]]; then
  echo "error: no user found with email = $EMAIL" >&2
  echo "       hint: register the account first at /register, then re-run this script." >&2
  exit 1
fi

IFS='|' read -r UID USERNAME UEMAIL UROLE UACTIVE <<<"$CURRENT"

echo "Found user:"
echo "  id        : $UID"
echo "  username  : $USERNAME"
echo "  email     : $UEMAIL"
echo "  role      : $UROLE"
echo "  is_active : $UACTIVE"

if [[ "$UROLE" == "admin" ]]; then
  echo
  echo "Already an admin. Nothing to do."
  exit 0
fi

if [[ "$UACTIVE" != "1" ]]; then
  echo
  echo "warning: user is not active (is_active=$UACTIVE). They will still be promoted but will not be able to log in until reactivated in the admin panel."
fi

echo
read -r -p "Promote this user to 'admin'? [y/N] " ANSWER
case "$ANSWER" in
  y|Y|yes|YES) ;;
  *)
    echo "aborted."
    exit 0
    ;;
esac

sqlite3 "$DB_PATH" "UPDATE users SET role = 'admin' WHERE id = $UID;"

NEW_ROLE=$(sqlite3 "$DB_PATH" "SELECT role FROM users WHERE id = $UID;")
echo "done. id=$UID role is now: $NEW_ROLE"
