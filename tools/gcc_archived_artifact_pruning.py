"""Bounded retirement of archived October v7.2 routine test artifacts.
Keep representative QA, referenced evidence, tagged commits and all other families."""
import collections
import datetime as dt
import json
from pathlib import Path
import os
import re
import subprocess
import time
import urllib.request
import urllib.error
import urllib.parse

REPO="cpuhater1234/global-champions-cricket"
OLD_BRANCH="work/v7.2-structural-rebuild"
OLD_PIN="d2e11d159203324a03cb172e6bd5043a86673325"
FAMILIES={
 "gcc-v7211-dynasty-resume-qa":"v7211-dynasty-resume-qa.yml",
 "gcc-v7213-midseason-trade-qa":"v7213-midseason-trade-qa.yml",
 "gcc-v7212-offseason-transition-qa":"v7212-offseason-transition-qa.yml",
 "gcc-v729-finals-qa":"v729-finals-qa.yml",
 "gcc-v7214-year-shell-qa":"v7214-year-shell-qa.yml",
 "gcc-v7210-review-qa":"v7210-review-qa.yml",
 "gcc-v727-team-room-qa":"v727-team-room-qa.yml",
 "gcc-v728-season-qa":"v728-season-qa.yml",
 "gcc-v724-signing-qa":"v724-signing-qa.yml",
 "gcc-v726-foundation-save-qa":"v726-foundation-save-qa.yml",
 "gcc-v723-draft-qa":"v723-draft-qa.yml",
 "gcc-v726-preseason-journey":"v726-preseason-journey.yml",
 "gcc-v7215-match-day-qa":"v7215-match-day-qa.yml",
 "gcc-v725-draw-qa":"v725-draw-qa.yml",
}
MAX=600
assert os.environ["GITHUB_REPOSITORY"].lower()==REPO
assert os.environ["GITHUB_REF"]=="refs/heads/qa/v117-final-acceptance"
base="https://api.github.com/repos/"+REPO
headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"}
remaining=1000
def api(path,method="GET"):
    global remaining
    req=urllib.request.Request(base+path,headers=headers,method=method)
    with urllib.request.urlopen(req,timeout=60) as response:
        if response.headers.get("X-RateLimit-Remaining"):
            remaining=int(response.headers["X-RateLimit-Remaining"])
        data=response.read()
        return json.loads(data) if data else None

def pages(path,key):
    separator="&" if "?" in path else "?"
    result=[]
    for n in range(1,101):
        batch=api(f"{path}{separator}per_page=100&page={n}")[key]
        result.extend(batch)
        if len(batch)<100:return result
    raise RuntimeError("Pagination limit exceeded before mutation")

# Confirm the old branch and its rebuild scripts remain intact. No Git mutation.
old_ref=api("/git/ref/heads/"+OLD_BRANCH)["object"]["sha"]
assert old_ref==OLD_PIN,"Historical branch changed; review before pruning"
subprocess.run(["git","fetch","--depth=1","origin","refs/heads/"+OLD_BRANCH],check=True)
assert subprocess.check_output(["git","rev-parse","FETCH_HEAD"],text=True).strip()==OLD_PIN
for filename in FAMILIES.values():
    version=filename.split("-")[0]
    subprocess.run(["git","cat-file","-e",f"{OLD_PIN}:qa/rebuild_{version}.py"],check=True)
    subprocess.run(["git","cat-file","-e",f"HEAD:.github/workflows/archive/{filename}"],check=True)
tags=subprocess.check_output(["git","ls-remote","--tags","origin"],text=True)
protected_shas={line.split()[0] for line in tags.splitlines() if line.strip()}|{OLD_PIN}
protected_runs=set()
protected_artifacts=set()
for ref in ("HEAD",OLD_PIN):
    scan=subprocess.run(["git","grep","-I","-h","-E","actions/(runs|artifacts)/[0-9]+|artifact[_ -]?[Ii][Dd]",ref,"--","*.md","*.txt"],text=True,capture_output=True)
    assert scan.returncode in (0,1),scan.stderr
    for line in scan.stdout.splitlines():
        protected_runs.update(map(int,re.findall(r"actions/runs/(\d+)",line)))
        protected_artifacts.update(map(int,re.findall(r"actions/(?:runs/\d+/)?artifacts/(\d+)",line)))
        protected_artifacts.update(map(int,re.findall(r"(?i)artifact[_ -]?id[\s:=#`]*([0-9]{8,})",line)))

all_artifacts=pages("/actions/artifacts","artifacts")
active=[a for a in all_artifacts if not a["expired"]]
assert len({a["id"] for a in all_artifacts})==len(all_artifacts), "Unstable inventory during pagination"
prior_ids=set(json.loads(os.environ.get("GCC_PRIOR_DELETION_IDS","[]")))
assert prior_ids.isdisjoint(a["id"] for a in all_artifacts), "Previously deleted artifacts still listed"
print(json.dumps({"prior_deletions_reconciled":len(prior_ids),"active_count":len(active),
                  "active_bytes":sum(a["size_in_bytes"] for a in active)}),flush=True)
retained_ids=set()
groups=collections.defaultdict(list)
for a in active:
    run=a.get("workflow_run") or {}
    if (a["name"] in FAMILIES and run.get("head_branch")==OLD_BRANCH
        and run.get("repository_id")==run.get("head_repository_id")==1405122280
        and "2026-10-06T"<=a["created_at"]<"2026-10-08T"):
        groups[a["name"]].append(a)

