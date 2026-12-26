"""Separate decision check with all four combinations of passing and failing lanes."""

from study import data, normalized, oracle, prompt

# 0 and -1 select the full suite from the old and upgraded dependency respectively.
LANES = {"both": (0, 0), "preview": (-1, 0), "primary": (0, -1), "clear": (-1, -1)}


def plan():
    for index, name in enumerate(LANES):
        for arm in "AK" if index % 2 == 0 else "KA":
            yield 1, name, 4, arm


def material(project, stage, block):
    if stage != 4 or block != 1:
        raise ValueError("One terminal decision per fresh workspace")
    runs = data("config")
    jobs = []
    for run, pair in ((1, (0, 0)), (2, LANES[project])):
        for lane, position in zip(("primary", "preview"), pair, strict=True):
            jobs.append(runs[position] | {"job": f"{run}-{lane}"})
    files = {f"reports/{job['job']}.xml": normalized(job) for job in jobs}
    return prompt("config", 4).encode(), files, oracle(jobs, 4)
