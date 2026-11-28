"""One-time GCC artifact cleanup: exact approved superseded IDs plus inventory.
Never delete runs, releases, branches, commits, or unmatched artifacts."""
import collections
import json
import os
import urllib.request
import urllib.error

REPO="cpuhater1234/global-champions-cricket"
assert os.environ["GITHUB_REPOSITORY"].lower()==REPO
assert os.environ["GITHUB_REF"]=="refs/heads/qa/v117-final-acceptance"
base="https://api.github.com/repos/"+REPO
headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"}
def api(path,method="GET"):
    req=urllib.request.Request(base+path,headers=headers,method=method)
    with urllib.request.urlopen(req,timeout=60) as response:
        data=response.read()
        return json.loads(data) if data else None

# Exact IDs from the previous run-by-run inventory. Both are superseded
# screen evidence, not a release or certified standalone build.
targets={
    15242643862:{"name":"GCC-v117-pinned-visual-gallery","size_in_bytes":14362284,"run":46096362055,"replacement":15243957489},
    15244267482:{"name":"GCC-home-menu-screen-evidence","size_in_bytes":8686867,"run":46098755473,"replacement":15244842099},
}
artifacts=[]
page=1
while True:
    batch=api(f"/actions/artifacts?per_page=100&page={page}")["artifacts"]
    artifacts.extend(batch)
    if len(batch)<100:break
    page+=1
    if page>1000:raise RuntimeError("Inventory pagination limit reached; no deletions made")
active=[a for a in artifacts if not a["expired"]]
byid={a["id"]:a for a in active}
print(json.dumps({"inventory_count":len(artifacts),"unexpired_count":len(active),"unexpired_bytes":sum(a["size_in_bytes"] for a in active)},indent=2),flush=True)
groups=collections.defaultdict(lambda:{"count":0,"bytes":0,"oldest":None,"newest":None})
for a in active:
    g=groups[a["name"]];g["count"]+=1;g["bytes"]+=a["size_in_bytes"]
    date=a["created_at"];g["oldest"]=min(g["oldest"] or date,date);g["newest"]=max(g["newest"] or date,date)
print("Largest artifact families (inventory only):",flush=True)
for name,g in sorted(groups.items(),key=lambda item:-item[1]["bytes"])[:40]:
    print(json.dumps({"name":name,**g}),flush=True)
print("Largest individual artifacts (inventory only):",flush=True)
for a in sorted(active,key=lambda item:-item["size_in_bytes"])[:50]:
    print(json.dumps({k:a.get(k) for k in ("id","name","size_in_bytes","created_at","workflow_run","digest")}),flush=True)
# Validate the complete deletion set before making any changes.
eligible=[]
for aid,t in targets.items():
    a=byid.get(aid)
    if not a:
        print(f"SKIP {aid}: absent or expired",flush=True);continue
    replacement=byid.get(t["replacement"])
    assert replacement and replacement["name"]==a["name"],f"Replacement missing or changed for {aid}"
    assert replacement["created_at"]>=a["created_at"],f"Replacement date invalid for {aid}"
    assert a["name"]==t["name"] and a["size_in_bytes"]==t["size_in_bytes"]
    assert a["workflow_run"]["id"]==t["run"]
    run=api(f"/actions/runs/{t['run']}")
    assert run["status"]=="completed" and run["head_branch"]=="qa/v117-final-acceptance"
    eligible.append(a)
deleted=[]
for a in eligible:
    api(f"/actions/artifacts/{a['id']}","DELETE")
    deleted.append({"id":a["id"],"name":a["name"],"bytes":a["size_in_bytes"]})
    print("DELETED "+json.dumps(deleted[-1]),flush=True)
result={"deleted":deleted,"deleted_bytes":sum(a["bytes"] for a in deleted),"remaining_estimated_bytes":sum(a["size_in_bytes"] for a in active)-sum(a["bytes"] for a in deleted)}
print(json.dumps(result,indent=2),flush=True)
with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as f:
    f.write("## GCC artifact cleanup\n\n")
    f.write(f"Inventory: {len(active)} unexpired artifacts, {sum(a['size_in_bytes'] for a in active):,} bytes.\n\n")
    f.write(f"Deleted {len(deleted)} verified superseded artifacts ({result['deleted_bytes']:,} bytes). Git commits and release refs untouched.\n\n")
    for a in deleted:f.write(f"- {a['id']}: {a['name']} ({a['bytes']:,} bytes)\n")
