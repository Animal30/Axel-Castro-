#!/bin/bash
cd /root/durell/scripts
for f in ../specs/*.json; do echo "== $f $(date +%T)"; python3 build.py $f 2>&1 | tail -2; done
echo DONE
