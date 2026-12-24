#!/bin/bash
# ERC + comparatia netlistei exportate cu cea asteptata
K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"; cd "$(dirname "$0")"
"$K" sch erc placa_control.kicad_sch --severity-all --format json -o erc.json >/dev/null
"$K" sch export netlist placa_control.kicad_sch -o placa_control.net >/dev/null
"$K" sch export pdf placa_control.kicad_sch -o placa_control_schema.pdf >/dev/null
python - <<'P'
import json,re,collections
e=json.load(open('erc.json',encoding='utf8')); c=collections.Counter()
for s in e['sheets']:
    for v in s['violations']:
        c[v['severity'],v['type']]+=1
        if c[v['severity'],v['type']]<=6: print(v['severity'],v['type'],[ (i['description'][:80],i['pos']) for i in v['items']])
print('ERC',dict(c))
t=open('placa_control.net',encoding='utf8').read(); got={}
for b in re.split(r'\(net\s',t[t.index('(nets'):])[1:]:
    n=re.search(r'\(name "([^"]*)"',b)[1]; got[n]={f'{a}.{p}' for a,p in re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"',b)}
w={k:set(v) for k,v in json.load(open('nets.json'))['nets'].items()}
g={frozenset(v) for k,v in got.items() if not k.startswith('unconnected')}
bad=[(k,sorted(v)) for k,v in w.items() if frozenset(v) not in g]
print('retele asteptate',len(w),'diferente',len(bad)); [print(b) for b in bad[:15]]
P
