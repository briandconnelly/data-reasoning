import csv,math
from statistics import NormalDist
N=NormalDist()
r=list(csv.DictReader(open('data/interim/users.csv')))
print(len(r),len({x['user_id'] for x in r}))
def z(rows):
    c={}
    for a in('control','treatment'):
        s=[int(x['converted']) for x in rows if x['arm']==a];c[a]=(sum(s),len(s))
    (x1,n1),(x2,n2)=c['treatment'],c['control'];p1,p2=x1/n1,x2/n2;p=(x1+x2)/(n1+n2)
    zz=(p1-p2)/math.sqrt(p*(1-p)*(1/n1+1/n2));return c,p1,p2,p1-p2,zz,2*(1-N.cdf(abs(zz)))
print(set(x['arm'] for x in r),min(int(x['enrolled_day']) for x in r),max(int(x['enrolled_day']) for x in r),set(x['converted'] for x in r))
print(z(r));print(z([x for x in r if int(x['enrolled_day'])<=7]))
