import csv,collections
from math import lgamma,log,exp
def lp(n,k,p): return lgamma(n+1)-lgamma(k+1)-lgamma(n-k+1)+k*log(p)+(n-k)*log(1-p)
def pv(k,n,p=0.1):
    pk=lp(n,k,p); return min(1,sum(exp(lp(n,i,p)) for i in range(n+1) if lp(n,i,p)<=pk+1e-9))
s=collections.Counter();k=collections.Counter();d=collections.defaultdict(set)
for r in csv.DictReader(open('data/sampler-check/daily.csv')):
    s[r['service']]+=int(r['sent']);k[r['service']]+=int(r['kept']);d[r['service']].add(r['date'])
print(len(s),sorted(set(len(x) for x in d.values())))
for v in sorted(s): print(v,s[v],k[v],round(k[v]/s[v],5),pv(k[v],s[v]))
print('bonf',0.05/len(s))
