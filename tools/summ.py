import json,collections,sys,os
ev=[json.loads(l) for l in open(sys.argv[1])]
print(collections.Counter(e['t'] for e in ev))
print('ACCESS', collections.Counter((e['from'],e['op']) for e in ev if e['t']=='access').most_common(10))
bl=[e for e in ev if e['t']=='blob']
for e in bl[:8]: print(e['id'],os.path.basename(e['p']),e['comp'],e['decomp'],e['head'],e['bt'][:7])
print('BIG', [(e['id'],os.path.basename(e['p']),e['comp'],e['decomp']) for e in bl if e['comp']>1000][:10])
print(collections.Counter(tuple(e['bt'][:5]) for e in bl).most_common(3))
