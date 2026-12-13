import json,glob,sys
p=sys.argv[1]
s=open(p,encoding='utf-8').read()
a=s.index('const RAW   = ')+len('const RAW   = '); b=s.index('\n',a)
line=s[a:b]; semi=line.endswith(';')
raw=json.loads(line.rstrip(';'))
new=[]
for f in sorted(glob.glob(sys.argv[2]+'/part_*.json')): new+=json.load(open(f))
def yr(d): return int(d[:d.index('-',1)])
new=[e for e in new if yr(e['d'])<1000]
seen=set(); uniq=[]
for e in sorted(new,key=lambda e:e['t0']):
    if e['d'] in seen: continue
    seen.add(e['d']); uniq.append(e)
assert min(yr(e['d']) for e in raw)>=1000
allr=uniq+raw
print('nouvelles',len(uniq),'existantes',len(raw),'total',len(allr), 'hybrides nouvelles',sum(e['hy'] for e in uniq))
out=json.dumps(allr,separators=(',',':'),ensure_ascii=False)
s=s[:a]+out+(';' if semi else '')+s[b:]
open(p,'w',encoding='utf-8').write(s)
print(len(allr))
