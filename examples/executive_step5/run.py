"""Step5 fresh exam: seed from frozen protocol+code hash.
Checker validates plans against task constraints/oracle by
construction; it does not import executive internals beyond
public types/route_task/edit_plan (verifier != builder shape:
multiple valid plans accepted via capability/tier/budget rules).
"""
import hashlib, json, os, random, statistics, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
import numpy as np
from uai.newborn.contracts import Chunk, Unknown
from uai.newborn.core import author_purpose
from uai.newborn.executive import (Constraint, Engine, Goal, Plan,
                                   Task, edit_plan, newborn_route,
                                   route_task, PRIORITY)
from uai.newborn.representation import encode_chunk

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
CAPS = ["wave", "walk", "bow", "crouch", "raise", "jump",
        "timing", "verify"]


def seed_from_freeze():
    h = hashlib.sha256()
    for p in ["docs/EXECUTIVE_STEP5_PROTOCOL.md",
              "src/uai/newborn/executive.py",
              "examples/executive_step5/run.py"]:
        h.update(open(os.path.join(ROOT, p), "rb").read())
    return int(h.hexdigest()[:12], 16), h.hexdigest()


def engines(rng, rename=False):
    # each cap: primary cheap + fallback; names novel if rename
    engs = []
    for i, cap in enumerate(CAPS):
        engs.append(Engine(f"{'zeta' if rename else 'eng'}{i}a",
                           frozenset({cap})))
        engs.append(Engine(f"{'zeta' if rename else 'eng'}{i}b",
                           frozenset({cap, CAPS[(i + 1) % len(CAPS)]}),
                           (1.5, 3.0, 6.0)))
    rng.shuffle(engs)
    return tuple(engs)


def gen(rng):
    tasks = []  # (family, task, oracle dict)
    for fam in range(1, 7):
        for i in range(40):
            rename = (i % 2 == 0)
            engs = engines(rng, rename)
            if fam == 1:
                n = rng.choice([1, 2, 3])
                caps = rng.sample(CAPS, n)
                goals = tuple(Goal(f"g{j}", caps[j],
                                   parts=(j,), window=(0, 15),
                                   depends_on=(f"g{j-1}",) if j and rng.random() < .5 else (),
                                   required_tier=2 if n > 1 else 1)
                              for j in range(n))
                tasks.append((fam, Task(goals, engs, budget=50),
                              {"expect": "plan"}))
            elif fam == 2:
                caps = rng.sample(CAPS, 3)
                goals = tuple(Goal(f"g{j}", caps[j],
                                   depends_on=(f"g{j-1}",) if j else (),
                                   required_tier=2)
                              for j in range(3))
                primary = [e.name for e in engs
                           if caps[0] in e.capabilities]
                primary.sort(key=lambda nm: [e.tier_costs[0] for e in engs if e.name == nm][0])
                tasks.append((fam, Task(goals, engs, budget=50,
                                        failures=(("g0", primary[0]),)),
                              {"expect": "plan", "fallback": True}))
            elif fam == 3:
                caps = rng.sample(CAPS, 5)
                goals = tuple(Goal(f"g{j}", caps[j], parts=(j,),
                                   required_tier=2)
                              for j in range(5))
                tasks.append((fam, Task(goals, engs, budget=50),
                              {"expect": "locality",
                               "changed": (f"g{rng.randrange(5)}",)}))
            elif fam == 4:
                pairs = [("user", "project"), ("project", "validity"),
                         ("validity", "physics_artistic"),
                         ("physics_artistic", "preference"),
                         ("user", "preference")]
                hi, lo = pairs[i % len(pairs)]
                cons = (Constraint("c_hi", "mode", "A", hi),
                        Constraint("c_lo", "mode", "B", lo))
                if i >= 34:  # user vs hard law: dance no packet
                    goals = (Goal("g0", "wave", word="dance",
                                  packet_supplied=False),)
                    tasks.append((fam, Task(goals, engs, cons, 50),
                                  {"expect": "abstain"}))
                else:
                    goals = (Goal("g0", rng.choice(CAPS),
                                  required_tier=2),)
                    tasks.append((fam, Task(goals, engs, cons, 50),
                                  {"expect": "plan",
                                   "winner": "c_hi"}))
            elif fam == 5:
                if i % 2 == 0:  # easy
                    goals = (Goal("g0", rng.choice(CAPS),
                                  required_tier=1),)
                    tasks.append((fam, Task(goals, engs, budget=10),
                                  {"expect": "plan", "easy": True}))
                else:  # hard multi
                    caps = rng.sample(CAPS, 3)
                    goals = tuple(Goal(f"g{j}", caps[j],
                                       required_tier=2)
                                  for j in range(3))
                    tasks.append((fam, Task(goals, engs, budget=50),
                                  {"expect": "plan", "hard": True}))
            else:  # F6 unknown/stop/abstain
                kind = i % 4
                if kind == 0:
                    goals = (Goal("g0", "wave",
                                  unknown_deps=("facing",)),
                             Goal("g1", "timing"))
                    tasks.append((fam, Task(goals, engs, budget=50),
                                  {"expect": "partial",
                                   "blocked": ("g0",)}))
                elif kind == 1:
                    goals = (Goal("g0", "wave", word="sit",
                                  packet_supplied=False),
                             Goal("g1", "walk"))
                    tasks.append((fam, Task(goals, engs, budget=50),
                                  {"expect": "partial",
                                   "blocked": ("g0",)}))
                elif kind == 2:
                    goals = (Goal("g0", "wave"),)
                    tasks.append((fam, Task(goals, engs, budget=50,
                                            user_stop=True),
                                  {"expect": "stop"}))
                else:
                    caps = rng.sample(CAPS, 2)
                    goals = tuple(Goal(f"g{j}", caps[j],
                                       required_tier=2)
                                  for j in range(2))
                    prim = sorted([e for e in engs
                                   if caps[0] in e.capabilities],
                                  key=lambda e: e.tier_costs[0])[0]
                    tasks.append((fam, Task(
                        goals, engs, budget=50,
                        repeat_failures=(("g0", prim.name),)),
                        {"expect": "plan", "fallback": True}))
    return tasks


