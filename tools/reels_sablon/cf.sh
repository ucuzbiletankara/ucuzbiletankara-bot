#!/bin/bash
# kullanım: cf.sh "ESB-XXX:g:d;..."
R=repos/ucuzbiletankara/ucuzbiletankara-bot
o=$(gh api "$R/actions/workflows/canli_fiyat.yml/runs?per_page=1" --jq '.workflow_runs[0].id')
gh api -X POST $R/actions/workflows/canli_fiyat.yml/dispatches -f ref=main -f "inputs[sorgular]=$1" -f 'inputs[aktarma]=0'
for i in $(seq 1 60); do s=$(gh api "$R/actions/workflows/canli_fiyat.yml/runs?per_page=1" --jq '.workflow_runs[0]|[.id,.status,.conclusion]|@tsv'); case "$s" in $o*) ;; *completed*) echo "$s"; break;; esac; sleep 4; done
rm -rf /tmp/cf; git clone -q --depth 1 -b canli-fiyat https://github.com/ucuzbiletankara/ucuzbiletankara-bot /tmp/cf
python3 - <<'P'
import json
for r in json.load(open('/tmp/cf/canli_fiyat.json'))['results']:
    print(r['query'],r.get('error','')[:40],r.get('price_level'),r.get('typical_range'))
    for o in (r.get('options') or [])[:6]: print('  ',o['price'],o['airline'],o['flight_number'],o['dep'],'->',o['arr'])
P
