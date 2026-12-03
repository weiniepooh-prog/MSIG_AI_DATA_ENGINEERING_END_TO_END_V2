#!/usr/bin/env bash
# Register the Debezium connector with Kafka Connect (docker profile `cdc`). NOT executed on the build machine.
# Usage: bash 04_Data_Engineering_Fundamentals/streaming/cdc/register_connector.sh [http://localhost:8083]
set -euo pipefail
CONNECT="${1:-http://localhost:8083}"
DIR="$(cd "$(dirname "$0")" && pwd)"
python3 -c "import json,sys;d=json.load(open('$DIR/debezium_postgres_connector.json'));d.pop('_notes',None);print(json.dumps(d))" \
  | curl -sf -X POST -H "Content-Type: application/json" --data @- "$CONNECT/connectors"
curl -sf "$CONNECT/connectors/msig-claims-cdc/status"
