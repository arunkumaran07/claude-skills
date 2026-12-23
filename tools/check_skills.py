#!/usr/bin/env python3
"""Checks that run on every pull request to this repository.

1. Each skills/<name>/SKILL.md has front matter whose name matches its folder and a
   description of at most 1024 characters without angle brackets.
2. Every file a skill refers to (references/..., scripts/..., assets/...) exists.
3. Every Python script compiles.
4. No private names: the shared skills stay general, with no facility, person or
   local folder names (see PRIVATE below).
5. packages/<name>.zip holds exactly the files of skills/<name>, so the download in the
   README is never older than the skill.

Exit code 0 when everything passes, 1 otherwise. Run locally with
`python3 tools/check_skills.py`.
"""
import hashlib
import py_compile
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
PACKAGES = ROOT / "packages"

# Names that must never appear in the shared skills. Matching ignores case.
PRIVATE = [
    r"\bArun\b", r"Anguraj", r"Vadivel", r"\bMoran\b", r"SickKids",
    r"Hospital for Sick Children", r"Lilia", r"\bBaev\b", r"Craig Simpson",
    r"Reynaud", r"Rosa Da Silva", r"\b[CDE]:\\", r"ForReport", r"ProteomicsNode",
    r"MetabolomicsNode",
]
# Words that must not appear even in this list: sha256 of the lower case word.
PRIVATE_HASHES = {
    "3f1bab7b394abf387772df6f8f8d73cebafb67048afcda7a157107601ee1e3fc",
}
TEXT_SUFFIXES = {".md", ".py", ".R", ".r", ".txt", ".yml", ".yaml", ".json", ".csv",
                 ".tsv", ".cff", ""}
REF = re.compile(r"`?((?:references|scripts|assets)/[A-Za-z0-9_.\-/]+\.[A-Za-z0-9]+)`?")

failures = []


def fail(msg):
    failures.append(msg)


def front_matter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm


def scan_private(name, text):
    for m in re.finditer(r"[A-Za-z0-9]+", text):
        if hashlib.sha256(m.group(0).lower().encode()).hexdigest() in PRIVATE_HASHES:
            line = text.count("\n", 0, m.start()) + 1
            fail(f"private word (hashed list) in {name} line {line}")
    for pat in PRIVATE:
        for m in re.finditer(pat, text, re.I):
            line = text.count("\n", 0, m.start()) + 1
            fail(f"private name {m.group(0)!r} in {name} line {line}")


def main():
    skill_dirs = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    if not skill_dirs:
        fail("no skills found under skills/")
    for sd in skill_dirs:
        sk = sd / "SKILL.md"
        if not sk.is_file():
            fail(f"{sd.name}: SKILL.md missing")
            continue
        text = sk.read_text()
        fm = front_matter(text)
        if fm is None:
            fail(f"{sd.name}: SKILL.md has no front matter")
        else:
            if fm.get("name") != sd.name:
                fail(f"{sd.name}: front matter name is {fm.get('name')!r}")
            desc = fm.get("description", "")
            if not desc:
                fail(f"{sd.name}: description missing")
            if len(desc) > 1024:
                fail(f"{sd.name}: description is {len(desc)} characters (max 1024)")
            if "<" in desc or ">" in desc:
                fail(f"{sd.name}: description contains angle brackets")
        for md in [sk, *sd.glob("references/*.md")]:
            for ref in set(REF.findall(md.read_text())):
                if not (sd / ref).exists():
                    fail(f"{sd.name}: {md.relative_to(sd)} refers to {ref}, which is missing")
        for py in sd.rglob("*.py"):
            try:
                py_compile.compile(str(py), doraise=True)
            except py_compile.PyCompileError as e:
                fail(f"{py.relative_to(ROOT)} does not compile: {e.msg}")

        z = PACKAGES / f"{sd.name}.zip"
        if not z.is_file():
            fail(f"packages/{sd.name}.zip missing")
        else:
            with zipfile.ZipFile(z) as zf:
                zipped = {n: zf.read(n) for n in zf.namelist() if not n.endswith("/")}
            local = {f"{sd.name}/{p.relative_to(sd).as_posix()}": p.read_bytes()
                     for p in sd.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
            if set(zipped) != set(local):
                extra, missing = sorted(set(zipped) - set(local)), sorted(set(local) - set(zipped))
                fail(f"packages/{sd.name}.zip file list differs from skills/{sd.name}: "
                     f"only in zip {extra[:5]}, only in folder {missing[:5]}")
            else:
                changed = sorted(n for n in local if local[n] != zipped[n])
                if changed:
                    fail(f"packages/{sd.name}.zip is older than skills/{sd.name}: {changed[:5]}")
            for n, data in zipped.items():
                if Path(n).suffix in TEXT_SUFFIXES:
                    scan_private(f"packages/{sd.name}.zip:{n}", data.decode("utf-8", "replace"))

    for p in ROOT.rglob("*"):
        if (p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts
                and p.suffix in TEXT_SUFFIXES and p.resolve() != Path(__file__).resolve()):
            scan_private(str(p.relative_to(ROOT)), p.read_text(errors="replace"))

    if failures:
        print(f"SKILL CHECKS FAILED ({len(failures)}):")
        for f in failures:
            print(f"  - {f}")
        return 1
    print(f"Skill checks passed for {len(skill_dirs)} skills.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
