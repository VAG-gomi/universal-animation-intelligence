import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "workspace/uai/src"))
from uai.race38.cora import CoraObserver, step6_observer

ROOT = Path.home() / "workspace/uai"

def test_cora_verified_only():
    s = step6_observer()
    assert s["heldout_recall_ok"] and s["shuffled_control_recall_empty"]
    assert not s["inferred_or_unverified_or_rejected_in_canon"]
    assert s["anchor_strength_after_forget"] == [1.0]

def test_unverified_never_associates():
    c = CoraObserver()
    c.record("correction", "ghosting: unverified idea", "INFERRED")
    assert c.links == {} and c.recall("ghosting") == []

def test_results_bars_and_roadmap():
    r = json.load(open(ROOT / "examples/race38/results.json"))
    assert all(r["bars"].values())
    assert r["main_unchanged"]["maxdiff_main"] == 0
    assert abs(r["main_unchanged"]["spacing_ratio"] - 0.9573) < 0.001
    road = (ROOT / "docs/UAI-FULL-DESIGN-ROADMAP.md").read_text()
    assert "identity/anatomy inside step1+2" in road
    assert "6. **Memory/CORA**" in road and "7. **Long duration" in road

import unittest
class T(unittest.TestCase):
    def test_all(self):
        test_cora_verified_only(); test_unverified_never_associates()
        test_results_bars_and_roadmap()
