#!/bin/bash
set -euo pipefail
cd /geyser-data

# The Floodgate key is the server's own (its volume, config/floodgate/key.pem),
# copied here once. Without it Geyser cannot vouch for Bedrock players and the
# server, under online-mode, refuses them all.
if [ ! -s key.pem ]; then
  echo "No key.pem in /geyser-data: copy the server's config/floodgate/key.pem here." >&2
  exit 1
fi

# The extension jar is image content: replaced every boot so a rebuild takes
# effect. Its folder (sign-in, player history, config) is state and stays.
mkdir -p extensions
cp /geyser/extensions/*.jar extensions/

# Templated only if missing, so Geyser's own runtime edits survive a restart.
# Keys left out take Geyser's defaults.
if [ ! -f config.yml ]; then
  ADVERTISE="[]"
  [ -n "${ADVERTISE_ADDRESS:-}" ] && ADVERTISE="[${ADVERTISE_ADDRESS}]"
  cat > config.yml <<YAML
bedrock:
  address: 0.0.0.0
  port: ${BEDROCK_PORT:-19132}
  transport: nethernet
  signaling:
    mode: builtin
    advertise-addresses: ${ADVERTISE}
java:
  address: ${JAVA_ADDRESS:-127.0.0.1}
  port: ${JAVA_PORT:-25565}
  auth-type: floodgate
motd:
  passthrough-motd: true
  passthrough-player-counts: true
gameplay:
  server-name: ${SERVER_NAME:-EVOKE Prosperity}
log-player-ip-addresses: false
enable-metrics: false
advanced:
  floodgate-key-file: key.pem
YAML
fi

exec java -Xmx${JAVA_MAX_MEMORY:-1G} -jar /geyser/Geyser-Standalone.jar --nogui
