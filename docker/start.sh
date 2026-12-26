#!/bin/sh
set -e

if [ -z "$RED_TOKEN" ]; then
    echo "RED_TOKEN is not set. Add your Discord bot token as a variable on the service." >&2
    exit 1
fi

# The instance metadata lives outside the data directory, so recreate it on every start.
# Bot data in /data is left as it is; mount a volume there to keep it across deploys.
redbot-setup --no-prompt --instance-name red --data-path /data --backend json \
    --overwrite-existing-instance

exec redbot red --no-prompt --prefix "${RED_PREFIX:-!}"
