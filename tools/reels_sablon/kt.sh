#!/bin/bash
# kullanım: kt.sh mod girdi arac hedef
R=repos/ucuzbiletankara/ucuzbiletankara-bot
o=$(gh api "$R/actions/workflows/klip_topla.yml/runs?per_page=1" --jq '.workflow_runs[0].id'); gh api -X POST $R/actions/workflows/klip_topla.yml/dispatches -f ref=main -f "inputs[mod]=$1" -f "inputs[girdi]=$2" -f "inputs[arac]=$3"
for i in $(seq 1 140); do s=$(gh api "$R/actions/workflows/klip_topla.yml/runs?per_page=1" --jq '.workflow_runs[0]|[.id,.status,.conclusion]|@tsv'); case "$s" in $o*) ;; *completed*) echo "$s"; break;; esac; sleep 4; done
rm -rf /tmp/$4; git clone -q --depth 1 -b klipler https://github.com/ucuzbiletankara/ucuzbiletankara-bot /tmp/$4; ls /tmp/$4