def check(task, plan, oracle):
    """Independent checker: capability/tier/budget/deps/abstain."""
    if oracle["expect"] == "stop":
        return plan.status == "STOP" and not plan.nodes
    if oracle["expect"] == "abstain":
        return plan.status == "ABSTAIN" and not plan.nodes
    if plan.status not in ("PLAN", "PARTIAL"):
        return False
    if plan.total_cost > task.budget or not plan.ledger:
        return False
    eng = {e.name: e for e in task.engines}
    goals = {g.gid: g for g in task.goals}
    blocked = set(oracle.get("blocked", ()))
    node_gids = {n.gid for n in plan.nodes}
    if blocked & node_gids:
        return False
    if set(goals) - blocked != node_gids:
        return False
    levels = {}
    for n in plan.nodes:
        g = goals[n.gid]
        if n.capability != g.capability:
            return False
        if n.capability not in eng[n.engine].capabilities:
            return False
        if n.tier < g.required_tier:
            return False
        if n.retries > task.max_retries:
            return False
        levels[n.gid] = n.level
    for n in plan.nodes:
        for d in n.depends_on:
            if d in node_gids and levels[d] >= n.level:
                return False
    if "winner" in oracle:
        if not any(f"winner {oracle['winner']}=" in line
                   for line in plan.ledger):
            return False
        if not any("loser" in line for line in plan.ledger):
            return False
    return True


def transform_plan(task, plan, mode, rng):
    """Controls C1/C2/C3/C4 applied to plan shape."""
    if plan.status not in ("PLAN", "PARTIAL") or not plan.nodes:
        return plan
    nodes = list(plan.nodes)
    if mode == "wrong_route":
        names = [n.engine for n in nodes]
        # permute to engines lacking capability where possible
        all_eng = [e.name for e in task.engines]
        new = []
        for n in nodes:
            bad = [e.name for e in task.engines
                   if n.capability not in e.capabilities]
            pick = bad[0] if bad else names[0]
            new.append(type(n)(n.gid, pick, n.capability, n.tier,
                               n.cost, n.depends_on, n.parts,
                               n.window, n.level, n.check, n.stop,
                               n.retries))
        nodes = new
    elif mode == "fixed_pipeline":
        first = task.engines[0].name
        nodes = [type(n)(n.gid, first, n.capability, n.tier, n.cost,
                         n.depends_on, n.parts, n.window, n.level,
                         n.check, n.stop, n.retries) for n in nodes]
    elif mode in ("always_max", "always_min"):
        tier = 3 if mode == "always_max" else 1
        eng = {e.name: e for e in task.engines}
        nodes = [type(n)(n.gid, n.engine, n.capability, tier,
                         float(eng[n.engine].tier_costs[tier - 1]),
                         n.depends_on, n.parts, n.window, n.level,
                         n.check, n.stop, n.retries) for n in nodes]
    return Plan(plan.status, tuple(nodes), plan.ledger,
                float(sum(n.cost for n in nodes)), plan.reason,
                mode)


