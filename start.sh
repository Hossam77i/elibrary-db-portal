#!/usr/bin/env bash
set -e

BASE="/home/aclies/elibrary"
SOCK="$BASE/mariadb-run/mysqld.sock"
PIDFILE="$BASE/mariadb-run/mysqld.pid"

# Start MariaDB if it is not already running
if [ ! -S "$SOCK" ] || ! mariadb-admin --no-defaults --socket="$SOCK" -u root ping >/dev/null 2>&1; then
  echo "Starting MariaDB..."
  mkdir -p "$BASE/mariadb-run"
  /usr/sbin/mariadbd \
    --no-defaults \
    --datadir="$BASE/mariadb-data" \
    --socket="$SOCK" \
    --pid-file="$PIDFILE" \
    --bind-address=127.0.0.1 \
    --port=3306 \
    --skip-name-resolve \
    >"$BASE/mariadb-run/mariadb.log" 2>&1 &

  for _ in $(seq 1 30); do
    if mariadb-admin --no-defaults --socket="$SOCK" -u root ping >/dev/null 2>&1; then
      break
    fi
    sleep 0.5
  done
fi

echo "MariaDB is ready on 127.0.0.1:3306"
echo "Starting E-Library Web UI on http://127.0.0.1:5000 ..."
exec python3 "$BASE/app.py"
