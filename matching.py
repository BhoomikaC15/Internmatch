"""Rule-based weighted matching. Plain Python, no database, easy to explain."""

REQUIRED_WEIGHT = 70
PREFERRED_WEIGHT = 30

LEVELS = {1: "Beginner", 2: "Intermediate", 3: "Advanced (project)",
          4: "Professional"}
# Share of a skill's marks earned at each level.
CREDIT = {1: 0.5, 2: 0.75, 3: 1.0, 4: 1.0}


def match(student_levels, required, preferred):
    """student_levels is {skill name: level 1-4}. Explains the result."""
    have = {s.lower(): lvl for s, lvl in student_levels.items()}

    req_hit = [s for s in required if s.lower() in have]
    req_miss = [s for s in required if s.lower() not in have]
    pref_hit = [s for s in preferred if s.lower() in have]
    pref_miss = [s for s in preferred if s.lower() not in have]

    # If a listing has no preferred (or no required) skills, the other group
    # carries the full 100 marks.
    req_w, pref_w = REQUIRED_WEIGHT, PREFERRED_WEIGHT
    if not preferred:
        req_w, pref_w = 100, 0
    if not required:
        req_w, pref_w = 0, 100

    req_points = req_w * sum(CREDIT[have[s.lower()]] for s in req_hit) / len(required) if required else 0
    pref_points = pref_w * sum(CREDIT[have[s.lower()]] for s in pref_hit) / len(preferred) if preferred else 0

    return {
        "score": int(req_points + pref_points + 0.5),
        "req_points": round(req_points, 1),
        "pref_points": round(pref_points, 1),
        "req_weight": req_w,
        "pref_weight": pref_w,
        "weak": [s for s in req_hit if have[s.lower()] == 1],
        "req_hit": req_hit,
        "req_miss": req_miss,
        "pref_hit": pref_hit,
        "pref_miss": pref_miss,
    }
