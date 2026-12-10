#!/usr/bin/env python3
"""Check December integrated candidate source pins, numeric anchors and figure links.
No raw-data retrieval or model refit. Local archive integrity is a separate receipt.
"""
import hashlib,json,re,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def read(p): return (R/p).read_text(encoding="utf-8")
def j(p): return json.loads(read(p))
def need(x,msg):
    if not x: raise AssertionError(msg)
manifest=j("data/payoff_b_dec10_synthesis_manifest.json")
for item in manifest["source_report_and_data_pins"]:
    raw=(R/item["path"]).read_bytes()
    blob=hashlib.sha1(("blob %d\0"%len(raw)).encode()+raw).hexdigest()
    need(len(raw)==item["bytes"] and blob==item["git_blob"],"source pin mismatch "+item["path"])
need([x["macro"] for x in manifest["verified_local_archives"]]==list(range(24,43)),"macro census")
p=R/"manuscript/PAYOFF_B_INFORMATION_ACTIONABILITY_DEC10_INTEGRATED.md"
m=p.read_text()
supp=read('manuscript/PAYOFF_B_INFORMATION_ACTIONABILITY_DEC10_SUPPLEMENT.md')
text_with_tables=m+'\n'+supp
need(len(re.findall(r'^\*\*Table \d',m,re.M))==0,'main table count')
abstract=m.split('## Abstract\n',1)[1].split('**Keywords:**',1)[0]
need(len(abstract.split())<=200,'abstract exceeds 200 words')
imgs=re.findall(r"!\[[^\]]*\]\(([^)]+)\)",m)
need(len(imgs)==5,"figure count")
for rel in imgs:
    q=(p.parent/rel).resolve()
    need(R in q.parents and q.is_file(),"missing figure")
    need(ET.parse(q).getroot().tag=="{http://www.w3.org/2000/svg}svg","not SVG")
a=j("data/payoff_macro30_eighteen_site_cost_aware_results_20261208.json")
need(a["scope"]["targets"]==18 and a["scope"]["target_years"]==114,"environment sample")
need(len(a["all_origin_climatology"])==12 and all(x[2]<0 for x in a["all_origin_climatology"]),"policy signs")
need(sum(x[8]<0 for x in a["all_origin_climatology"])==11,"LOO policy signs")
for k,v in a["r4_14"].items():
    if k in ["climatology_loss","trend_loss","origin_loss","median_loss","symmetric_origin_loss"]:
        need(f"{v:.4f}" in text_with_tables,"missing policy loss")
a=j("data/payoff_macro35_retention_decomposition_results_20261209.json")
need(a["scope"]["tracks"]==1793 and a["scope"]["species"]==78 and a["scope"]["within_population_year_informative"]["species"]==69,"calendar scope")
a=j("data/payoff_macro36_environment_alignment_results_20261209.json")
for row in a["global_within_population_year"]:
    need(abs(row[1]**2-row[3])<1e-12 and abs(row[2]-row[3]-row[4])<1e-12,"moment identity")
    for v in row[1:5]:
        need(f"{v:.6f}".replace("-","−").replace("0.",".",1) in text_with_tables,"missing calendar moment")
w=[x for x in a["wigeon_variance"] if x[1]=="pair_year"]
need(len(w)==2 and all(x[4]<1<x[5] for x in w),"wigeon contrast")
a=j("data/payoff_macro38_resource_deadline_results_20261209.json")
need(a["audit"]["dual_tagged"]==59 and a["audit"]["unresolved_tagged"]==15,"release cohort")
need(any(x[0]==24 and x[1]==12 and abs(x[2]-.175)<1e-12 for x in a["primary"]["contrasts"]),"departure contrast")
a=j("data/payoff_macro39_resource_information_results_20261210.json")
t=a["witness"];need(abs((t["tight_risks"][1]-t["relaxed_risks"][1])-(t["tight_risks"][0]-t["relaxed_risks"][0])-55.5)<1e-12,"theory witness")
a=j("data/payoff_macro40_godwit_resource_asymmetry_results_20261210.json")
need(a["rows"][0][3]<0<a["rows"][1][3],"godwit opposite proxies")
a=j("data/payoff_macro41_individual_fuel_results_20261210.json")
need(a["primary"]["partial_r2"]<.002 and a["sensitivity"]["leave_year_out"]["2018"]>0,"fuel sensitivity")
need("Submission HOLD" in m and "No direct joint biological test" in m,"claim boundary")
need("2.3 Common feasibility" in m and "AI assistance and verification" in m,"missing review revision")
out={"status":"PASS_SYNTHESIS_PINS_AND_ANCHORS","pinned_source_files":len(manifest["source_report_and_data_pins"]),"macro_ids":19,"figure_links":len(imgs),"environment_policy_checks":12,"no_new_fits":True,"local_archive_check":"separate earlier CRC/SHA256 verification; not rerun here"}
print(json.dumps(out,indent=2))
