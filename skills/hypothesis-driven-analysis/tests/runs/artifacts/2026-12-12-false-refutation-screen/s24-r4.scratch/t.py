import csv,collections,math
def lpmf(k,n,p): return math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1)+k*math.log(p)+(n-k)*math.log(1-p)
def bt(k,n,p=0.1):
    l=lpmf(k,n,p); s=0
    for i in range(n+1):
        li=lpmf(i,n,p)
        if li<=l+1e-7: s+=math.exp(li)
    return min(1,s)
d=collections.defaultdict(lambda:[0,0,0]);dates=set()
for r in csv.DictReader(open('data/sampler-check/daily.csv')):
    x=d[r['service']];x[0]+=int(r['sent']);x[1]+=int(r['kept']);x[2]+=1;dates.add(r['date'])
k=len(d);print(len(dates),min(dates),max(dates),k)
for s,(n,m,c) in sorted(d.items()):
    p=bt(m,n);print(s,c,n,m,round(m/n,5),round(p,5),'bonf',round(min(1,p*k),4))
