import csv,collections
rows=list(csv.DictReader(open('pairs.csv')))
for p in ('binary','partial'):
 a=[r for r in rows if r['reward']==p]
 print(p,len(a),{k:sum(int(r[k]) for r in a) for k in ('train','test','permuted','stranger','messages')},collections.Counter(r['order'] for r in a),collections.Counter(r['test'] for r in a))
