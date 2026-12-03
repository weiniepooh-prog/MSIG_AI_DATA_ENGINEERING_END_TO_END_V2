#!/usr/bin/env bash
# Native (no-Docker) observability stack: exporter + Prometheus + Grafana as project-local processes.
# Usage: bash 13_Infrastructure/native/observability.sh start|stop|status
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
RT="$ROOT/13_Infrastructure/runtime"; PIDS="$RT/pids"; mkdir -p "$PIDS" "$RT/logs" "$RT/prometheus" "$RT/grafana"
set -a; source "$ROOT/.env"; set +a

start_one() { # name, command...
  local name=$1; shift
  if [[ -f "$PIDS/$name.pid" ]] && kill -0 "$(cat "$PIDS/$name.pid")" 2>/dev/null; then echo "$name already running"; return; fi
  nohup "$@" > "$RT/logs/$name.out" 2>&1 & echo $! > "$PIDS/$name.pid"; echo "started $name (pid $(cat "$PIDS/$name.pid"))"
}

case "${1:-status}" in
  start)
    cd "$ROOT"
    start_one exporter "$ROOT/.venv/bin/python" -m msig_de.exporter
    start_one prometheus prometheus --config.file="$ROOT/13_Infrastructure/prometheus/prometheus.yml" \
      --storage.tsdb.path="$RT/prometheus" --web.listen-address=127.0.0.1:9090 --web.enable-lifecycle
    # Grafana home: GRAFANA_HOME env > Homebrew (macOS) > Linux/WSL package default
    if [[ -n "${GRAFANA_HOME:-}" ]]; then GF_HOME="$GRAFANA_HOME"
    elif command -v brew >/dev/null 2>&1 && brew --prefix grafana >/dev/null 2>&1; then GF_HOME="$(brew --prefix grafana)/share/grafana"
    else GF_HOME="/usr/share/grafana"; fi
    GRAFANA_BIN="$(command -v grafana || command -v grafana-server)"
    export GF_PATHS_PROVISIONING="$ROOT/13_Infrastructure/grafana/provisioning" GF_PATHS_DATA="$RT/grafana" \
      GF_PATHS_LOGS="$RT/logs" GF_PATHS_PLUGINS="$RT/grafana/plugins" GF_SERVER_HTTP_ADDR=127.0.0.1 \
      GF_SERVER_HTTP_PORT=3000 GF_SECURITY_ADMIN_PASSWORD="$GRAFANA_ADMIN_PASSWORD" \
      GF_AUTH_ANONYMOUS_ENABLED=true GF_AUTH_ANONYMOUS_ORG_ROLE=Viewer GF_ANALYTICS_REPORTING_ENABLED=false \
      GF_ANALYTICS_CHECK_FOR_UPDATES=false GF_NEWS_NEWS_FEED_ENABLED=false \
      PROMETHEUS_URL=http://localhost:9090 GRAFANA_PG_HOST=localhost:5432 GRAFANA_PG_DB="${LOCAL_DB_NAME:-msig_ai_de}" \
      GRAFANA_DASHBOARDS_DIR="$ROOT/13_Infrastructure/grafana/dashboards"
    if [[ "$(basename "$GRAFANA_BIN")" == "grafana" ]]; then start_one grafana "$GRAFANA_BIN" server --homepath "$GF_HOME"
    else start_one grafana "$GRAFANA_BIN" --homepath "$GF_HOME"; fi
    ;;
  stop)
    for n in grafana prometheus exporter; do
      if [[ -f "$PIDS/$n.pid" ]]; then kill "$(cat "$PIDS/$n.pid")" 2>/dev/null && echo "stopped $n" || true; rm -f "$PIDS/$n.pid"; fi
    done ;;
  status)
    for u in "exporter http://127.0.0.1:9108/metrics" "prometheus http://127.0.0.1:9090/-/healthy" "grafana http://127.0.0.1:3000/api/health"; do
      set -- $u; code=$(curl -s -o /dev/null -w "%{http_code}" "$2" || true); echo "$1: HTTP $code ($2)"; done ;;
esac
