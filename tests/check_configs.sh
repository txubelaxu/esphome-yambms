#!/bin/sh
# Validates the main configurations with the packages of this commit.
# The Etxea config loads its packages from a tag on GitHub: here that address is
# pointed at a copy of this commit, so what is tested is the code of this folder.
# Usage: tests/check_configs.sh [--build]   (committed files only)
set -eu
cd "$(dirname "$0")/.."
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
git archive HEAD | tar -x -C "$work"
cd "$work"

etxea=YamBMS_Etxea_v1.8.2.yaml
ref=$(sed -nE 's/^ *ref: *"?([^" #]+).*/\1/p' "$etxea" | head -1)
url=$(sed -nE 's/^ *url: *"?([^" #]+).*/\1/p' "$etxea" | head -1)
[ -n "$ref" ] && [ -n "$url" ] || { echo "no ref or url in $etxea"; exit 1; }
git init -q pkg
cp -r packages pkg/
git -C pkg add -f .
git -C pkg -c user.name=test -c user.email=test@localhost commit -qm test
git -C pkg tag "$ref"
git -C pkg branch -f test-main && git -C pkg symbolic-ref HEAD refs/heads/test-main && git -C pkg branch -f main
# Added to the ones already set, so that a component commit not published yet can come from a local copy
n=${GIT_CONFIG_COUNT:-0}
export GIT_CONFIG_COUNT=$((n + 1)) "GIT_CONFIG_KEY_$n=url.file://$work/pkg.insteadOf" "GIT_CONFIG_VALUE_$n=$url"

for name in $(grep -rhoE '!secret \w+' --include='*.yaml' . | cut -d' ' -f2 | sort -u); do
  case $name in
    domain) echo "$name: .local" ;;
    *_static_ip) echo "$name: 192.0.2.10" ;;
    *_gateway) echo "$name: 192.0.2.1" ;;
    *_subnet) echo "$name: 255.255.255.0" ;;
    *) echo "$name: test-value" ;;
  esac
done > secrets.yaml

# The Modbus server example is a template: it is only valid once a BMS is added
server=YamBMS_Remote_Packages_modbus_server_example.yaml
awk '{ print } /# Import at least one BMS or Shunt/ {
  print "      - path: packages/bms/bms_modbus_JK_UART_4G-GPS_full.yaml"
  print "        vars: { bms_id: \"1\", bms_name: BMS 1, bms_uart_id: uart_esp_2, bms_cell_max_cycles: \"6000.0\", bms_status_led_id: esp_light }"
}' "$server" > "$server.tmp" && mv "$server.tmp" "$server"

status=0
for f in "$etxea" YamBMS_LP_DEMO.yaml YamBMS_LP_PVbrain2.yaml YamBMS_Local_Packages_example.yaml "$server"; do
  if esphome -q config "$f" > "$f.log" 2>&1; then
    echo "ok      $f"
  else
    echo "FAILED  $f"; head -40 "$f.log"; status=1
  fi
done
if [ $status = 0 ] && [ "${1:-}" = "--build" ]; then esphome compile "$etxea"; fi
exit $status
