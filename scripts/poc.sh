#!/usr/bin/env bash
# tiny, colorful POC runner (no .env, minimal checks)
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")"/.. && pwd)"
cd "$ROOT_DIR"

LOG_DIR="$ROOT_DIR/logs"
PID_DIR="$ROOT_DIR/.pids"
VENV_DIR="$ROOT_DIR/.venv"

# 🎨 colors
BOLD="\033[1m"; CYAN="\033[36m"; GREEN="\033[32m"; YELLOW="\033[33m"; RED="\033[31m"; NC="\033[0m"
say() { printf "${BOLD}${CYAN}➜${NC} %b\n" "$*"; }

install() {
  say "📦 Installing deps (FastAPI, Uvicorn, Motor, PyZeebe, Protobuf) ..."
  python3 -m venv "$VENV_DIR"
  source "$VENV_DIR/bin/activate"
  pip install --upgrade pip wheel
  pip install fastapi "uvicorn[standard]" motor pyzeebe "protobuf==6.31.1"
  pip freeze > requirements.txt
  say "✅ Done."
}

run_api() {
  say "🚀 API starting at ${GREEN}http://localhost:8000${NC} (Ctrl+C to stop)"
  # shellcheck disable=SC1091
  source "$VENV_DIR/bin/activate"
  uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
}

run_worker() {
  say "🛠️  Zeebe worker starting (Ctrl+C to stop)"
  # shellcheck disable=SC1091
  source "$VENV_DIR/bin/activate"
  python -m app.camunda.zeebe_worker
}

deploy() {
  say "🗺️  Deploying BPMN ..."
  source "$VENV_DIR/bin/activate"
  PYTHONPATH="$ROOT_DIR" python -m scripts.deploy_bpmn
  say "✅ Deployed."
}

up() {
  mkdir -p "$LOG_DIR" "$PID_DIR"
  # shellcheck disable=SC1091
  source "$VENV_DIR/bin/activate"

  say "🟢 API → background"
  nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload \
    > "$LOG_DIR/api.log" 2>&1 & echo $! > "$PID_DIR/api.pid"

  say "🟢 Worker → background"
  nohup python -m app.camunda.zeebe_worker \
    > "$LOG_DIR/worker.log" 2>&1 & echo $! > "$PID_DIR/worker.pid"

  say "📜 Logs: ${YELLOW}$LOG_DIR${NC}   🔢 PIDs: ${YELLOW}$PID_DIR${NC}"
}

down() {
  say "🛑 Stopping background services"
  kill "$(cat "$PID_DIR/api.pid" 2>/dev/null)"    2>/dev/null || true
  kill "$(cat "$PID_DIR/worker.pid" 2>/dev/null)" 2>/dev/null || true
  rm -f "$PID_DIR"/{api,worker}.pid 2>/dev/null || true
  say "✅ Stopped."
}

status() {
  printf "${BOLD}💡 Status${NC}\n"
  for s in api worker; do
    if [[ -f "$PID_DIR/$s.pid" ]]; then
      pid=$(cat "$PID_DIR/$s.pid")
      if ps -p "$pid" > /dev/null 2>&1; then
        printf "  ${GREEN}✔${NC} %s running (PID %s)\n" "$s" "$pid"
      else
        printf "  ${YELLOW}!${NC} %s pid file exists but not running\n" "$s"
      fi
    else
      printf "  ${RED}✖${NC} %s not running\n" "$s"
    fi
  done
}

health() {
  say "🩺 GET /health"
  curl -sS http://localhost:8000/health || true
  echo
}


camunda_up_min() {
  say "🧊 Starting Zeebe (minimal) on ${GREEN}localhost:26500${NC} ..."
  docker compose -f camunda-min.yml up -d
  say "✅ Zeebe is up. Try: ${YELLOW}make deploy${NC}"
}

camunda_down_min() {
  say "🧹 Stopping Zeebe (minimal) ..."
  docker compose -f camunda-min.yml down -v
  say "✅ Stopped."
}

help() {
  cat <<EOF
${BOLD}✨ POC runner (no .env) ✨${NC}
  ./scripts/poc.sh install          # create venv + install deps
  ./scripts/poc.sh deploy           # deploy BPMN
  ./scripts/poc.sh camunda-up-min      #Starting Camunda Docker Containers
  ./scripts/poc.sh camunda-down-min   #Stopping Camunda Docker Containers
  ./scripts/poc.sh run-api          # foreground API
  ./scripts/poc.sh run-worker       # foreground Zeebe worker
  ./scripts/poc.sh up               # API + worker in background
  ./scripts/poc.sh down             # stop background services
  ./scripts/poc.sh status           # show simple status
  ./scripts/poc.sh health           # curl /health
EOF
}


cmd="${1:-help}"
shift || true
case "$cmd" in
  install) install ;;
  deploy) deploy ;;
  run-api) run_api ;;
  run-worker) run_worker ;;
  up) up ;;
  down) down ;;
  status) status ;;
  health) health ;;
  camunda-up-min) camunda_up_min;;
  camunda-down-min) camunda_down_min;;
  *) help ;;
esac
