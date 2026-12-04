#!/usr/bin/env bash

TODAY=$(date +%d.%m)
WINNERFILE="/home/larserik/bin/vinnertall.csv"
MYNUMBER=$1
IWON=0

function box() { local t="$1xxxx";local c="${2:-=}"; echo "${t//?/$c}"; echo "$c $1 $c"; echo "${t//?/$c}"; }

box "Vinnertall i Vind ILs julekalender $TODAY "
if [[ -s $WINNERFILE ]]; then
  WINNERS=$(grep "$TODAY" $WINNERFILE | cut -d';' -f2- | tr ';' '\n')
  if [[ -n "$MYNUMBER" ]]; then
    echo "Ditt registrerte loddnummer er: $MYNUMBER"
    $(echo "$WINNERS" | grep -qoE "^$MYNUMBER\$") && IWON=1
  fi
else
  WINNERS='Vinnertallfila mangler'
fi

echo "Dagens tall: ${WINNERS//$'\n'/ }"
if [[ $IWON -eq 1 ]]; then
  echo "Du vant!"
fi
