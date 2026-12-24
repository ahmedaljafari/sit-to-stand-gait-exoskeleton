#!/bin/bash
cd "$(dirname "$0")"; B="/c/Program Files/KiCad/10.0/bin"
"$B/python.exe" gen_pcb.py plasare 2>&1 | grep -v "^$" && node ruter.js && "$B/python.exe" gen_pcb.py final && date +%T && \
"$B/kicad-cli.exe" pcb drc placa_control.kicad_pcb --schematic-parity --severity-all --format json -o drc.json >/dev/null
date +%T; python - <<'P'
import json,collections
d=json.load(open('drc.json',encoding='utf8')); c=collections.Counter()
for g in ('violations','unconnected_items','schematic_parity'):
    print(g,len(d[g]))
    for v in d[g]:
        c[v['severity'],v['type']]+=1
        if c[v['severity'],v['type']]<=7: print('  ',v['severity'],v['type'],[(i['description'][:60],round(i['pos']['x']-50,1),round(i['pos']['y']-40,1)) for i in v['items']])
print(dict(c))
P
