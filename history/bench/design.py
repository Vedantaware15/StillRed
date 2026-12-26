"""The complete execution order. Run this file to inspect it without calling a model."""

from controls import FILES, TASKS
from study import data, normalized, oracle, prompt, through

PROJECTS = ("config", "markup", "names")
ORDERS = ("AKN", "KNA", "NAK")


def schedule():
    for block in (1, 2):
        sequence = PROJECTS if block == 1 else PROJECTS[::-1]
        for project in sequence:
            for stage in range(1, 5):
                arms = ORDERS[(PROJECTS.index(project) + stage - 1) % 3]
                for arm in arms if block == 1 else arms[::-1]:
                    yield block, project, stage, arm
        for index in range(len(TASKS)):
            for arm in "AK" if (index + block) % 2 else "KA":
                yield block, "zero", index + 1, arm


def material(project, stage, block):
    if project == "zero":
        task, expected = TASKS[stage - 1]
        reports = through(data("trial"), 2)
        files = FILES.copy()
        answers = expected, None
    else:
        jobs = data(project)
        wording = {0: "probe", 1: "original", 2: "alternate"}[block]
        task = prompt(project, stage, wording)
        reports = through(jobs, stage)
        answers = oracle(jobs, stage)
        files = {}
    for report in reports:
        files["reports/" + report["job"] + ".xml"] = normalized(report)
    return task.encode("utf-8"), files, answers


def project_key(block, project, stage, arm):
    suffix = f"-{stage}" if project == "zero" else ""
    return f"{block}-{project}-{arm}{suffix}"


if __name__ == "__main__":
    for number, (block, project, stage, arm) in enumerate(schedule(), 1):
        task, inputs, _ = material(project, stage, block)
        print(number, block, project, stage, arm, len(inputs), "files", len(task), "task bytes")
