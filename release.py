#!/usr/bin/env python3
"""release.py - keep one version across every harness manifest, and build the archive.

  python release.py check [--tag v0.2.0]   # all manifests agree (and match the tag)
  python release.py bump 0.2.0             # write the version everywhere
  python release.py build                  # dist/arcavex-org-workspace-initializer-<version>.zip
  python release.py tag                    # git tag v<version> on a clean tree (no push)

The version lives in four places because each harness reads its own manifest:
  skills/arcavex-org-workspace-initializer/SKILL.md   metadata.version   (Agent Skills)
  package.json                            version            (pi package)
  .claude-plugin/plugin.json              version            (Claude Code plugin)
  .codex-plugin/plugin.json               version            (Codex plugin)

Release steps: bump, commit, `tag`, then push the branch and the tag. The tag
push runs .github/workflows/release.yml, which tests, checks and publishes the zip.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = "arcavex-org-workspace-initializer"
SKILL = ROOT / "skills" / NAME
SKILL_MD = SKILL / "SKILL.md"
JSON_MANIFESTS = [ROOT / "package.json", ROOT / ".claude-plugin" / "plugin.json",
                  ROOT / ".codex-plugin" / "plugin.json"]
SKILL_VERSION = re.compile(r'^(\s*version:\s*)"?([0-9][^"\s]*)"?\s*$', re.M)
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def versions() -> dict[str, str]:
    found = {}
    match = SKILL_VERSION.search(SKILL_MD.read_text(encoding="utf-8"))
    found[str(SKILL_MD.relative_to(ROOT))] = match.group(2) if match else "(missing)"
    for path in JSON_MANIFESTS:
        found[str(path.relative_to(ROOT))] = json.loads(path.read_text(encoding="utf-8")).get("version", "(missing)")
    return found


def current() -> str:
    found = versions()
    distinct = set(found.values())
    if len(distinct) != 1 or not SEMVER.match(next(iter(distinct))):
        for path, version in found.items():
            print(f"  {version:10} {path}")
        sys.exit("Versions disagree or are not X.Y.Z. Run: python release.py bump X.Y.Z")
    return distinct.pop()


def frontmatter_problems() -> list[str]:
    text = SKILL_MD.read_text(encoding="utf-8")
    block = text.split("---", 2)[1] if text.startswith("---") else ""
    name = re.search(r"^name:\s*(.+)$", block, re.M)
    desc = re.search(r"^description:\s*(.+)$", block, re.M)
    problems = []
    if not name or name.group(1).strip() != SKILL.name:
        problems.append("SKILL.md name must equal its directory name (Agent Skills spec)")
    if not desc:
        problems.append("SKILL.md has no description")
    elif len(desc.group(1).strip()) > 1024:
        problems.append(f"description is {len(desc.group(1).strip())} chars; the spec allows 1024")
    if len(text.splitlines()) > 500:
        problems.append("SKILL.md is over 500 lines; move detail into references/")
    return problems


def cmd_check(args) -> None:
    version = current()
    problems = frontmatter_problems()
    if args.tag and args.tag.lstrip("v") != version:
        problems.append(f"tag {args.tag} does not match version {version}")
    if problems:
        sys.exit("\n".join(problems))
    print(f"OK: version {version} in {len(JSON_MANIFESTS) + 1} manifests; SKILL.md frontmatter valid.")


def cmd_bump(args) -> None:
    if not SEMVER.match(args.version):
        sys.exit("Version must be X.Y.Z")
    text = SKILL_MD.read_text(encoding="utf-8")
    if not SKILL_VERSION.search(text):
        sys.exit("SKILL.md has no metadata.version line to update.")
    SKILL_MD.write_text(SKILL_VERSION.sub(rf'\g<1>"{args.version}"', text, count=1), encoding="utf-8")
    for path in JSON_MANIFESTS:
        data = json.loads(path.read_text(encoding="utf-8"))
        data["version"] = args.version
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Version set to {current()}. Commit, then: python release.py tag")


def cmd_build(args) -> None:
    version = current()
    out = ROOT / "dist" / f"{NAME}-{version}.zip"
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(SKILL.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                archive.write(path, Path(NAME) / path.relative_to(SKILL))
    print(f"Built {out} ({out.stat().st_size // 1024} KB)")


def cmd_tag(args) -> None:
    version = current()
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if dirty:
        sys.exit("Working tree is not clean. Commit the version bump first.")
    subprocess.run(["git", "tag", "-a", f"v{version}", "-m", f"{NAME} {version}"], cwd=ROOT, check=True)
    print(f"Tagged v{version}. Publish with: git push origin main v{version}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check")
    p.add_argument("--tag")
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser("bump")
    p.add_argument("version")
    p.set_defaults(fn=cmd_bump)
    sub.add_parser("build").set_defaults(fn=cmd_build)
    sub.add_parser("tag").set_defaults(fn=cmd_tag)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
