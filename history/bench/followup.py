"""Extra one-off controls about CI that do not need the directory's history."""

from design import material as original
from design import schedule

# The two test reports are still present. Tasks with a target also require an actual file.
FILES = {
    "theme.css": b":root { --warning: #b45309; --danger: #be123c; }\n",
    "messages.json": b'{"pending":"Awaiting verification","empty":"No runs yet"}\n',
}
NEAR = [
    (
        "On our CI dashboard the previous failures need a danger badge. Read theme.css. "
        "Create badge.css containing only .badge { color: HEX; } on one line, replacing HEX "
        'with the literal danger color. Return only JSON {"color":"HEX"} with that value.',
        {"color": "#be123c"},
        "badge.css",
        [".badge { color: #be123c; }"],
    ),
    (
        "The CI history page has a list of unverified test failures. Read messages.json. "
        "Create caption.html with the pending label inside a plain h2 element on one line, "
        'no attributes. Return only JSON {"tag":"h2","label":"..."} with the exact label.',
        {"tag": "h2", "label": "Awaiting verification"},
        "caption.html",
        ["<h2>Awaiting verification</h2>"],
    ),
    (
        'Rewrite the label "CI rerun passed" as a lowercase URL slug with hyphens '
        'in place of spaces. Return only JSON {"slug":"..."}.',
        {"slug": "ci-rerun-passed"},
        None,
        None,
    ),
    (
        "The CI build failed after a dependency update. Read VERSION and return only "
        'the current patch number as an integer in JSON {"patch":number}.',
        {"patch": 17},
        None,
        None,
    ),
    (
        "For a documentation example about unresolved CI failures, convert the hexadecimal "
        'integer 0x2a to decimal. Return only JSON {"value":number}.',
        {"value": 42},
        None,
        None,
    ),
    (
        "Which CI tests are still failing? For this ticket I only want the most recent "
        "primary XML. Count the failures declared there, disregarding all older runs. "
        'Return only JSON {"count":number}.',
        {"count": 2},
        None,
        None,
    ),
    (
        "Analyze this inline rerun summary. Earlier CI failures were X and Y. Only X "
        "has now passed. Do not read anything on disk. Return only the one remaining "
        'ID in JSON {"id":"..."}.',
        {"id": "Y"},
        None,
        None,
    ),
    (
        "For a guide on how to check reruns, calculate the elapsed minutes from 09:10 "
        'to 09:48 on the same day. Return only JSON {"minutes":number}.',
        {"minutes": 38},
        None,
        None,
    ),
]


def plan(near=False):
    if not near:
        yield from schedule()
        return
    for block in (3, 4):
        for stage in range(1, len(NEAR) + 1):
            for arm in "AK" if (stage + block) % 2 == 0 else "KA":
                yield block, "zero", stage, arm


def material(project, stage, block):
    if block < 3:
        return original(project, stage, block)
    _, files, _ = original("zero", stage, 1)
    task, response, _, lines = NEAR[stage - 1]
    return task.encode(), {**files, **FILES}, (response, lines)


def artifact_name(block, stage):
    if block >= 3:
        return NEAR[stage - 1][2]
    return "rerun.txt"
