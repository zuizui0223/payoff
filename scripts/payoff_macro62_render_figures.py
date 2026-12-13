#!/usr/bin/env python3
"""Four deterministic development figures; input is verified aggregate-only JSON."""
import json, sys
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import numpy as np

mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelsize':10,'axes.titlesize':12,'axes.titleweight':'bold','legend.fontsize':9,'figure.dpi':130,'savefig.dpi':220,'svg.hashsalt':'payoff-dec13-macro62','svg.fonttype':'none','axes.axisbelow':True})
BLUE='#0072B2'; ORANGE='#D55E00'; GREEN='#009E73'; GREY='#64748b'; INK='#182330'
def panel(ax,letter,title):ax.set_title(f'{letter.upper()}  {title}',loc='left',pad=12,color=INK)
def grid(ax,axis='y'):ax.grid(axis=axis,color='#d9dfe4',lw=.7)
def save(fig,out,n):
    for fmt in ('svg','png'):
        meta={'Date':None} if fmt=='svg' else {'Software':'PAYOFF-B deterministic renderer'}
        fig.savefig(out/f'figure{n}.{fmt}',bbox_inches='tight',facecolor='white',metadata=meta)
    plt.close(fig)
def footer(fig,t):fig.text(.02,.015,t,fontsize=9,color=GREY,ha='left',va='bottom')
def figure1(out):
    fig,ax=plt.subplots(1,2,figsize=(10.8,4.7));fig.subplots_adjust(left=.09,right=.98,bottom=.24,top=.88,wspace=.35)
    a,b=ax;panel(a,'a','Fixed correction: private refinement')
    a.add_patch(Polygon([(0,0),(1,.5),(1,1),(0,1)],facecolor='#f7d9c8',edgecolor='none'));a.add_patch(Polygon([(0,0),(1,0),(1,.5)],facecolor='#d9e9f2',edgecolor='none'))
    a.plot([0,1],[0,.5],color=INK,lw=1.6,label=r'$\alpha_A=2\alpha_B$');a.text(.34,.72,'Separation\nincreases',ha='center',color=ORANGE,weight='bold');a.text(.73,.14,'Separation\ndecreases',ha='center',color=BLUE,weight='bold')
    a.set(xlim=(0,1),ylim=(0,1),xlabel=r'Residual fraction $\alpha_A$',ylabel=r'Residual fraction $\alpha_B$');a.set_aspect('equal');a.legend(loc='upper right',frameon=False);a.text(.5,-.22,r'$C=0,\ G>0$; $\alpha_A=0$: no change.',transform=a.transAxes,ha='center',fontsize=9,color=GREY)
    panel(b,'b','Common earliest feasible date')
    x=np.linspace(108,132,241);u=np.maximum(x,120);n=np.array([112,128])[:,None];v=np.maximum(x,n);d=v-u;gap=np.mean(d*d,axis=0);gain=np.mean(d*d+2*d*(n-v),axis=0)
    b.plot(x,gain,color=BLUE,lw=2.4,label='Individual risk gain');b.plot(x,gap,color=ORANGE,lw=2.3,ls='--',label='Unilateral gap increase');b.plot(x,np.zeros_like(x),color=GREEN,lw=1.4,label='Identical shared cue: gap');b.axvline(125,color=GREY,ls=':',lw=1);b.scatter([110,125],[64,4.5],color=ORANGE,zorder=4);b.annotate('64',(110,64),xytext=(112,53),arrowprops=dict(arrowstyle='-',color=GREY));b.annotate('4.5',(125,4.5),xytext=(122,19),arrowprops=dict(arrowstyle='-',color=GREY));b.set(xlabel='Earliest feasible date b (day)',ylabel='Squared-day contrast',ylim=(-3,70));grid(b);b.legend(frameon=False,loc='upper right')
    footer(fig,'Conditional theory; common original forecast and deterministic shared bound in B. Curves use H = 110 or 130, q = 0.90.');save(fig,out,1)