candidates=[]
for name,items in groups.items():
    # Exact historical workflow path and completed run membership; skip a family if unavailable.
    items.sort(key=lambda a:(a["created_at"],a["id"]))
    if len(items)<20:continue
    try:
        sample=api(f"/actions/runs/{items[-1]['workflow_run']['id']}")
        if sample["path"].split("@")[0]!=".github/workflows/"+FAMILIES[name]:
            print("SKIP workflow path mismatch:",name,sample["path"],flush=True);continue
        query=urllib.parse.urlencode({"branch":OLD_BRANCH,"status":"completed","created":"2026-10-06..2026-10-07"})
        runs=pages(f"/actions/workflows/{sample['workflow_id']}/runs?"+query,"workflow_runs")
    except urllib.error.HTTPError as error:
        print(f"SKIP {name}: cannot verify historical runs ({error.code})",flush=True);continue
    completed={run["id"]:run for run in runs if run["status"]=="completed" and run["head_branch"]==OLD_BRANCH}
    keep={a["id"] for a in items[:2]+items[-10:]}
    keep.add(max(items,key=lambda a:a["size_in_bytes"])["id"])
    # One sample every four hours, and the latest successful and unsuccessful archive.
    bins={}
    for a in items:
        stamp=dt.datetime.fromisoformat(a["created_at"].replace("Z","+00:00"))
        bins[(stamp.date(),stamp.hour//4)]=a["id"]
    keep.update(bins.values())
    for success in (True,False):
        matching=[a for a in items if a["workflow_run"]["id"] in completed and (completed[a["workflow_run"]["id"]]["conclusion"]=="success")==success]
        if matching:keep.add(matching[-1]["id"])
    retained_ids.update(keep)
    eligible=[]
    for a in items:
        run=a["workflow_run"]
        authoritative=completed.get(run["id"])
        if (a["id"] in keep or a["id"] in protected_artifacts or run["id"] in protected_runs
            or run["head_sha"] in protected_shas or not authoritative or authoritative["head_sha"]!=run["head_sha"]):
            continue
        eligible.append(a)
    candidates.extend(eligible)
    print(json.dumps({"family":name,"active":len(items),"eligible":len(eligible),"eligible_bytes":sum(a["size_in_bytes"] for a in eligible),"retained_minimum":len(items)-len(eligible)}),flush=True)

# Prioritize bytes reclaimed, preserve at least 100 requests for unrelated repo activity.
limit=max(0,min(MAX,remaining-100))
selected=sorted(candidates,key=lambda a:-a["size_in_bytes"])[:limit]
print(json.dumps({"eligible":len(candidates),"eligible_bytes":sum(a["size_in_bytes"] for a in candidates),"batch":len(selected),"batch_bytes":sum(a["size_in_bytes"] for a in selected),"rate_remaining":remaining},indent=2),flush=True)
deleted=[]
if os.environ.get("GCC_PRUNE_DRY_RUN")=="1":
    selected=[]
try:
    for a in selected:
        if remaining<=100:break
        try:
            api(f"/actions/artifacts/{a['id']}","DELETE")
        except urllib.error.HTTPError as error:
            if error.code==404:
                print(f"SKIP {a['id']}: no longer present",flush=True);continue
            # Do not retry rate limits or permission failures.
            print(f"STOP deletion at {a['id']}: HTTP {error.code}",flush=True)
            raise
        deleted.append(a)
        print("DELETED "+json.dumps({k:a[k] for k in ("id","name","size_in_bytes","workflow_run")}),flush=True)
        time.sleep(1.05)
finally:
    result={"deleted_count":len(deleted),"deleted_bytes":sum(a["size_in_bytes"] for a in deleted),"remaining_estimated_bytes":sum(a["size_in_bytes"] for a in active)-sum(a["size_in_bytes"] for a in deleted)}
    print(json.dumps(result,indent=2),flush=True)
    with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as f:
        f.write("## Archived v7.2 routine QA cleanup\n\n")
        f.write(f"Deleted {result['deleted_count']} artifacts ({result['deleted_bytes']:,} bytes). Retained protected references, historical source and representative QA from every family.\n\n")
        f.write("Exact deletion IDs and per-family eligibility are in the job log. No workflow runs, releases or source removed.\n")

remaining_artifacts=pages("/actions/artifacts","artifacts")
remaining_ids={a["id"] for a in remaining_artifacts}
assert len(remaining_ids)==len(remaining_artifacts), "Unstable post-cleanup inventory"
assert remaining_ids.isdisjoint(a["id"] for a in deleted), "Deleted artifact still listed"
assert retained_ids<=remaining_ids, "A retained historical sample disappeared"
after=[a for a in remaining_artifacts if not a["expired"]]
family_totals=collections.Counter()
family_counts=collections.Counter()
for artifact in after:
    family_totals[artifact["name"]]+=artifact["size_in_bytes"]
    family_counts[artifact["name"]]+=1
result.update(active_count=len(after), active_bytes=sum(family_totals.values()),
              eligible_before_batch=len(candidates), protected_samples_verified=len(retained_ids),
              largest_remaining_families=[
                  {"name":name,"count":family_counts[name],"bytes":size}
                  for name,size in family_totals.most_common(30)
              ])
print("VERIFIED_INVENTORY "+json.dumps(result),flush=True)
if output_path:=os.environ.get("GCC_PRUNE_RESULT"):
    Path(output_path).write_text(json.dumps(result),encoding="utf-8")