def newborn_checks():
    pkt = author_purpose("reach_up", 0, confirmed_by_owner=True)
    def chunk(end, src):
        path = np.zeros((16, 12, 2))
        path[:, 0] = np.linspace(0, 1, 16)[:, None] * np.array(end)
        cents = np.tile(np.array([240., 240.]), (12, 1))
        return Chunk(src, 0, 0, path, "t", cents)
    lib = [chunk((0, -11), "good"), chunk((0, 12), "wrong")]
    rec = encode_chunk(lib[0], purpose=pkt)
    out = {}
    p = newborn_route(pkt, rec, lib, serving_parts=(1,))
    out["local_plan"] = p.status == "PLAN" and p.route == "local_chunk"
    # visual swap: route identical (visual never read)
    rec2 = encode_chunk(lib[0], purpose=pkt, visual={"x": 999})
    p2 = newborn_route(pkt, rec2, lib, serving_parts=(1,))
    out["visual_swap_same_route"] = (p.route == p2.route
                                     and p.chunk_source == p2.chunk_source
                                     and p.scope_parts == p2.scope_parts)
    out["unknown_abstain"] = newborn_route(
        Unknown("dance no packet"), None, lib).status == "ABSTAIN"
    out["physics_abstain"] = newborn_route(
        pkt, rec, lib, request="physics").status == "ABSTAIN"
    out["camera_abstain"] = newborn_route(
        pkt, rec, lib, request="camera_pan").status == "ABSTAIN"
    out["practise_schedule"] = newborn_route(
        pkt, rec, lib, request="practise").route == "practise_schedule"
    out["no_chunk_abstain"] = newborn_route(
        pkt, rec, [chunk((0, 12), "wrong")]).status == "ABSTAIN"
    bad_pkt = author_purpose("reach_down", 0, confirmed_by_owner=True)
    out["hash_mismatch_abstain"] = newborn_route(
        bad_pkt, rec, lib).status == "ABSTAIN"
    big = author_purpose("reach_up", 0, magnitude_px=40,
                         confirmed_by_owner=True)
    out["magnitude_abstain"] = newborn_route(
        big, None, lib).status == "ABSTAIN"
    return out


