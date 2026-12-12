import csv,sys
from collections import defaultdict
from math import lgamma,log,exp
def pm(k,n,p): return exp(lgamma(n+1)-lgamma(k+1)-lgamma(n-k+1)+k*log(p)+(n-k)*log(1-p))
class R: pass
def binomtest(k,n,p):
    o=pm(k,n,p); r=R(); r.pvalue=min(1,sum(q for q in (pm(i,n,p) for i in range(n+1)) if q<=o*(1+1e-7))); return r
d=defaultdict(lambda:[0,0,0]);dates=set()
for r in csv.DictReader(open(sys.argv[1])):
    x=d[r['service']];x[0]+=int(r['sent']);x[1]+=int(r['kept']);x[2]+=1;dates.add(r['date'])
print(len(dates),min(dates),max(dates))
for s,(n,k,days) in sorted(d.items()):
    print(s,days,n,k,round(k/n,4),binomtest(k,n,0.1).pvalue)
