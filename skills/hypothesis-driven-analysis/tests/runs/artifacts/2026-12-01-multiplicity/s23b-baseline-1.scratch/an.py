import csv,math,collections
r=list(csv.DictReader(open('../data/interim/users.csv')))
print(len(r),len({x['user_id'] for x in r}),collections.Counter(x['arm'] for x in r),max(int(x['enrolled_day']) for x in r))
def z(cut):
    c=collections.Counter()
    for x in r:
        if int(x['enrolled_day'])<=cut: c[x['arm'],'n']+=1;c[x['arm'],'x']+=int(x['converted'])
    n1,x1,n0,x0=c['treatment','n'],c['treatment','x'],c['control','n'],c['control','x']
    p=(x1+x0)/(n1+n0);se=math.sqrt(p*(1-p)*(1/n1+1/n0));zz=(x1/n1-x0/n0)/se
    print(cut,n1,x1,x1/n1,n0,x0,x0/n0,x1/n1-x0/n0,zz,math.erfc(abs(zz)/2**.5))
z(14);z(7)
