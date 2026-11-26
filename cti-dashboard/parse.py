#!/usr/bin/env python3
"""Lê os .md do deepdarkCTI, gera docs/data.json e detecta mudanças vs. a coleta anterior.
Uso: python parse.py <pasta-do-repo-deepdarkCTI> [docs/data.json]"""
import re, json, glob, os, sys, subprocess
from datetime import datetime, timezone
REPO = sys.argv[1] if len(sys.argv) > 1 else "deepdarkCTI"
OUT = sys.argv[2] if len(sys.argv) > 2 else "docs/data.json"
LINK = re.compile(r'\[([^\]]*)\]\(([^)]*)\)')
now = datetime.now(timezone.utc).isoformat(timespec="seconds")
cells = lambda l: [c.strip() for c in l.strip().strip('|').split('|')]

def parse():
    items = []
    for f in sorted(glob.glob(f"{REPO}/*.md")):
        cat = os.path.basename(f)[:-3]
        if cat in ("README", "LICENSE"): continue
        hdr = None
        for line in open(f, encoding="utf-8", errors="ignore"):
            if not line.startswith("|"): continue
            c = cells(line)
            if hdr is None: hdr = [x.lower() for x in c]; continue
            if all(re.fullmatch(r'[-: ]*', x) for x in c): continue
            row = dict(zip(hdr, c)); name = url = ""
            for x in c:
                m = LINK.search(x)
                if m: name, url = m.group(1), m.group(2); break
            if not url:
                url = next((x for x in c if re.match(r'https?://', x)), "")
            status = next((row.get(k, "").upper() for k in hdr if "status" in k), "")
            if not name: name = row.get("name", "")
            if name or url:
                items.append({"cat": cat, "name": name or url, "url": url, "status": status or "N/A"})
    return items

def commits():
    try:
        out = subprocess.run(["git", "-C", REPO, "log", "-80", "--format=%aI|%s"],
                             capture_output=True, text=True, check=True).stdout.strip().split("\n")
        return [{"date": l.split("|", 1)[0], "msg": l.split("|", 1)[1]} for l in out if "|" in l]
    except Exception as e:
        print("commits ignorados:", e); return []

key = lambda i: f'{i["cat"]}|{i["url"] or i["name"]}'
items = parse()
prev = {"items": [], "changes": []}
if os.path.exists(OUT):
    try: prev = json.load(open(OUT, encoding="utf-8"))
    except Exception: pass
changes = prev.get("changes", [])
if prev.get("items"):
    old = {key(i): i for i in prev["items"]}; new = {key(i): i for i in items}
    for k, i in new.items():
        if k not in old:
            changes.append({"t": now, "type": "new", "cat": i["cat"], "name": i["name"], "to": i["status"]})
        elif old[k]["status"] != i["status"]:
            changes.append({"t": now, "type": "status", "cat": i["cat"], "name": i["name"], "from": old[k]["status"], "to": i["status"]})
    for k, i in old.items():
        if k not in new:
            changes.append({"t": now, "type": "removed", "cat": i["cat"], "name": i["name"]})
changes = changes[-500:]
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
json.dump({"generated": now, "items": items, "commits": commits(), "changes": changes},
          open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(f"{len(items)} fontes, {len(changes)} mudanças registradas")
