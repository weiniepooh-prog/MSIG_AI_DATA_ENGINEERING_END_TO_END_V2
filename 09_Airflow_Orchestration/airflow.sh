#!/usr/bin/env bash
# Native Apache Airflow 2.10.5 (LocalExecutor) with a SEPARATE metadata database (airflow_meta).
# Usage: bash 09_Airflow_Orchestration/airflow.sh install|init|start|stop|status   (macOS, Linux, Windows via WSL2)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
set -a; source "$ROOT/.env"; set +a
export AIRFLOW_HOME="$ROOT/09_Airflow_Orchestration/airflow_home"
export MSIG_PROJECT_ROOT="$ROOT"
# macOS: forked gunicorn/LocalExecutor workers crash (SIGSEGV) in ObjC runtime / system proxy lookup
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES NO_PROXY="*" no_proxy="*" PGGSSENCMODE=disable
export AIRFLOW__WEBSERVER__WORKERS=2
export AIRFLOW__CORE__MP_START_METHOD=fork   # macOS defaults to spawn; LocalExecutor workers need fork
DBUSER="${LOCAL_DB_USER:-$(whoami)}"; DBHOST="${LOCAL_DB_HOST:-localhost}"; DBPORT="${LOCAL_DB_PORT:-5432}"
DBNAME="${LOCAL_DB_NAME:-msig_ai_de}"
urlq() { python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1],safe=""))' "$1"; }
if [[ -n "${LOCAL_DB_PASSWORD:-}" ]]; then DBAUTH="${DBUSER}:$(urlq "$LOCAL_DB_PASSWORD")"; export PGPASSWORD="$LOCAL_DB_PASSWORD"; else DBAUTH="$DBUSER"; fi
export AIRFLOW__DATABASE__SQL_ALCHEMY_CONN="postgresql+psycopg2://${DBAUTH}@${DBHOST}:${DBPORT}/airflow_meta"
export AIRFLOW__CORE__EXECUTOR=LocalExecutor
export AIRFLOW__CORE__DAGS_FOLDER="$ROOT/09_Airflow_Orchestration/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__CORE__PARALLELISM=8
export AIRFLOW__CORE__DAGS_ARE_PAUSED_AT_CREATION=True
export AIRFLOW__WEBSERVER__WEB_SERVER_HOST=127.0.0.1
export AIRFLOW__WEBSERVER__WEB_SERVER_PORT=8080
export AIRFLOW__SCHEDULER__DAG_DIR_LIST_INTERVAL=30
export AIRFLOW__API__AUTH_BACKENDS="airflow.api.auth.backend.basic_auth,airflow.api.auth.backend.session"
# Airflow Connection via environment variable (read-only monitoring login; password never in DAG code)
export AIRFLOW_CONN_MSIG_MONITORING_DB="postgresql://${GRAFANA_PG_USER}:$(urlq "$GRAFANA_PG_PASSWORD")@${DBHOST}:${DBPORT}/${DBNAME}"
AF="$ROOT/.venv-airflow/bin/airflow"; PIDS="$AIRFLOW_HOME/pids"; mkdir -p "$PIDS" "$AIRFLOW_HOME/logs"

case "${1:-status}" in
  install)   # separate virtualenv with the official constraints file (Airflow pins its own dependencies)
    PYBIN="${PYTHON:-python3.11}"
    "$PYBIN" -m venv "$ROOT/.venv-airflow"
    "$ROOT/.venv-airflow/bin/pip" install -q -U pip
    "$ROOT/.venv-airflow/bin/pip" install "apache-airflow[postgres]==2.10.5" --constraint \
      https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.11.txt
    echo "installed .venv-airflow" ;;
  init)
    if [[ "$(uname)" == "Darwin" ]]; then   # see macos_workaround/setproctitle_shim.py
      SP="$("$ROOT/.venv-airflow/bin/python" -c 'import sysconfig;print(sysconfig.get_paths()["purelib"])')"
      "$ROOT/.venv-airflow/bin/pip" uninstall -y -q setproctitle 2>/dev/null || true
      cp "$ROOT/09_Airflow_Orchestration/macos_workaround/setproctitle_shim.py" "$SP/setproctitle.py"
      cp "$ROOT/09_Airflow_Orchestration/macos_workaround/msig_macos_fork.py" "$SP/msig_macos_fork.py"
      echo "import msig_macos_fork" > "$SP/msig_macos_fork.pth"   # .pth import lines run at interpreter start
    fi
    PGC=(-h "$DBHOST" -p "$DBPORT" -U "$DBUSER")
    psql "${PGC[@]}" -d postgres -tc "SELECT 1 FROM pg_database WHERE datname='airflow_meta'" | grep -q 1 || createdb "${PGC[@]}" airflow_meta
    "$AF" db migrate
    "$AF" users list 2>/dev/null | grep -q admin || "$AF" users create --username admin --role Admin \
      --firstname Training --lastname Admin --email admin@example.com --password "$AIRFLOW_ADMIN_PASSWORD" ;;
  start)
    nohup "$AF" scheduler > "$AIRFLOW_HOME/logs/scheduler.out" 2>&1 & echo $! > "$PIDS/scheduler.pid"
    nohup "$AF" webserver > "$AIRFLOW_HOME/logs/webserver.out" 2>&1 & echo $! > "$PIDS/webserver.pid"
    echo "scheduler + webserver started (http://127.0.0.1:8080)" ;;
  stop)
    for n in webserver scheduler; do [[ -f "$PIDS/$n.pid" ]] && kill "$(cat "$PIDS/$n.pid")" 2>/dev/null || true; rm -f "$PIDS/$n.pid"; done
    for port in 8080 8793; do for p in $(lsof -tiTCP:$port -sTCP:LISTEN 2>/dev/null); do kill "$p" 2>/dev/null || true; done; done
    pkill -f ".venv-airflow/bin/airflow" 2>/dev/null || true; echo stopped ;;
  status)
    curl -s http://127.0.0.1:8080/health || echo "webserver not reachable" ;;
  cli) shift; "$AF" "$@" ;;
esac
