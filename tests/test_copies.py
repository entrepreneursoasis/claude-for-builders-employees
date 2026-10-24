"""Shared files are copied into each skill that needs them (a skill never reads another skill's folder,
so Customize can't break it). This keeps the copies identical. Usage: python3 tests/test_copies.py
"""
import sys, os, filecmp
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugins")
PAIRS = [("eo-pa/skills/1-pa-triage/references/buckets.md", "eo-pa/skills/2-pa-ceo-brief/references/buckets.md"),
         ("eo-sms/skills/2-sms-infographic/scripts/render.py", "eo-sms/skills/3-sms-carousel/scripts/render.py")]
fails = 0
for a, b in PAIRS:
    ok = filecmp.cmp(os.path.join(R, a), os.path.join(R, b), shallow=False)
    fails += not ok
    print("%s  %s == %s" % ("PASS" if ok else "FAIL", a, b))
sys.exit(1 if fails else 0)
