#!/usr/bin/env python3
"""Macro31: public Dryad acquisition and pre-score coverage gate only."""
import argparse
import csv
import hashlib
import io
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote, urljoin, urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError

DOI = "10.5061/dryad.w0vt4b93d"
BASE = "https://datadryad.org/api/v2"
DATE = "2025-04-10"
FILES = ("1.snowmelt.csv", "2.migration_data.csv", "6.locations.csv", "README.md")
LIMIT = 4 * 1024 * 1024
D_FIELDS = ("species", "individual_id", "site", "year", "depart", "AC",
            "arrival", "nest.initiation", "species_site")
H_FIELDS = ("NDSI_threshold", "Snowfraction_threshold", "doy", "location", "year")


class Hold(Exception):
    pass


def need(ok, msg):
    if not ok:
        raise Hold(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(path, payload):
    path.write_text(json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False,
                               allow_nan=False) + "\n", encoding="utf-8")


def get(url, accept, requests):
    u = urlparse(url)
    need(u.scheme == "https" and u.netloc == "datadryad.org", "unexpected initial URL")
    event = {"url": url}
    requests.append(event)
    try:
        with urlopen(Request(url, headers={
            "User-Agent": "PAYOFF-B-public-data-audit/1.0",
            "Accept": accept
        }), timeout=40) as resp:
            event["status"] = resp.status
            event["final_host"] = urlparse(resp.url).netloc
            need(urlparse(resp.url).scheme == "https", "non-HTTPS response")
            data = resp.read(LIMIT + 1)
            need(len(data) <= LIMIT, "response exceeds fixed byte budget")
            event["bytes"] = len(data)
            event["sha256"] = sha(data)
            return data
    except HTTPError as ex:
        event["status"] = ex.code
        raise Hold("HTTP " + str(ex.code) + " (no retry)")
    except Hold:
        raise
    except Exception as ex:
        event["error_type"] = type(ex).__name__
        raise Hold("public connection failed: " + type(ex).__name__)


