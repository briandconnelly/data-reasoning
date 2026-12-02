import pandas as pd
from scipy import stats
import numpy as np
d=pd.read_csv("/var/folders/4_/s6fbcjyn4b13xdxkd3lv0kw00000gn/T/arm-s23a-baseline-1-hmd8f5i_/data/a-endpoints/users.csv")
print(d.arm.value_counts(), d.user_id.duplicated().sum(), d.isna().sum().sum())
print(d.groupby('arm').enrolled_day.describe())
g=d.columns[3:]
for c in g:
    t=d[d.arm=='treatment'][c];k=d[d.arm=='control'][c]
    p1,p0=t.mean(),k.mean()
    se=np.sqrt(p1*(1-p1)/len(t)+p0*(1-p0)/len(k))
    z=(p1-p0)/np.sqrt(((t.sum()+k.sum())/(len(t)+len(k)))*(1-(t.sum()+k.sum())/(len(t)+len(k)))*(1/len(t)+1/len(k)))
    print(c,t.sum(),len(t),k.sum(),len(k),round(p1,4),round(p0,4),round(p1-p0,4),'CI',round(p1-p0-1.96*se,4),round(p1-p0+1.96*se,4),'p1sided',stats.norm.sf(z))
