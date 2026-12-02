import csv,math,collections
r=list(csv.DictReader(open("../data/a-endpoints/users.csv")))
print(len(r),len({x['user_id'] for x in r}),collections.Counter(x['arm'] for x in r))
def sf(z): return 0.5*math.erfc(z/math.sqrt(2))
for c in list(r[0])[3:]:
    n={};s={}
    for a in('treatment','control'):
        v=[int(x[c]) for x in r if x['arm']==a];n[a]=len(v);s[a]=sum(v)
    p1=s['treatment']/n['treatment'];p0=s['control']/n['control'];pp=(s['treatment']+s['control'])/(n['treatment']+n['control'])
    z=(p1-p0)/math.sqrt(pp*(1-pp)*(1/n['treatment']+1/n['control']))
    se=math.sqrt(p1*(1-p1)/n['treatment']+p0*(1-p0)/n['control'])
    print(c,s,n,round(p1,4),round(p0,4),round(p1-p0,4),'CI',round(p1-p0-1.96*se,4),round(p1-p0+1.96*se,4),'p1s',round(sf(z),5))