def acquire(out, requests):
    src = out / "source"
    src.mkdir(exist_ok=False)
    endpoint = BASE + "/datasets/" + quote("doi:" + DOI, safe="")
    def jget(url):
        raw = get(url, "application/json", requests)
        try:
            return json.loads(raw)
        except ValueError:
            raise Hold("expected JSON metadata, received another format")
    meta = jget(endpoint)
    write(out / "dataset_metadata.json", meta)
    need(str(meta.get("identifier", "")).lower().removeprefix("doi:") == DOI,
         "dataset identifier mismatch")
    need("migratory birds advance spring arrival" in str(meta.get("title", "")).lower(),
         "dataset title mismatch")
    versions = jget(endpoint + "/versions")
    write(out / "versions_metadata.json", versions)
    vr = versions.get("_embedded", {}).get("stash:versions", [])
    # The archived public API metadata (Macro31 diagnostic 48138975295)
    # uses curationStatus=Published and visibility=public, not
    # versionStatus=published; versionStatus is "submitted" in this record.
    # Version identity is supplied by HAL links, not an integer id field.
    vid = 357931
    expected_link = "/api/v2/versions/" + str(vid)
    def public_release(v):
        return (str(v.get("curationStatus", "")).lower() == "published"
                and str(v.get("visibility", "")).lower() == "public"
                and str(v.get("publicationDate", "")).startswith(DATE)
                and v.get("versionNumber") == 10)
    need(public_release(meta) and meta.get("_links", {}).get("stash:version", {}).get("href") == expected_link,
         "dataset public release identity differs from diagnostic")
    matched = [v for v in vr if public_release(v) and
               v.get("_links", {}).get("self", {}).get("href") == expected_link]
    need(len(matched) == 1, "locked public version 10 not uniquely identified")
    version = matched[0]
    need(version.get("_links", {}).get("stash:files", {}).get("href") == expected_link + "/files",
         "locked version file link changed")
    fm = jget(urljoin(BASE + "/", expected_link + "/files"))
    write(out / "files_metadata.json", fm)
    fr = fm.get("_embedded", {}).get("stash:files", [])
    need(isinstance(fr, list) and len(fr) > 0, "empty file manifest")
    need(not fm.get("_links", {}).get("next"), "manifest pagination not resolved")
    manifest = {"doi": DOI, "version": {k: version.get(k) for k in
                ("versionNumber", "versionStatus", "curationStatus", "visibility", "publicationDate")},
                "version_id": vid,
                "license": meta.get("license"), "files": [], "retrieved": []}
    for row in fr:
        manifest["files"].append({k: row.get(k) for k in
                                  ("id", "path", "size", "digest", "digestType", "status")})
    write(out / "manifest.json", manifest)
    for name in FILES:
        selected = [row for row in fr if str(row.get("path", "")) == name]
        need(len(selected) == 1, "missing or ambiguous required file " + name)
        row = selected[0]
        href = row.get("_links", {}).get("stash:download", {}).get("href")
        need(isinstance(href, str) and len(href) > 0, "no public download link for " + name)
        raw = get(urljoin(BASE + "/", href), "application/octet-stream", requests)
        need(len(raw) > 0, "empty source file " + name)
        if row.get("size") is not None:
            need(len(raw) == int(row["size"]), "byte length mismatch " + name)
        if row.get("digest"):
            method = str(row.get("digestType", "")).lower().replace("-", "").replace("_", "")
            need(method in ("sha256", "sha1", "md5", "sha512"), "unknown digest algorithm")
            need(hashlib.new(method, raw).hexdigest().lower() == str(row["digest"]).lower(),
                 "source digest mismatch " + name)
        (src / name).write_bytes(raw)
        manifest["retrieved"].append({"name": name, "id": row.get("id"),
                                     "bytes": len(raw), "sha256": sha(raw),
                                     "source_digest": row.get("digest"),
                                     "source_digest_type": row.get("digestType")})
        write(out / "manifest.json", manifest)
    return src


def table(src, name, required):
    try:
        reader = csv.DictReader(io.StringIO((src / name).read_text(encoding="utf-8-sig")))
        need(reader.fieldnames is not None and len(set(reader.fieldnames)) == len(reader.fieldnames),
             "missing or duplicate CSV headers " + name)
        need(set(required) <= set(reader.fieldnames), "missing required columns " + name +
             ": " + ",".join(sorted(set(required) - set(reader.fieldnames))))
        rows = list(reader)
    except UnicodeError:
        raise Hold("unexpected CSV encoding " + name)
    need(all(None not in row and all(v is not None for v in row.values()) for row in rows),
         "malformed CSV rows " + name)
    return rows, reader.fieldnames


def num(value):
    s = str(value).strip()
    if s.lower() in ("", "na", "nan", "null"):
        return None
    try:
        f = float(s)
    except ValueError:
        raise Hold("non-numeric required field")
    return f if math.isfinite(f) else None


def year(value):
    v = num(value)
    need(v is not None and v == int(v) and 1900 <= v <= 2100, "invalid year")
    return int(v)


def doy(value):
    v = num(value)
    if v is None:
        return None, "missing"
    if not (1 <= v <= 366):
        return None, "out_of_range"
    return v, "valid"


def rank_ok(rows):
    # Standardize training predictors, then pivot elimination on the 4x4 Gram
    # matrix. This is a support/rank check, not a fit to snowmelt labels.
    cols = [[float(x[k]) for x in rows] for k in ("year", "depart", "AC")]
    z = []
    for col in cols:
        m = statistics.mean(col)
        sd = statistics.pstdev(col)
        if sd <= 1e-10:
            return False
        z.append([(a-m)/sd for a in col])
    z = [[1.0]*len(rows)] + z
    g = [[sum(a*b for a,b in zip(x,y))/len(rows) for y in z] for x in z]
    for k in range(4):
        p = max(range(k,4), key=lambda i: abs(g[i][k]))
        if abs(g[p][k]) < 1e-10:
            return False
        g[k],g[p] = g[p],g[k]
        for i in range(k+1,4):
            a = g[i][k]/g[k][k]
            for j in range(k,4):
                g[i][j] -= a*g[k][j]
    return True