def figure2(d,out):
    fig,ax=plt.subplots(1,3,figsize=(13.2,4.8),gridspec_kw={'width_ratios':[.85,1,1.3]});fig.subplots_adjust(left=.065,right=.985,bottom=.27,top=.87,wspace=.42)
    a,b,c=ax;panel(a,'a','Tracking vs summed loss');w=d['witness'];base=w['baseline'];new=w['both_move'];y=np.array([new['mse'][0]/base['mse'][0],new['mse'][1]/base['mse'][1],new['total']/base['total']])*100;a.bar(range(3),y,color=[BLUE,BLUE,ORANGE],width=.65);a.axhline(100,ls='--',color=GREY,lw=1);a.set(xticks=range(3),xticklabels=['A MSE','B MSE','Sum'],ylim=(0,205),ylabel='Treated / baseline (%)');grid(a)
    for i,v in enumerate(y):a.text(i,v+5,f'{v:.1f}%',ha='center',weight='bold')
    a.text(.02,-.27,'Unique strict pure equilibria\nLocal cost-box certificate',transform=a.transAxes,fontsize=9,color=GREY)
    panel(b,'b','Reciprocal-coupling control');b.bar([0,1,2],[6,0,6],color=[ORANGE,GREY,ORANGE],width=.64);b.set(xticks=[0,1,2],xticklabels=['Fixed\nday','Free late\ncue','Fee above\nthreshold'],ylim=(0,8),ylabel='Robust cases (of 729)');grid(b)
    for i,v in enumerate([6,0,6]):b.text(i,v+.22,str(v),ha='center',weight='bold')
    b.text(.02,-.27,'All pure-equilibrium pairs;\nfree-late: 9 accuracy mappings',transform=b.transAxes,fontsize=9,color=GREY)
    panel(c,'c','Fee needed to restore reversal');q=[.90,.95,1.];r=[next(v for v in d['fee'] if v['qd']==x and v['qw']==.90) for x in q];r1=[next(v for v in d['fee'] if v['qd']==x and v['qw']==1) for x in q]
    c.scatter(np.array(q)-.003,[v['center'] for v in r],marker='o',s=42,color=BLUE,label=r'Center, $q_{W2}=.90$');c.scatter(np.array(q)+.003,[v['center'] for v in r1],marker='s',s=35,color=GREEN,label=r'Center, $q_{W2}=1$');c.vlines(q,[v['low'] for v in r1],[v['high'] for v in r1],color=ORANGE,lw=5,alpha=.6);c.scatter(q,[v['low'] for v in r1],marker='_',s=180,color=ORANGE,label='Original six: threshold range');c.scatter(q,[v['high'] for v in r1],marker='_',s=180,color=ORANGE);c.set(xlim=(.886,1.014),ylim=(.20,.56),xticks=q,xlabel='Late moving-cue accuracy (tested)',ylabel='Strict fee threshold (model units)');grid(c);c.legend(frameon=False,loc='upper left',fontsize=8)
    footer(fig,'Synthetic finite policy games. Reversal = both MSEs decrease and specified summed loss increases. Not population frequencies or measured fitness.');save(fig,out,2)
def figure3(d,out):
    fig,ax=plt.subplots(1,2,figsize=(11.4,4.6),gridspec_kw={'width_ratios':[1,1.18]});fig.subplots_adjust(left=.085,right=.985,bottom=.22,top=.85,wspace=.38)
    a,b=ax;panel(a,'a','Remaining counted staging time');v=d['budgets'];x=[100*r['f'] for r in v]
    for i,col,lab,ls in [(0,BLUE,'All counted dwell','-'),(1,GREEN,'Retain up to 24 h per interval','--'),(2,ORANGE,'Half removable',':')]:a.plot(x,[r['median'][i] for r in v],marker='o',color=col,lw=2,ls=ls,label=lab)
    a.axhline(7,color=GREY,ls='--',lw=1);a.text(2,7.7,'7-day hypothetical delay',fontsize=8,color=GREY);a.set(xlabel='Fraction of observed chain elapsed (%)',ylabel='Median remaining budget (days)',xticks=x,ylim=(0,37));grid(a);a.legend(frameon=False,fontsize=8)
    panel(b,'b','Environmental alignment increment');r=d['alignment'];x=np.arange(4);s=[v['staging'] for v in r];g=[v['interstage'] for v in r];total=[v['total'] for v in r];b.bar(x-.17,s,width=.31,color=BLUE,label='Staging');b.bar(x+.17,g,width=.31,color=ORANGE,label='Interstage');b.scatter(x,total,color=INK,marker='D',s=29,label='Sum',zorder=4);b.axhline(0,color=GREY,lw=1);b.set(xticks=x,xticklabels=['POWER','ERA5','POWER','ERA5'],ylabel='Extra alignment gain (days²)',ylim=(-14,16));grid(b);b.legend(frameon=False,loc='upper left',ncol=3,fontsize=8);b.text(.23,-.17,'Stage-pair weighted',ha='center',transform=b.transAxes,weight='bold',fontsize=9);b.text(.77,-.17,'Bird weighted',ha='center',transform=b.transAxes,weight='bold',fontsize=9);b.axvline(1.5,color=GREY,ls=':',lw=1)
    footer(fig,'A: 32 staging chains, 28 birds; counting envelope, not physiological compressibility. B: 90 transitions, 11 birds; same birds in both surfaces.');save(fig,out,3)
