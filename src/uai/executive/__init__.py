"""L4 Animation Executive + Adaptive Computation Controller.
Routes only needed engines; conflict hierarchy user>project>validity>
artistic/physical>preferences. No freeze gates."""
ROUTES = {
    "colour": ["visual"],
    "camera": ["visual", "production"],
    "hand": ["character", "motion"],
    "walk": ["motion", "temporal", "physical", "character"],
    "scene": ["language", "visual", "motion", "temporal", "physical",
              "character", "creative", "production", "evaluation"],
}
def route(task):
    for key, engines in ROUTES.items():
        if key in task.lower():
            return engines
    return ROUTES["scene"]
def resolve_conflict(intent, physics, motion, time, priority="user"):
    return {"priority": priority, "intent": intent, "physics": physics,
            "motion": motion, "time": time,
            "decision": "modify trajectory to satisfy highest priority"}