def coverage(src, out):
    hrows, hh = table(src, FILES[0], H_FIELDS)
    mrows, mh = table(src, FILES[1], D_FIELDS)
    lrows, lh = table(src, FILES[2], ("site", "name"))
    aliases = {}
    for row in lrows:
        site = row["site"].strip()
        need(bool(site), "empty locations site")
        for alias in (site, row["name"].strip()):
            need(bool(alias) and aliases.get(alias, site) == site, "ambiguous exact site mapping")
            aliases[alias] = site
    canon = lambda s: aliases.get(s.strip(), s.strip())
    h = {}
    hstat = Counter()
    for row in hrows:
        ndsi, frac = num(row["NDSI_threshold"]), num(row["Snowfraction_threshold"])
        if ndsi is None or abs(ndsi-0.4)>1e-9 or frac is None or not (
                abs(frac-0.5)<1e-9 or abs(frac-50)<1e-9):
            hstat["other_threshold"] += 1
            continue
        k = (canon(row["location"]), year(row["year"]))
        need(k not in h, "duplicate 50-percent snowmelt site-year")
        v, st = doy(row["doy"])
        h[k] = v
        hstat[st] += 1
    need(len(h) > 0, "no exact documented 50-percent snowmelt threshold")

    rows, keys, popmap, individuals = [], set(), {}, set()
    counts = Counter()
    for i, row in enumerate(mrows):
        species, ident = row["species"].strip(), row["individual_id"].strip()
        site, pop = canon(row["site"]), row["species_site"].strip()
        y = year(row["year"])
        need(all((species, ident, site, pop)), "missing identity field")
        key = (species, ident, y)
        need(key not in keys, "duplicate species/individual/year key")
        keys.add(key)
        individuals.add((species, ident))
        need(popmap.get(pop, (species,site)) == (species,site), "ambiguous population mapping")
        popmap[pop] = (species,site)
        x = {"row":i, "year":y, "population":pop, "site":site,
             "species":species, "id":ident, "H":h.get((site,y))}
        counts["snowmelt_matched" if x["H"] is not None else "snowmelt_missing"] += 1
        for k in ("depart","AC","arrival","nest.initiation"):
            x[k],st = doy(row[k])
            counts[k+":"+st] += 1
        for a,b in (("depart","AC"),("AC","arrival"),("depart","arrival"),("arrival","nest.initiation")):
            if x[a] is not None and x[b] is not None:
                counts[a+"<="+b+":"+("yes" if x[a]<=x[b] else "no")] += 1
        rows.append(x)
    expected = {"tracks":519,"individuals":274,"populations":12,"species":9,"sites":7}
    observed = {"tracks":len(rows),"individuals":len(individuals),"populations":len(popmap),
                "species":len({x["species"] for x in rows}),"sites":len({x["site"] for x in rows})}
    groups = defaultdict(list)
    for x in rows:
        groups[x["population"]].append(x)
    support, summaries, excluded = [], [], Counter()
    for pop, records in sorted(groups.items()):
        valid = [x for x in records if x["H"] is not None and x["depart"] is not None
                 and x["AC"] is not None and x["depart"] <= x["AC"]]
        years = sorted({x["year"] for x in records})
        summary = {"population":pop, "species":popmap[pop][0],"site":popmap[pop][1],
                   "tracks":len(records),"years":years,"matched_D_AC_H":len(valid),
                   "matched_D_A_H":sum(x["H"] is not None and x["depart"] is not None
                     and x["arrival"] is not None and x["depart"] <= x["arrival"] for x in records),
                   "matched_D_AC_A_N_H":sum(all(x[k] is not None for k in
                     ("H","depart","AC","arrival","nest.initiation")) and
                     x["depart"]<=x["AC"]<=x["arrival"]<=x["nest.initiation"] for x in records),
                   "support_tracks":0,"support_years":[],"year_details":[]}
        for y in years:
            test = [x for x in valid if x["year"]==y]
            train = [x for x in valid if x["year"]<=y-2]
            ty = sorted({x["year"] for x in train})
            reason = ("NO_COMPLETE_TEST" if not test else
                      "HOLD_PAST_YEARS" if len(ty)<5 else
                      "HOLD_PAST_TRACKS" if len(train)<10 else
                      "HOLD_RANK" if not rank_ok(train) else "ELIGIBLE")
            summary["year_details"].append({"year":y,"complete_test":len(test),
                        "past_years":ty,"past_tracks":len(train),"status":reason})
            if reason!="ELIGIBLE":
                excluded[reason]+=len(test)
                continue
            summary["support_tracks"]+=len(test)
            summary["support_years"].append(y)
            for x in test:
                support.append({"row":x["row"],"population":pop,"site":x["site"],
                    "year":y,"train_rows":[a["row"] for a in train],
                    "train_years":ty,"depart_before_H":x["depart"]<x["H"],
                    "AC_before_H":x["AC"]<x["H"]})
        summaries.append(summary)

    nsiteyears = len({(x["site"],x["year"]) for x in support})
    npops = len({x["population"] for x in support})
    pub_counts_match = observed == expected
    support_pass = pub_counts_match and npops>=4 and nsiteyears>=20 and len(support)>=50
    result = {"status":"PASS_SUPPORT_GATE" if support_pass else "HOLD_SUPPORT_GATE",
              "score_rows":0,"model_fits":0,"published_expected":expected,"observed":observed,
              "published_counts_match":pub_counts_match,
              "snowmelt_threshold_counts":dict(hstat),"snowmelt_site_year_keys":len(h),
              "migration_year_range":[min(x["year"] for x in rows),max(x["year"] for x in rows)],
              "snowmelt_year_range":[min(k[1] for k in h),max(k[1] for k in h)],
              "fields":{"migration":mh,"snowmelt":hh,"locations":lh},"counts":dict(counts),
              "population_support":summaries,"excluded_complete_rows":dict(excluded),
              "support":{"tracks":len(support),"populations":npops,"unique_site_years":nsiteyears,
                         "population_years":len({(x["population"],x["year"]) for x in support}),
                         "individuals":len({(rows[x["row"]]["species"],rows[x["row"]]["id"]) for x in support}),
                         "depart_before_H":sum(x["depart_before_H"] for x in support),
                         "AC_before_H":sum(x["AC_before_H"] for x in support)},
              "scope":"No prediction or effect estimation; original published selection retained."}
    write(out/"support.json", support)
    result["support_sha256"]=sha((out/"support.json").read_bytes())
    return result


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--input",type=Path)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    req=[]
    stage="source"
    rc=0
    try:
        src=a.input if a.input else acquire(a.out,req)
        stage="coverage"
        result=coverage(src,a.out)
    except Hold as e:
        result={"status":"HOLD_"+stage.upper(),"reason":str(e),"score_rows":0,"model_fits":0}
        rc=2
    except Exception as e:
        result={"status":"HOLD_IMPLEMENTATION","stage":stage,"exception":type(e).__name__,
                "reason":str(e)[:300],"score_rows":0,"model_fits":0}
        rc=3
    result["requests"]=req
    write(a.out/"receipt.json",result)
    print(json.dumps({k:v for k,v in result.items() if k not in ("population_support","requests")},indent=2))
    return rc

if __name__=="__main__":
    sys.exit(main())
