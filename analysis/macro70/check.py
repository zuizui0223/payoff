"""Python 3.10+. Published summary reanalysis only."""
from statistics import fmean
import json
# Tanaka (2021) Fig 4. Each triple: printed n, first bar, second bar.
# Rows are contact, separated, wire. Reconstructed counts, not raw records.
eggs={
'A.lata':[(22,8,6),(20,0,1),(23,5,5)],
'A.cinerea':[(23,10,9),(22,0,2),(22,7,8)],
'O.infernalis':[(38,25,6),(37,1,7),(39,22,10)],
'O.yezoensis':[(16,11,3),(16,0,0),(16,5,2)],
'G.marmoratus':[(16,6,4),(12,0,0),(13,3,2)]}
def calc(k):
    rates={s:[100*sum(row[1:k+1])/row[0] for row in cells] for s,cells in eggs.items()}
    gain={s:w-b for s,(a,b,w) in rates.items()}
    loo=[fmean(gain[s] for s in gain if s!=t) for t in gain]
    worst=[100*(max(0,sum(w[1:k+1])-k)/w[0]-min(1,(sum(b[1:k+1])+k)/b[0])) for a,b,w in eggs.values()]
    return dict(means_pct=list(map(fmean,zip(*rates.values()))),wire_minus_separate_pp=gain,
        average_pp=fmean(gain.values()),drop_one_range=[min(loo),max(loo)],
        adverse_one_pair_per_bar_pp=fmean(worst),adverse_positive=sum(x>0 for x in worst),
        six_species_with_F_text_pp=fmean([*gain.values(),37.8-11.1]) if k==2 else None)
# Myint et al., section 3, immediately after Table 4b. No sign assigned to sex gaps.
bee={'bicornis_G':[14,9.11],'bicornis_F':[8.72,11.69],'cornuta_G':[3.42,3.62],'cornuta_F':[6.15,4.95]}
# Lin et al. Fig 1 and Results, relative to full moon
coral=[(-3,1),(-1,3),(1,5)]
out=dict(figure_pairs_ABCDE=sum(n for v in eggs.values() for n,_,_ in v),
    first_bin=calc(1),first_two_bins=calc(2),
    emergence_gap_days_early_minus_late={s:a-b for s,(a,b) in bee.items()},
    pooled_overlap_change_pp=76.61-78.67,
    coral_days_after_block_start=[d-t for t,d in coral],
    coral_advance_from_uncovered_days=[6-d for t,d in coral])
assert all(0<=a+b<=n for cells in eggs.values() for n,a,b in cells)
assert out['coral_days_after_block_start']==[4]*3
assert all(v>0 for v in out['first_two_bins']['wire_minus_separate_pp'].values())
print(json.dumps(out,indent=2))
