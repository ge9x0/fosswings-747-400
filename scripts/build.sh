#!/usr/bin/env bash
# Builds an MSFS 2024 project without opening the simulator.
pgrep -f 'FlightSimulator2024.exe' >/dev/null && { echo "MSFS is running, close it first"; exit 1; }
export STEAM_COMPAT_DATA_PATH=/mnt/ssd2/msfs-ndertues WINEDLLOVERRIDES="msxml6=n,b" STEAM_COMPAT_CLIENT_INSTALL_PATH="$HOME/.local/share/Steam"
export SteamAppId=2537590 SteamGameId=2537590 STEAM_COMPAT_APP_ID=2537590 WINEDEBUG="${WD:--all}"
export STEAM_COMPAT_INSTALL_PATH=/mnt/ssd2/SteamLibrary/steamapps/common/MSFS2024
W="Z:$(echo "$HOME/Projects/fosswings-747-400/$1" | tr / '\\')"
LOG="$STEAM_COMPAT_DATA_PATH/pfx/drive_c/users/steamuser/AppData/Roaming/Microsoft Flight Simulator 2024/BuilderLogError.txt"
: > "$LOG" || { echo "The SDK log is not writable. Build not started." >&2; exit 1; }
cd "$HOME/Apps/MSFS2024-SDK/MSFS 2024 SDK/Tools/bin" || exit 1
nice -n 10 timeout "${2:-420}" "$HOME/.local/share/Steam/compatibilitytools.d/Proton-Fenix-A320-cachyos-11/proton" run ./fspackagetool.exe "$W" ${RI--rebuild} -nopause
status=$?
echo "KODI $status"
grep -aE "ERROR: #|Failed to build|have encountered errors" "$LOG" | sort | uniq -c | head -12
if (( status != 0 )); then exit "$status"; fi
if grep -aqE "ERROR: #|Failed to build|have encountered errors" "$LOG"; then exit 1; else result=$?; fi
if (( result != 1 )); then exit "$result"; fi
exit 0
