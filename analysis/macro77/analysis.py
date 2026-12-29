"""Replay published summaries. Optionally pass the pinned AECO pool CSV."""
from pathlib import Path
import csv, json, sys
cue=json.loads((Path(__file__).resolve().parents[1]/'macro76/results.json').read_text())['playback']
if len(sys.argv)>1:
    with open(sys.argv[1]) as handle:
        pool={r['species'] for r in csv.DictReader(handle) if r['tier']=='primary'}
    assert len(pool)==408 and 'Leptodactylus fuscus' in pool and 'Agalychnis callidryas' not in pool
# Fig 2, 1191 x 1582 screenshot, y positions early/late by week
points={'control':[(1144,1141),(1198.5,1160.5)],
        'dragonfly':[(1148,1130),(1182,1142)],
        'waterbug':[(1177.5,1153.5),(1186,1192.5)],
        'fish':[(1237.5,1203),(1251,1241)],
        'mixed':[(1170,1147.5),(1204,1209.5)]}
def survival(y):
    return min(1,(1305.5-y)/175.5)
def cutoff(e,l):
    c=max(0,l-e)
    return cue['f']*c/(cue['t']*e+cue['f']*c)
aquatic={}
for group,rows in points.items():
    for day,(ye,yl) in zip([7,28],rows):
        e,l=survival(ye),survival(yl)
        d=(yl-ye)/175.5
        aquatic.setdefault(group,{})[day]=dict(E=e,L=l,difference=e-l,
            pixel_range=[survival(ye+2)-survival(yl-2),survival(ye-2)-survival(yl+2)],
            single_event_p_boundary=cutoff(e,l),
            scenario_p02=.02*cue['t']*e-.98*cue['f']*(l-e))
        assert abs(e-l-d)<1e-8
assert aquatic['mixed'][7]['pixel_range'][1]<0<aquatic['mixed'][28]['pixel_range'][0]
# Downie & Weir Table 1, day, groups, percent metamorphosing
series={'Trinidad':[(5.6,8,95),(12.8,4,87.5)],
        'Glasgow':[(9.9,9,96.7),(17.5,12,85),(26,11,60.7),(31,6,41.7)]}
foam={}
for place,rows in series.items():
    first=rows[0][2]
    foam[place]=[dict(days=t,groups=n,percent=v,change_pp=v-first,
                       early_extra_loss_at_tie=1-v/first) for t,n,v in rows]
print(json.dumps(dict(aquatic=aquatic,foam=foam),indent=2))
