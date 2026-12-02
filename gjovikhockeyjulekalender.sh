#/usr/bin/env bash

SEARCH_TODAY=$(date +%-d)
PRINT_TODAY=$(date +%d.%m)
URL='https://www.gjovikhockey.no/nyheter/pw3ght1wemnero3wm32ju7g7jsbjzx'
MYNUMBER=$1
IWON=0

function box() { local t="$1xxxx";local c="${2:-=}"; echo "${t//?/$c}"; echo "$c $1 $c"; echo "${t//?/$c}"; }

box "Vinnertall i Gjøvik Hoksey's julekalender $PRINT_TODAY "
WINNER=$(wget -q 'https://www.gjovikhockey.no/nyheter/pw3ght1wemnero3wm32ju7g7jsbjzx' -O - | grep -oE "Luke $SEARCH_TODAY:\s+[0-9]{1,4}" | head -n1 | awk '{ print $3 }')
if [[ -n $WINNER ]]; then
  if [[ -n "$MYNUMBER" ]]; then
    echo "Ditt registrerte loddnummer er: $MYNUMBER"
    $(echo "$WINNER" | grep -qoE "^$MYNUMBER\$") && IWON=1
  fi
else
  WINNER='Fant ingen vinner på nettsia'
fi

echo "Dagens tall: ${WINNER//$'\n'/ }"
if [[ $IWON -eq 1 ]]; then
  echo "Du vant!"
fi