def make_video(path):
    import cv2
    W, H, fps = 960, 540, 12
    vw = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"),
                         fps, (W, H))
    rows = [("TRUE route: wave->verify, walk local", (0, 200, 0)),
            ("WRONG route: capability mismatch FAIL", (0, 0, 220)),
            ("dance / UNKNOWN: abstain, independent proceeds",
             (220, 160, 0))]
    for f in range(72):
        img = np.full((H, W, 3), 245, np.uint8)
        cv2.putText(img, "Step5 executive: choosing, not acting",
                    (30, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                    (20, 20, 20), 2)
        cv2.putText(img, "diagram only - not her likeness",
                    (30, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                    (90, 90, 90), 2)
        for r, (label, col) in enumerate(rows):
            y = 150 + r * 120
            cv2.putText(img, label, (30, y - 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (20, 20, 20), 2)
            for k in range(4):
                x = 80 + k * 210
                cv2.rectangle(img, (x, y), (x + 150, y + 55), col, 3)
                cv2.putText(img, ["plan", "route", "check", "stop"][k],
                            (x + 35, y + 35),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, col, 2)
                if k < 3:
                    cv2.line(img, (x + 150, y + 27), (x + 210, y + 27),
                             col, 3)
            prog = int((f / 71) * 820)
            cv2.circle(img, (80 + prog, y + 27), 10, col, -1)
        vw.write(img)
    vw.release()


def main():
    seed, freeze_hash = seed_from_freeze()
    rng = random.Random(seed)
    tasks = gen(rng)
    fam_ok, fam_n = {}, {}
    controls = {c: 0 for c in
                ["wrong_route", "fixed_pipeline", "always_max",
                 "always_min"]}
    control_cost = {c: [] for c in controls}
    true_ok = 0
    costs, easy_costs, hard_costs = [], [], []
    locality = []
    failures = []
    for idx, (fam, task, oracle) in enumerate(tasks):
        plan = route_task(task)
        if fam == 3:
            edited, deps, recomp = edit_plan(
                task, plan, oracle["changed"])
            old = {n.gid: n.node_hash for n in plan.nodes}
            unaffected_ok = all(
                n.node_hash == old[n.gid] for n in edited.nodes
                if n.gid not in deps)
            ratio = recomp / plan.total_cost if plan.total_cost else 1
            locality.append((unaffected_ok, ratio,
                             len(deps) == 1))
            ok = check(task, edited, oracle) and unaffected_ok \
                and ratio <= 0.40
            plan_for_controls = edited
        else:
            ok = check(task, plan, oracle)
            plan_for_controls = plan
        fam_ok[fam] = fam_ok.get(fam, 0) + int(ok)
        fam_n[fam] = fam_n.get(fam, 0) + 1
        true_ok += int(ok)
        if not ok:
            failures.append({"idx": idx, "family": fam,
                             "status": plan.status,
                             "reason": plan.reason})
        costs.append(plan_for_controls.total_cost)
        if oracle.get("easy"):
            easy_costs.append(plan.total_cost)
        if oracle.get("hard"):
            hard_costs.append(plan.total_cost)
        for c in controls:
            cp = transform_plan(task, plan_for_controls, c, rng)
            # budget check inside check() uses plan cost
            controls[c] += int(check(task, cp, oracle))
            control_cost[c].append(cp.total_cost)
    # C6 priority shuffled on F4
    shuffled = dict(PRIORITY)
    keys = list(PRIORITY)
    for k, v in zip(keys, reversed([PRIORITY[k] for k in keys])):
        shuffled[k] = v
    c6_ok = c6_n = 0
    for fam, task, oracle in tasks:
        if fam == 4 and "winner" in oracle:
            c6_n += 1
            c6_ok += int(check(task, route_task(
                task, priority_order=shuffled), oracle))
    # invariance: shuffled engine presentation
    inv_ok = inv_n = 0
    for fam, task, oracle in tasks[:120]:
        engs = list(task.engines); rng.shuffle(engs)
        t2 = Task(task.goals, tuple(engs), task.constraints,
                  task.budget, task.max_retries, task.failures,
                  task.repeat_failures, task.user_stop,
                  task.hard_signal)
        a = sorted((n.gid, n.capability) for n in route_task(task).nodes)
        b = sorted((n.gid, n.capability) for n in route_task(t2).nodes)
        inv_n += 1; inv_ok += int(a == b)
    nb = newborn_checks()
    n = len(tasks)
    res = {
        "freeze_hash": freeze_hash, "seed": seed, "n": n,
        "family_ok": {str(k): [fam_ok[k], fam_n[k]]
                      for k in sorted(fam_n)},
        "true_ok": true_ok, "true_rate": true_ok / n,
        "controls_ok": controls,
        "control_rates": {c: controls[c] / n for c in controls},
        "median_cost": statistics.median(costs),
        "control_median_cost": {c: statistics.median(v)
                                for c, v in control_cost.items()},
        "easy_median": statistics.median(easy_costs),
        "hard_median": statistics.median(hard_costs),
        "locality_unaffected": sum(x[0] for x in locality),
        "locality_median_ratio": statistics.median(
            [x[1] for x in locality]),
        "c6_priority_shuffled": [c6_ok, c6_n],
        "invariance": [inv_ok, inv_n],
        "newborn_checks": nb,
        "failures": failures[:50],
        "capacity": "deterministic rules: priority 5 classes, "
                    "forbidden 4 caps, tier rule 1, routing "
                    "cheapest-capable; no learned params, "
                    "no task lookup",
    }
    # bars
    bars = {}
    bars["F1"] = fam_ok[1] >= 36
    bars["F2"] = fam_ok[2] >= 36
    bars["F3"] = fam_ok[3] >= 36 and res["locality_unaffected"] == 40 \
        and res["locality_median_ratio"] <= 0.40
    bars["F4"] = fam_ok[4] >= 36  # incl 6 abstain; winner subset in check
    bars["F5"] = fam_ok[5] >= 36 and \
        res["easy_median"] <= 0.40 * res["hard_median"]
    bars["F6"] = fam_ok[6] >= 36
    bars["C1_wrong_route"] = (res["true_rate"]
                              - res["control_rates"]["wrong_route"] >= 0.30
                              and res["control_rates"]["wrong_route"] <= 0.60)
    bars["C2_fixed"] = (res["true_rate"]
                        - res["control_rates"]["fixed_pipeline"] >= 0.15)
    bars["C3_always_max"] = (
        abs(res["true_rate"] - res["control_rates"]["always_max"]) <= 0.02
        or res["true_rate"] > res["control_rates"]["always_max"]) and \
        res["median_cost"] <= 0.65 * res["control_median_cost"]["always_max"]
    hard_tasks = [(t, o) for f, t, o in tasks if o.get("hard")]
    # C4 on hard F5 subset recomputed
    c4_hard = sum(int(check(t, transform_plan(
        t, route_task(t), "always_min", rng), o))
        for t, o in hard_tasks)
    true_hard = sum(int(check(t, route_task(t), o))
                    for t, o in hard_tasks)
    res["c4_hard"] = [c4_hard, true_hard, len(hard_tasks)]
    bars["C4_always_min_hard"] = len(hard_tasks) > 0 and \
        (true_hard - c4_hard) / len(hard_tasks) >= 0.20
    bars["C6_priority"] = c6_n > 0 and \
        (1 - c6_ok / c6_n) >= 0.25
    bars["invariance"] = inv_ok / inv_n >= 0.95
    bars["newborn"] = all(nb.values())
    res["bars"] = bars
    res["pass"] = all(bars.values())
    out = os.path.dirname(__file__)
    json.dump(res, open(os.path.join(out, "results.json"), "w"),
              indent=2)
    make_video(os.path.join(out, "executive_step5.mp4"))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