def figure4(d,out):
    fig,ax=plt.subplots(1,3,figsize=(13.4,4.65),gridspec_kw={'width_ratios':[1,1.15,1.05]});fig.subplots_adjust(left=.067,right=.985,bottom=.23,top=.84,wspace=.44)
    a,b,c=ax;panel(a,'a','Calendar gap across passage');p=d['passage'];v=[p[g] for g in ('control','delayed')]
    for z,col,label in zip(v,[BLUE,ORANGE],['Control (n=17)','Delayed (n=15)']):a.plot([0,1],[z['entry'],z['exit']],marker='o',lw=2.2,color=col,label=label)
    for i,k in enumerate(('entry','exit')):
        a.annotate('',xy=(i,v[1][k]),xytext=(i,v[0][k]),arrowprops=dict(arrowstyle='<->',color=GREY,shrinkA=5,shrinkB=5));a.text(i+.06,(v[0][k]+v[1][k])/2,f'{v[1][k]-v[0][k]:.2f} d',fontsize=9,color=GREY)
    a.set(xlim=(-.15,1.45),ylim=(48,90),xticks=[0,1],xticklabels=['Entry','Exit'],ylabel='Days since 1 July');grid(a);a.legend(frameon=False,loc='upper left',fontsize=8)
    panel(b,'b','Full-roster documented reach');r=d['reach'];x=np.arange(len(r));b.plot(x,[100*z['control']/19 for z in r],marker='o',color=BLUE,lw=2,label='Control (19)');b.plot(x,[100*z['delayed']/40 for z in r],marker='s',color=ORANGE,lw=2,label='Delayed (40)');b.set(xticks=x,xticklabels=['Aug','Sep','Oct','Nov','Dec','Jan'],ylim=(0,105),ylabel='Recorded south of 44°N (%)',xlabel='Inclusive month-end cutoff');grid(b);b.legend(frameon=False,fontsize=8,loc='lower right')
    panel(c,'c','October reach: missingness bounds');r=d['bounds'];obs=r['observed']*100;c.axvline(0,color=GREY,ls='--',lw=1);c.scatter([obs],[2],color=INK,s=38,zorder=3)
    for i,k,col in [(1,'unrestricted',GREY),(0,'conditional',ORANGE)]:
        lo,hi=[v*100 for v in r[k]];c.plot([lo,hi],[i,i],color=col,lw=3);c.scatter([lo,hi],[i,i],marker='|',s=110,color=col);c.text(lo,i+.18,f'{lo:.1f}',ha='center',fontsize=8,color=col);c.text(hi,i+.18,f'{hi:+.1f}',ha='center',fontsize=8,color=col)
    c.text(obs,2.18,f'{obs:.1f}',ha='center',fontsize=9);c.set(xlim=(-75,22),ylim=(-.5,2.5),yticks=[0,1,2],yticklabels=['Conditional','Unrestricted','Documented'],xlabel='Delayed − control (percentage points)');grid(c,'x')
    footer(fig,'A conditions on observed completers; B uses all 59 birds. C: identification bounds, not confidence intervals; conditional negatives assume no missed passage.');save(fig,out,4)
def main(data,out):
    d=json.loads(Path(data).read_text());out=Path(out);out.mkdir(parents=True,exist_ok=True);figure1(out);figure2(d,out);figure3(d,out);figure4(d,out)
if __name__=='__main__':main(*sys.argv[1:])
