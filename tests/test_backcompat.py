"""Backward compatibility: with no Config.musework / Sample.bins the generated fcls, job keys and
study.json of studies/run1a_joint_reco_2026_12.py are identical to the committed golden hashes
(tests/data/fcl_golden.json, made with the code before Config.musework existed).
Run: python3 tests/test_backcompat.py            (check)
     python3 tests/test_backcompat.py --regen    (rewrite the golden file; only for intended changes)
"""
import hashlib
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from trkcondtuning import fclgen
from trkcondtuning.study import load_study

GOLDEN = os.path.join(HERE, "data", "fcl_golden.json")
KINDS = {"signal": ("trig", "stage", "redigi", "reco", "ntuple"), "background": ("trig", "timing"), "cosmic": ("trig",)}


def _h(t: str) -> str:
    return hashlib.sha1(t.encode()).hexdigest()[:16]


def fcl_hashes(study_file: str = "run1a_joint_reco_2026_12") -> dict:
    study = load_study(study_file)
    wd = tempfile.mkdtemp(prefix="tct_test_")
    out = {}
    for c in study.configs():
        for s in study.samples:
            for k in KINDS[s.role]:
                if k in ("trig", "stage", "timing"):
                    t = fclgen.trig_fcl(study, c, s, wd, k)
                elif k == "redigi":
                    t = fclgen.redigi_fcl(study, c, s, wd)
                elif k == "reco":
                    t = fclgen.reco_fcl(study, c, wd)
                else:
                    t = fclgen.ntuple_fcl(study, c, wd)
                out[f"{c.name}/{s.name}/{k}"] = _h(t)
    sj = study.to_json()
    out["study.json"] = _h(json.dumps(sj, sort_keys=True))
    return out


def test_fcls_unchanged():
    new = fcl_hashes()
    gold = json.load(open(GOLDEN))
    assert set(new) == set(gold), (set(new) ^ set(gold))
    bad = [k for k in gold if new[k] != gold[k]]
    assert not bad, f"generated fcl / study.json changed for {bad}"
    assert len(gold) > 10


if __name__ == "__main__":
    if "--regen" in sys.argv:
        json.dump(fcl_hashes(), open(GOLDEN, "w"), indent=1, sort_keys=True)
        print("wrote", GOLDEN)
    else:
        test_fcls_unchanged()
        print("ok test_fcls_unchanged")
