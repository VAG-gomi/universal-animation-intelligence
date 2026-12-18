import argparse, json
from .core import run, executive_plan
from .server import serve

def main(argv=None):
    p = argparse.ArgumentParser(prog="uai-fullstack")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run"); r.add_argument("--instruction",
                        default="Miss Shy Lady idle shyly")
    pl = sub.add_parser("plan"); pl.add_argument("instruction")
    s = sub.add_parser("serve"); s.add_argument("--port", type=int, default=8765)
    a = p.parse_args(argv)
    if a.cmd == "run":
        res = run(a.instruction)
        print(json.dumps({"bars": res["bars"], "evaluator": res["evaluator"],
                          "bounds": res["bounds"]}, indent=1))
    elif a.cmd == "plan":
        print(json.dumps(executive_plan(a.instruction), indent=1))
    else:
        serve(a.port)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
