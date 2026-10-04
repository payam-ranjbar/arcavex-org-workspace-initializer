#!/usr/bin/env python3
"""install.py - copy the skill into the folders agent harnesses read.

  python install.py                      # ~/.agents/skills and ~/.claude/skills
  python install.py --target codex,pi    # choose targets
  python install.py --project DIR        # project-level instead of user-level
  python install.py --link               # symlink instead of copy (tracks this checkout)
  python install.py --uninstall
  python install.py --list

Targets:
  agents   ~/.agents/skills        read by Codex and pi (and other Agent Skills hosts)
  claude   ~/.claude/skills        Claude Code
  codex    $CODEX_HOME/skills      Codex's own folder (default ~/.codex/skills)
  pi       ~/.pi/agent/skills      pi's own folder

The default is `agents,claude`: one copy covers Codex and pi, and installing the
same skill into `agents` plus `codex` or `pi` makes those harnesses list it twice.

Each harness also has a native installer; see README.md. Standard library only.
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

NAME = "arcavex-org-workspace-initializer"
SOURCE = Path(__file__).resolve().parent / "skills" / NAME


def user_targets() -> dict[str, Path]:
    home = Path.home()
    return {
        "agents": home / ".agents" / "skills",
        "claude": home / ".claude" / "skills",
        "codex": Path(os.environ.get("CODEX_HOME", home / ".codex")) / "skills",
        "pi": home / ".pi" / "agent" / "skills",
    }


def project_targets(project: Path) -> dict[str, Path]:
    return {
        "agents": project / ".agents" / "skills",
        "claude": project / ".claude" / "skills",
        "codex": project / ".agents" / "skills",
        "pi": project / ".pi" / "skills",
    }


def remove(dest: Path) -> bool:
    if dest.is_symlink() or dest.is_file():
        dest.unlink()
        return True
    if dest.is_dir():
        shutil.rmtree(dest)
        return True
    return False


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", default="agents,claude", help="comma-separated, or 'all'")
    ap.add_argument("--project", help="install into this project directory instead of the user profile")
    ap.add_argument("--link", action="store_true", help="symlink to this checkout instead of copying")
    ap.add_argument("--uninstall", action="store_true")
    ap.add_argument("--list", action="store_true", help="show where the skill is installed")
    args = ap.parse_args()

    targets = project_targets(Path(args.project)) if args.project else user_targets()
    if args.list:
        for name, root in targets.items():
            dest = root / NAME
            state = "linked" if dest.is_symlink() else "installed" if dest.exists() else "-"
            print(f"{name:7} {state:10} {dest}")
        return

    chosen = list(targets) if args.target == "all" else [t.strip() for t in args.target.split(",") if t.strip()]
    unknown = [t for t in chosen if t not in targets]
    if unknown:
        sys.exit(f"Unknown target: {', '.join(unknown)}. Choose from {', '.join(targets)} or 'all'.")
    if not (SOURCE / "SKILL.md").is_file():
        sys.exit(f"Skill source not found at {SOURCE}")

    done: set[Path] = set()
    for name in chosen:
        dest = targets[name] / NAME
        if dest in done:  # two targets can share a folder at project level
            continue
        done.add(dest)
        if args.uninstall:
            print(f"{name}: {'removed' if remove(dest) else 'not installed'} {dest}")
            continue
        remove(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if args.link:
            try:
                dest.symlink_to(SOURCE, target_is_directory=True)
                print(f"{name}: linked {dest} -> {SOURCE}")
                continue
            except OSError as exc:
                print(f"{name}: could not symlink ({exc}); copying instead")
        shutil.copytree(SOURCE, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        print(f"{name}: installed {dest}")
    if not args.uninstall:
        print("Restart the agent session so it picks up the skill.")


if __name__ == "__main__":
    main()
