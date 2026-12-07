"""Move an existing drawer assembly from one layout version to another, in place.

Each instance is matched to its slot in the old layout (same part, nearest position). Pieces
whose length changes are deleted and re-inserted at the new length; everything else is just
moved. The "Lock layout (Claude)" Group is suppressed while editing and then rebuilt with
every instance. Keeps the assembly tab, its BOM tab and its folder.

Usage: python3 update_assembly_layout.py <workspace id> <assembly id> <old version> <new version> [--lowered]
"""
import sys

import bethany_layout as lay
import build_assembly_onshape as b
from onshape_api import api, DOC

LOCK = "Lock layout (Claude)"


def plan(version, lowered):
    lay.N = lay.build_nodes(version)
    b.D = lay.N["NW"][1]
    return {p[6]: p for p in b.placements(lowered)}


def group_feature(base):
    for f in api("GET", f"{base}/features").get("features", []):
        m = f.get("message", f)
        if m.get("name") == LOCK:
            return m
    return None


def set_group(base, feat, instance_ids, suppressed):
    feat = dict(feat)
    feat["suppressed"] = suppressed
    for p in feat["parameters"]:
        if p.get("parameterId") == "occurrencesQuery":
            p["queries"] = [{"btType": "BTMInidividualOccurrenceQuery-626", "path": [i]} for i in instance_ids]
    r = api("POST", f"{base}/features/featureid/{feat['featureId']}", {"feature": feat})
    return r.get("featureState", {}).get("featureStatus")


def main(wid, asm, old_v, new_v, lowered):
    base = f"/assemblies/d/{DOC}/w/{wid}/e/{asm}"
    old, new = plan(old_v, lowered), plan(new_v, lowered)
    lock = group_feature(base)
    if lock:
        print("suppress lock:", set_group(base, lock, [], True) if False else
              api("POST", f"{base}/features/featureid/{lock['featureId']}",
                  {"feature": dict(lock, suppressed=True)}).get("featureState", {}).get("featureStatus"))

    d = api("GET", base)
    ts = {tuple(o["path"]): o["transform"] for o in d["rootAssembly"]["occurrences"]}
    free = dict(old)
    moved = replaced = same = 0
    for inst in d["rootAssembly"]["instances"]:
        t = ts[(inst["id"],)]
        x, y = t[3] * 1000, t[7] * 1000
        label = min((l for l, p in free.items() if p[0] == inst["elementId"]),
                    key=lambda l: (free[l][3] - x) ** 2 + (free[l][4] - y) ** 2)
        o = free.pop(label)
        n = new[label]
        want = b.transform(n[3], n[4], n[5])
        if (o[0], o[2]) != (n[0], n[2]):
            api("DELETE", f"{base}/instance/nodeid/{inst['id']}")
            before = {i["id"] for i in api("GET", base)["rootAssembly"]["instances"]}
            api("POST", f"{base}/instances", {"documentId": DOC, "elementId": n[0], "partId": n[1],
                                              "isAssembly": False, "isWholePartStudio": False,
                                              "configuration": n[2]})
            new_id = [i["id"] for i in api("GET", base)["rootAssembly"]["instances"] if i["id"] not in before][0]
            api("POST", f"{base}/occurrencetransforms",
                {"occurrences": [{"path": [new_id]}], "transform": want, "isRelative": False})
            replaced += 1
            print(f"  replaced {label}: {o[2]} -> {n[2]}")
        elif max(abs(a - c) for a, c in zip(want, t)) > 1e-9:
            api("POST", f"{base}/occurrencetransforms",
                {"occurrences": [{"path": [inst["id"]]}], "transform": want, "isRelative": False})
            moved += 1
        else:
            same += 1
    assert not free, f"unmatched slots: {list(free)}"
    print(f"replaced {replaced}, moved {moved}, unchanged {same}")
    if lock:
        ids = [i["id"] for i in api("GET", base)["rootAssembly"]["instances"]]
        print("lock rebuilt:", set_group(base, group_feature(base), ids, False), len(ids), "parts")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], "--lowered" in sys.argv)
