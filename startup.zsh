
# Meters for Rex — start once per new interactive Rex tab
if [[ -o interactive && -n ${REX_BLOCK:-} && -z ${REX_METER_DISABLED:-} && -x "$HOME/.local/bin/rex-meter-start" ]]; then
  "$HOME/.local/bin/rex-meter-start" </dev/null >/dev/null 2>&1 &!
fi
# End Meters for Rex
