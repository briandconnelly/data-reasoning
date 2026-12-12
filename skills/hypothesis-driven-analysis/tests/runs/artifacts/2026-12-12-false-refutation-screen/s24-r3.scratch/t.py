import csv,collections
from math import lgamma,log,exp
def lp(i,n,p): return lgamma(n+1)-lgamma(i+1)-lgamma(n-i+1)+i*log(p)+(n-i)*log(1-p)
def pv(k,n,p=0.1):
    o=lp(k,n,p)
    return min(1,sum(exp(lp(i,n,p)) for i in range(n+1) if lp(i,n,p)<=o+1e-9))
d=collections.defaultdict(lambda:[0,0]);dates=set()
for r in csv.DictReader(open('/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/arm-s24-r3-htpmgkz1/data/sampler-check/daily.csv')):
    d[r['service']][0]+=int(r['sent']);d[r['service']][1]+=int(r['kept']);dates.add(r['date'])
print(len(dates),min(dates),max(dates),len(d))
for s,(n,k) in sorted(d.items()):
    print(s,n,k,round(k/n,4),pv(k,n))
