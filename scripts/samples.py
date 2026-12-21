"""Manifest check and release archive of the test projects.

python scripts/samples.py check            every file belongs to a sample in samples.json, every sample exists
python scripts/samples.py zip <out.zip>    reproducible archive of the samples, samples.json, LICENSE and NOTICE
"""
import json, os, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_FILES = {"README.md", "LICENSE", "NOTICE", "CHANGELOG.md", "samples.json", ".gitattributes", ".gitignore"}
REPO_DIRS = (".git/", ".github/", "scripts/", "local_gsd/")
IN_ZIP = ("samples.json", "LICENSE", "NOTICE")
STORED = (".zap", ".zal")  # already compressed


def manifest():
    with open(os.path.join(ROOT, "samples.json"), encoding="utf-8") as f:
        return json.load(f)


def all_files():
    for dp, dn, fn in os.walk(ROOT):
        for n in fn:
            yield os.path.relpath(os.path.join(dp, n), ROOT).replace(os.sep, "/")


def sample_files(m):
    paths = [p for s in m["samples"] for p in s["paths"]]
    files = []
    for rel in all_files():
        if rel in REPO_FILES or rel.startswith(REPO_DIRS):
            continue
        files.append(rel)
    return paths, files


def owner(rel, paths):
    for p in paths:
        if rel == p or (p.endswith("/") and rel.startswith(p)):
            return p
    return None


def check():
    m = manifest()
    paths, files = sample_files(m)
    problems = []
    names = [s["name"] for s in m["samples"]]
    if len(names) != len(set(names)):
        problems.append("duplicate sample names in samples.json")
    used = set()
    for rel in files:
        p = owner(rel, paths)
        if p is None:
            problems.append("file not in samples.json: " + rel)
        else:
            used.add(p)
    for p in paths:
        if p not in used:
            problems.append("path in samples.json without files: " + p)
    for p in problems:
        print("::error::" + p)
    print(f"{len(m['samples'])} samples, {len(files)} files, {len(problems)} problem(s)")
    return 1 if problems else 0


def build_zip(out):
    if check():
        return 1
    m = manifest()
    _, files = sample_files(m)
    with zipfile.ZipFile(out, "w") as z:
        for rel in sorted(files) + list(IN_ZIP):
            info = zipfile.ZipInfo(rel, date_time=(2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_STORED if os.path.splitext(rel)[1].lower().startswith(STORED) else zipfile.ZIP_DEFLATED
            with open(os.path.join(ROOT, rel), "rb") as f:
                z.writestr(info, f.read())
    print(f"{out}: {os.path.getsize(out) / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "check":
        sys.exit(check())
    if len(sys.argv) == 3 and sys.argv[1] == "zip":
        sys.exit(build_zip(sys.argv[2]))
    sys.exit(__doc__)
