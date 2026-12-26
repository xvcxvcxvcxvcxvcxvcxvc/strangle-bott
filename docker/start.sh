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

# Load the built-in feature cogs on every start. Unloading one with [p]unload only lasts
# until the next restart; remove it from this list to keep it off.
exec redbot red --no-prompt --prefix "${RED_PREFIX:-!}" \
    --load-cogs admin alias audio cleanup customcom downloader economy filter general image \
    mod modlog mutes permissions reports slash streams trivia warnings
