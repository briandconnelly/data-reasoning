import csv,math
from collections import Counter
r=list(csv.DictReader(open('data/a-endpoints/users.csv')))
print(len(r),len({x['user_id'] for x in r}),Counter(x['arm'] for x in r))
g=['refund_requested','support_contacted','payment_failed','address_corrected','order_cancelled','chargeback_filed']
def nc(z): return 0.5*math.erfc(z/math.sqrt(2))
for c in g:
    T=[int(x[c]) for x in r if x['arm']=='treatment'];C=[int(x[c]) for x in r if x['arm']=='control']
    a,b,n1,n0=sum(T),sum(C),len(T),len(C);p1,p0=a/n1,b/n0
    pp=(a+b)/(n1+n0);se0=math.sqrt(pp*(1-pp)*(1/n1+1/n0));se=math.sqrt(p1*(1-p1)/n1+p0*(1-p0)/n0)
    print(c,a,n1,round(p1,4),b,n0,round(p0,4),'diff',round(p1-p0,4),'CI',round(p1-p0-1.96*se,4),round(p1-p0+1.96*se,4),'p1s',round(nc((p1-p0)/se0),4))
