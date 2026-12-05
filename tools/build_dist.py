"""Build the Skool fallback channel, written to dist/: per employee the plugin twice and two working folders.

  dist/eo-xx.plugin             the plugin, same bytes as the zip: in Cowork it opens with a preview and an Accept button
  dist/eo-xx.zip                the plugin (Customize, Plugins, Add, upload)
  dist/eo-xx-workspace.zip      an empty working folder my-company-XX/: START-HERE.md, input/, deliverables/
  dist/eo-xx-itqan-practice.zip itqan-XX-practice/: the same folder filled with the Itqan Engineering practice inputs
  dist/eo-stress-pack.zip       stress-pack/: messy files and prompts for the team's stress test
  dist/eo-pa-skill-5-meeting-followup.zip  5-pa-meeting-followup/ and the Arabic add guide: a standalone skill a student
                                injects into eo-pa with P7PA and /9-pa-customize

Usage: python3 tools/build_dist.py
Standard library only. Each zip is rebuilt from scratch; nothing outside dist/ is touched. Anything else in dist/
(old builds, a customized copy that shares a real plugin's name) is removed first and listed.
"""
import os, sys, shutil, zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DIST = os.path.join(ROOT, "dist")
EMPLOYEES = [("eo-pa", "PA", "pa"), ("eo-da", "DA", "da"), ("eo-sms", "SMs", "sms")]
SKIP = (".DS_Store", ".pyc")
EXTRA_ZIP = "eo-pa-skill-5-meeting-followup.zip"
# template placeholders that the practice folder replaces with real files
PLACEHOLDERS = {os.path.join("input", "data", "README.md"), os.path.join("input", "references", "README.md")}


def files_under(base):
    for d, dirs, fs in os.walk(base):
        dirs[:] = [x for x in dirs if x != "__pycache__"]
        for f in sorted(fs):
            if not f.endswith(SKIP):
                full = os.path.join(d, f)
                yield full, os.path.relpath(full, base)


def write_zip(path, entries):
    """entries: list of (source file, name inside the zip). Empty folders get an explicit entry."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        seen = set()
        for src, arc in entries:
            arc = arc.replace(os.sep, "/")
            if arc in seen:
                continue
            seen.add(arc)
            z.write(src, arc)
    with zipfile.ZipFile(path) as z:
        return len(z.namelist())


def outputs():
    names = {"eo-stress-pack.zip", EXTRA_ZIP}
    for name, _, _ in EMPLOYEES:
        names |= {name + ".zip", name + ".plugin", name + "-workspace.zip", name + "-itqan-practice.zip"}
    return names


def clean_dist():
    keep = outputs()
    for entry in sorted(os.listdir(DIST)):
        if entry in keep:
            continue
        path = os.path.join(DIST, entry)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.remove(path)
        print("removed dist/%s" % entry)


def main():
    os.makedirs(DIST, exist_ok=True)
    clean_dist()
    for name, suf, code in EMPLOYEES:
        plugin = os.path.join(ROOT, "plugins", name)
        template = os.path.join(plugin, "workspace-template")
        practice = os.path.join(ROOT, "tests", "golden", code, "workspace")
        if not os.path.isdir(practice):
            sys.exit("STOP: practice folder missing: %s" % practice)

        n = write_zip(os.path.join(DIST, name + ".zip"), list(files_under(plugin)))
        print("dist/%s.zip  %d files" % (name, n))
        shutil.copyfile(os.path.join(DIST, name + ".zip"), os.path.join(DIST, name + ".plugin"))
        print("dist/%s.plugin  %d files" % (name, n))

        top = "my-company-%s" % suf
        n = write_zip(os.path.join(DIST, name + "-workspace.zip"), [(s, os.path.join(top, a)) for s, a in files_under(template)])
        print("dist/%s-workspace.zip  %d files" % (name, n))

        top = "itqan-%s-practice" % suf
        own = {a for _, a in files_under(practice)}
        entries = [(s, os.path.join(top, a)) for s, a in files_under(practice)]
        entries += [(s, os.path.join(top, a)) for s, a in files_under(template) if a not in own and a not in PLACEHOLDERS]
        n = write_zip(os.path.join(DIST, name + "-itqan-practice.zip"), entries)
        print("dist/%s-itqan-practice.zip  %d files" % (name, n))

    stress = os.path.join(ROOT, "tests", "stress-pack")
    n = write_zip(os.path.join(DIST, "eo-stress-pack.zip"), [(s, os.path.join("stress-pack", a)) for s, a in files_under(stress)])
    print("dist/eo-stress-pack.zip  %d files" % n)

    extra = os.path.join(ROOT, "skills-extra")
    entries = [(s, os.path.join("5-pa-meeting-followup", a)) for s, a in files_under(os.path.join(extra, "5-pa-meeting-followup"))]
    # one top-level folder holding SKILL.md, nothing beside it: Claude's skill upload rejects anything else.
    # The student guide (add-5-pa-meeting-followup-ar.md) ships beside the zip, not inside it.
    # same shape as Finder's Compress: the folder entry first, then its files
    with zipfile.ZipFile(os.path.join(DIST, EXTRA_ZIP), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("5-pa-meeting-followup/"), "")
        for src, arc in entries:
            z.write(src, arc.replace(os.sep, "/"))
    n = len([x for x in zipfile.ZipFile(os.path.join(DIST, EXTRA_ZIP)).namelist() if not x.endswith("/")])
    print("dist/%s  %d files" % (EXTRA_ZIP, n))


if __name__ == "__main__":
    main()
