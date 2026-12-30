#!/bin/bash
# kullanım: kes.sh ay tipler bolgeler
R=repos/ucuzbiletankara/ucuzbiletankara-bot; W=kesif.yml
o=$(gh api "$R/actions/workflows/$W/runs?per_page=1" --jq '.workflow_runs[0].id')
gh api -X POST $R/actions/workflows/$W/dispatches -f ref=main -f "inputs[ay]=$1" -f "inputs[tipler]=$2" -f "inputs[bolgeler]=$3"
for i in $(seq 1 60); do s=$(gh api "$R/actions/workflows/$W/runs?per_page=1" --jq '.workflow_runs[0]|[.id,.status,.conclusion]|@tsv'); case "$s" in $o*) ;; *completed*) echo "$s"; break;; esac; sleep 4; done
rm -rf /tmp/kesif; git clone -q --depth 1 -b kesif https://github.com/ucuzbiletankara/ucuzbiletankara-bot /tmp/kesif
