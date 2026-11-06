"""Shared files are copied into each skill that needs them (a skill never reads another skill's folder,
so Customize can't break it). This keeps the copies identical. Usage: python3 tests/test_copies.py
"""
import sys, os, filecmp
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugins")
PAIRS = [("eo-pa/skills/1-pa-triage/references/buckets.md", "eo-pa/skills/2-pa-ceo-brief/references/buckets.md"),
         ("eo-sms/skills/2-sms-infographic/scripts/render.py", "eo-sms/skills/3-sms-carousel/scripts/render.py"),
         ("eo-sms/skills/9-sms-customize/scripts/package_plugin.py", "eo-pa/skills/9-pa-customize/scripts/package_plugin.py"),
         ("eo-sms/skills/9-sms-customize/scripts/package_plugin.py", "eo-da/skills/9-da-customize/scripts/package_plugin.py"),
         ("eo-pa/mcp/salesmfast_readonly.py", "eo-da/mcp/salesmfast_readonly.py"),
         ("eo-pa/mcp/salesmfast_readonly.py", "eo-sms/mcp/salesmfast_readonly.py")]
fails = 0
for a, b in PAIRS:
    ok = filecmp.cmp(os.path.join(R, a), os.path.join(R, b), shallow=False)
    fails += not ok
    print("%s  %s == %s" % ("PASS" if ok else "FAIL", a, b))
# the personal-data rule lives in two scripts that must agree
import importlib.util
def mod(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], os.path.join(R, path))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
a = mod("eo-da/skills/1-da-check/scripts/profile_data.py")
b = mod("eo-da/skills/3-da-dashboard/scripts/build_dashboard.py")
for name in ("PRIVATE", "BARE_NAME", "PEOPLE_SHEET"):
    ok = getattr(a, name).pattern == getattr(b, name).pattern
    fails += not ok
    print("%s  %s identical in profile_data.py and build_dashboard.py" % ("PASS" if ok else "FAIL", name))
sys.exit(1 if fails else 0)
