#!/usr/bin/env bash
set +x
set -euo pipefail
umask 077

display=${DISPLAY:-}
# Normalize the local unix:N spelling before validating the display.
display=${display#unix}
if [[ ! $display =~ ^:([0-9]+)([.][0-9]+)?$ ]]; then
    printf 'Set DISPLAY to a local XWayland display, such as :0.\n' >&2
    exit 1
fi
display_number=${BASH_REMATCH[1]}
socket="/tmp/.X11-unix/X${display_number}"
host_auth=${XAUTHORITY:-${HOME:-}/.Xauthority}

if [[ ! -S $socket || ! -f $host_auth || ! -r $host_auth ]]; then
    printf 'A local X11 socket and readable host Xauthority file are required.\n' >&2
    exit 1
fi

# Use one numeric ID for both fields, distinct from the host user and groups.
host_uid=$(id -u)
host_gid=$(id -g)
host_groups=$(id -G)
app_id=10001
while [[ $app_id == "$host_uid" || $app_id == "$host_gid" ||
    " $host_groups " == *" $app_id "* ]]; do
    ((app_id += 1))
done
app_identity=$app_id:$app_id

socket_gid=$(stat -Lc '%g' -- "$socket")
host_name=$(hostname)
auth_dir=$(mktemp -d /tmp/kata-app-xauth.XXXXXXXX)
trap 'rm -rf -- "$auth_dir"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
auth_file="$auth_dir/Xauthority"
: > "$auth_file"

hex() {
    printf '%s' "$1" | od -An -v -tx1 | tr -d ' \n'
}

# Read all entries: XWayland can store a matching FamilyLocal cookie with
# an empty display field, which a display-specific lookup can miss.
if ! selected_record=$(
    xauth -q -f "$host_auth" nlist 2>/dev/null |
        LC_ALL=C awk -v host="$(hex "$host_name")" -v display="$(hex "$display_number")" '
            BEGIN {
                host_length = sprintf("%04x", length(host) / 2)
                display_length = sprintf("%04x", length(display) / 2)
                protocol = "4d49542d4d414749432d434f4f4b49452d31"
            }
            $1 == "0100" && tolower($2) == host_length && tolower($3) == host {
                if (NF == 8 && $4 == "0000") {
                    offset = 0
                } else if (NF == 9 && tolower($4) == display_length && $5 == display) {
                    offset = 1
                } else {
                    next
                }
                cookie = $(8 + offset)
                if ($(5 + offset) == "0012" && tolower($(6 + offset)) == protocol &&
                    $(7 + offset) == "0010" && length(cookie) == 32 &&
                    cookie ~ /^[[:xdigit:]]+$/) {
                    selected = cookie
                    matches++
                }
            }
            END {
                if (matches != 1) exit 1
                printf "0100 %s %s %s %s 0012 %s 0010 %s\n",
                    host_length, host, display_length, display, protocol, selected
            }
        '
); then
    printf 'Could not provision a unique local X11 authorization record.\n' >&2
    exit 1
fi
if ! builtin printf '%s\n' "$selected_record" |
    xauth -q -f "$auth_file" nmerge - >/dev/null 2>&1; then
    printf 'Could not write the temporary X11 authorization file.\n' >&2
    exit 1
fi
unset selected_record
if [[ ! -s $auth_file ]]; then
    printf 'The temporary X11 authorization file is empty.\n' >&2
    exit 1
fi
chmod 600 "$auth_file"

# Keep the private copy readable only by an identity that is not the host
# desktop user. Confine the ownership handoff to this one file.
container_auth=/run/kata-display.xauth
if ! docker run --rm --network none --ipc private --read-only \
    --user 0:0 --cap-drop ALL --cap-add CHOWN --security-opt no-new-privileges \
    --mount "type=bind,source=$auth_file,target=$container_auth" \
    --entrypoint /usr/bin/chown kata-app "$app_identity" "$container_auth"; then
    printf 'Could not assign the temporary X11 authorization to the application user.\n' >&2
    exit 1
fi

# Match the FamilyLocal record without turning it into a wildcard.
# The socket's group grants connect permission without sharing the host UID.
docker run --rm --network none --ipc private --user "$app_identity" \
    --group-add "$socket_gid" \
    --cap-drop ALL --security-opt no-new-privileges \
    --hostname "$host_name" \
    -e "DISPLAY=$display" -e "XAUTHORITY=$container_auth" -e HOME=/tmp \
    --mount "type=bind,source=$socket,target=$socket,readonly" \
    --mount "type=bind,source=$auth_file,target=$container_auth,readonly" \
    kata-app
