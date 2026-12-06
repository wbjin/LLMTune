#!/usr/bin/env bash
# Shared defaults for a user-owned PostgreSQL 14 instance.
PG_USER="${PG_TUNE_USER:-$(id -un)}"
if [[ "$EUID" -eq 0 || "$(id -un)" != "$PG_USER" ]]; then
  echo "Run as $PG_USER, without sudo." >&2
  exit 1
fi

PG_BIN="${PG_TUNE_BIN:-/usr/lib/postgresql/14/bin}"
if [[ ! -x "$PG_BIN/pg_ctl" && -z "${PG_TUNE_BIN:-}" ]]; then
  pg_ctl_path="$(command -v pg_ctl || true)"
  if [[ -n "$pg_ctl_path" ]]; then PG_BIN="$(dirname "$(readlink -f "$pg_ctl_path")")"; fi
fi
PG_DATA="${PG_TUNE_DATA:-$HOME/pgdata}"
PG_SOCKET="${PG_TUNE_SOCKET:-$HOME/pgsocket}"
PG_LOG="${PG_TUNE_LOG:-$HOME/postgres.log}"
PG_PORT="${PG_TUNE_PORT:-5432}"
if [[ ! "$PG_PORT" =~ ^[0-9]+$ ]] || (( PG_PORT < 1 || PG_PORT > 65535 )); then
  echo "PG_TUNE_PORT must be between 1 and 65535." >&2
  exit 1
fi
CONNECTION=(-h "$PG_SOCKET" -p "$PG_PORT" -U "$PG_USER")

for program in initdb pg_ctl psql pg_isready createdb pgbench; do
  if [[ ! -x "$PG_BIN/$program" ]]; then
    echo "Missing $PG_BIN/$program; PostgreSQL 14 must be installed first." >&2
    exit 1
  fi
done

if [[ -e "$PG_DATA" && ! -O "$PG_DATA" ]]; then
  echo "$PG_DATA must be owned by $PG_USER." >&2
  exit 1
fi
if [[ "$("$PG_BIN/pg_ctl" --version)" != pg_ctl\ \(PostgreSQL\)\ 14.* ]]; then
  echo "Expected PostgreSQL 14 tools in $PG_BIN." >&2
  exit 1
fi
