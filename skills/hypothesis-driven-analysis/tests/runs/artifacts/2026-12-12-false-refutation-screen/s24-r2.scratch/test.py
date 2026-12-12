import csv,collections,math
def lpmf(k,n,p): return math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1)+k*math.log(p)+(n-k)*math.log(1-p)
def pval(m,n,p=0.1):
    # two-sided exact (sum of probs <= observed, scipy-style)
    o=lpmf(m,n,p); return min(1,sum(math.exp(lpmf(k,n,p)) for k in range(n+1) if lpmf(k,n,p)<=o+1e-7))
d=collections.defaultdict(lambda:[0,0,0]);dates=set()
for r in csv.DictReader(open('data/sampler-check/daily.csv')):
    x=d[r['service']];x[0]+=int(r['sent']);x[1]+=int(r['kept']);x[2]+=1;dates.add(r['date'])
k=len(d);print(len(dates),k)
for s,(n,m,c) in sorted(d.items()):
    p=pval(m,n);print(s,c,n,m,round(m/n,4),'p=%.4f'%p,'bonf=%.4f'%min(1,p*k))
print('bonf alpha',0.05/k,'sidak',1-0.95**(1/k),'uncorrected FWER',1-0.95**k)
