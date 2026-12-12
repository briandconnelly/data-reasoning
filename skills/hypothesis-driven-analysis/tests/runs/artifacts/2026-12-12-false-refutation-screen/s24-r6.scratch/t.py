import csv,sys
from collections import defaultdict
from math import lgamma,log,exp
def pm(n,k,p=0.1): return exp(lgamma(n+1)-lgamma(k+1)-lgamma(n-k+1)+k*log(p)+(n-k)*log(1-p))
class R: pass
def binomtest(k,n,p):
    o=pm(n,k); r=R(); r.pvalue=sum(x for x in (pm(n,i) for i in range(n+1)) if x<=o*(1+1e-7)); return r
d=defaultdict(lambda:[0,0]);dates=set()
for r in csv.DictReader(open(sys.argv[1])):
    d[r['service']][0]+=int(r['sent']);d[r['service']][1]+=int(r['kept']);dates.add(r['date'])
print(len(dates),min(dates),max(dates))
for s,(n,k) in sorted(d.items()):
    print(s,n,k,round(k/n,4),binomtest(k,n,0.1).pvalue)
