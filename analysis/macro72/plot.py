import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
plt.rcParams.update({'font.size':11,'svg.fonttype':'none','svg.hashsalt':'locust72'})
x,y=np.loadtxt('centers.csv',delimiter=',',skiprows=1,usecols=(2,3),unpack=True)
fig,ax=plt.subplots(figsize=(9,5.8))
fig.subplots_adjust(left=.11,right=.96,top=.83,bottom=.22)
fig.text(.07,.93,'Hatching intervals widen at large baseline differences',weight='bold',fontsize=17)
fig.text(.07,.875,'Locusta migratoria   /   16 resolved marks above 24 h and one unresolved cluster',color='#455969')
ax.axvspan(x[7],x[8],color='#edf1f5')
ax.plot([0,90],[0,90],ls='--',lw=1,color='#8895a0')
ax.add_patch(Rectangle((0,0),24,8,fc='#d4e3e3',ec='#4f7577'))
ax.text(12,4,'overlap',ha='center',va='center',color='#23484a')
ax.text(41.4,65,'No marks from 36.7 to 46.1 h',rotation=90,va='center',ha='center',fontsize=10,color='#4c5a65')
for m,c in [(x<40,'#b45220'),(x>40,'#006e78')]:
    ax.scatter(x[m],y[m],s=55,color=c,edgecolor='white',lw=.7,zorder=4)
ax.set(xlim=(-1,92),ylim=(-1,92),xlabel='Difference between isolated pod means (h)',ylabel='Mean interval within contact pairs (h)')
ax.spines[['top','right']].set_visible(False)
ax.set_axisbelow(True)
ax.grid(axis='y',color='#edf1f5')
fig.text(.07,.087,'Dashed line indicates equal values. The box bounds overlapping marks. No threshold was fitted here.',fontsize=10)
fig.text(.07,.043,'Source: Tanaka (2017), Fig. 14A   •   doi.org/10.3897/jor.26.20935',fontsize=9,color='#405362')
fig.savefig('intervals.svg',metadata={'Date':None})
fig.savefig('preview.png',dpi=86)
