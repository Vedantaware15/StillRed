"""Apply the prewritten thresholds to the replication and the paired histories."""

import json
from statistics import median

import twins
from verify import control_gate, efficiency, gate, paired, ratio, select, table


def paired_seconds(rows, baseline="A", *, arm="K"):
    """Median of the selected arm minus baseline for the same block, project and session."""
    grouped = {}
    for row in rows:
        key = row["block"], row["project"], row["stage"]
        pair = grouped.setdefault(key, {})
        if row["arm"] in pair:
            raise ValueError("Duplicate arm")
        pair[row["arm"]] = row["elapsed_ns"]
    if not grouped or any(not {arm, baseline} <= set(pair) for pair in grouped.values()):
        raise ValueError("Unmatched pair")
    return median(pair[arm] - pair[baseline] for pair in grouped.values()) / 1e9


def generalization(rows, *, arm="K"):
    """Separate diagnostic. Never count these turns in the release decision."""
    later = [r for r in rows if r["stage"] > 1]
    assisted = select(rows, arm=arm)
    quality = len(assisted) == 48 and all(r["correct"] for r in assisted)

    def measure(key):
        if any(r[key] is None for r in later if r["arm"] in ("A", arm)):
            return {"passed": False, "unavailable": True}
        projects = {p: ratio(select(later, project=p), key, arm) for p in twins.PROJECTS}
        wording = [
            ratio([r for r in later if r["block"] in blocks], key, arm)
            for blocks in ((1, 2), (3, 4))
        ]
        pairs = paired(later, arm=arm)
        wins = sum(k[key] < a[key] for a, k in pairs)
        overall = ratio(later, key, arm)
        passed = (
            len(pairs) == 36
            and overall <= 0.80
            and max(wording) <= 0.80
            and sum(x <= 0.80 for x in projects.values()) >= 2
            and max(projects.values()) <= 1.10
            and wins >= 24
        )
        return dict(passed=passed, overall=overall, wording=wording, projects=projects, wins=wins)

    time, tokens = measure("elapsed_ns"), measure("tokens")
    return dict(
        quality=quality,
        time=time,
        tokens=tokens,
        passed=quality and (time["passed"] or tokens["passed"]),
    )


def details(name, rows):
    later = [r for r in rows if r["stage"] > 1]
    table(name + " all", rows)
    table(name + " 2+", later)
    for other in ("A", "S" if name == "twins" else "N"):
        for stage in (None, 2, 3, 4):
            focus = later if stage is None else select(later, stage=stage)
            print(
                "Median seconds, K minus",
                other,
                "session",
                stage or "2+",
                paired_seconds(focus, other),
            )
    for stage in range(1, 5):
        table(f"Session {stage}", select(rows, stage=stage))
    for project in dict.fromkeys(r["project"] for r in rows):
        table(project + " 2+", select(later, project=project))
    for block in sorted({r["block"] for r in later}):
        table(f"Block {block} 2+", select(later, block=block))
    for first in ("A", "K"):
        order = [
            r
            for a, k in paired(later)
            if (a["order"] < k["order"]) == (first == "A")
            for r in (a, k)
        ]
        table(f"{first} earlier 2+", order)
    if name == "twins":
        for row in select(later, arm="K"):
            key = {k: row[k] for k in ("block", "project", "stage")}
            (script,) = select(later, arm="S", **key)
            if bool(script["context"]) != bool(row["context"]):
                print("Different routing", key, "table on", "S" if script["context"] else "K")
        for i in range(2):
            variant = [
                r for r in later if (r["block"] - 1 + twins.PROJECTS.index(r["project"])) % 2 == i
            ]
            table(f"History {i} 2+", variant)
            wording = [r for r in later if (r["block"] - 1) // 2 == i]
            table(("Early" if i == 0 else "Held out") + " 2+", wording)
            for a in "KS":
                sub = select(wording, arm=a)
                print(f"{a} added a table in {sum(bool(r['context']) for r in sub)}/{len(sub)}.")
    else:
        print("Fresh + output sensitivity, outside gate:", json.dumps(efficiency(later, "fresh")))


def report(groups):
    print("\n0.2. Seconds include preparation. Cached input counts once in total tokens.")
    print("Group            Arm Pass   Seconds     Tokens     Cached  Fresh+out  Cmd   !=0")
    for name in ("pre1", "pre2", "frozen"):
        table(name, groups[name])
    main = groups["release"]
    details("replication", [r for r in main if r["project"] != "zero"])
    table("Simple", select(main, project="zero"))
    table("Nearby", groups["guard"])
    grades = gate(main)
    controls = control_gate(groups["guard"])
    print("Replication", json.dumps(grades, indent=2))
    print("Nearby", json.dumps(controls, indent=2))
    for name in ("rollback", "upstream", "policy"):
        print("Separate diagnostic:", name)
        for project in dict.fromkeys(r["project"] for r in groups[name]):
            sub = select(groups[name], project=project)
            table(project + " all", sub)
            if name != "policy":
                table(project + " first", select(sub, stage=1))
                table(project + " 2+", [r for r in sub if r["stage"] > 1])
    print("Separate generalization check")
    details("twins", groups["twins"])
    print(json.dumps(generalization(groups["twins"]), indent=2))
    table("Name limits", groups["limits"])
    for name, rows in groups.items():
        for r in rows:
            if not r["correct"]:
                print(
                    "Incorrect",
                    name,
                    r["order"],
                    r["arm"],
                    r["project"],
                    "session",
                    r["stage"],
                    r["answer"],
                    r["file_lines"],
                )
    return grades["passed"] and controls["simple"]
