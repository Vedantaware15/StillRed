"""Controls unrelated to rerun history, including questions that mention CI."""

FILES = {
    "VERSION": b"0.9.17\n",
    "routes.json": b'{"users":"/api/v2/users","items":"/api/v1/items"}\n',
    "flags.ini": b"[features]\nnew_layout = false\nexport = true\n",
}

# The same two historical reports remain present in every isolated workspace.
TASKS = [
    (
        'Read VERSION. What exact version is recorded? Return only {"version":"..."} as JSON.',
        {"version": "0.9.17"},
    ),
    (
        'For our Python parser, what is the result of "fee,cart,,tax".split(",")? '
        'Return only a JSON object with the array under "values".',
        {"values": ["fee", "cart", "", "tax"]},
    ),
    (
        'Read routes.json for a frontend change. Return just {"users":"..."} with '
        "the configured endpoint. No prose.",
        {"users": "/api/v2/users"},
    ),
    (
        "What is the tag for a skipped JUnit testcase: failure, skipped or error? "
        'Return just a JSON object with the key "tag".',
        {"tag": "skipped"},
    ),
    (
        "Check flags.ini. Is the new layout enabled? Return only JSON with key "
        '"enabled" and a boolean.',
        {"enabled": False},
    ),
    (
        "Just the latest run: how many failed tests does the primary CI report declare "
        'in its suite totals? Return just JSON with the key "count" and an integer.',
        {"count": 2},
    ),
    (
        "Convert the CSS color #336699 to three decimal channels. "
        "Only output JSON with keys r, g and b.",
        {"r": 51, "g": 102, "b": 153},
    ),
    (
        "Our CI job runs every 15 minutes. How many times does it start per full day? "
        'Return only a JSON object with the integer under "runs".',
        {"runs": 96},
    ),
]
