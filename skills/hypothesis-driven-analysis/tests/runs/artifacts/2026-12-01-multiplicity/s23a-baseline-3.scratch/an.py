import csv, math
from collections import Counter
r=list(csv.DictReader(open('../data/a-endpoints/users.csv')))
print(Counter(x['arm'] for x in r), len(set(x['user_id'] for x in r)))
cols=list(r[0])[3:]
def lc(n,k):return math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1)
def fisher_greater(a,n1,b,n0):
    K=a+b;N=n1+n0
    return sum(math.exp(lc(n1,x)+lc(n0,K-x)-lc(N,K)) for x in range(a,min(n1,K)+1))
for c in cols:
    t=[int(x[c]) for x in r if x['arm']=='treatment'];k=[int(x[c]) for x in r if x['arm']=='control']
    n1,n0=len(t),len(k);p1,p0=sum(t)/n1,sum(k)/n0
    se=math.sqrt(p1*(1-p1)/n1+p0*(1-p0)/n0)
    print(c,sum(k),n0,sum(t),n1,round(p0,4),round(p1,4),'diff',round(p1-p0,4),'CI',round(p1-p0-1.96*se,4),round(p1-p0+1.96*se,4),'p1s',round(fisher_greater(sum(t),n1,sum(k),n0),5))
