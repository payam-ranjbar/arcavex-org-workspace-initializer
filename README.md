# arcavex-org-workspace-initializer

> **Moved.** This skill now ships with the engine as `arcavex-workspace`, in
> [payam-ranjbar/arcavex](https://github.com/payam-ranjbar/arcavex/tree/main/skills/arcavex-workspace).
> Install Arcavex and run `arcavex skill install`. This repository is no longer updated.

An Agent Skill that sets up a new organization's design workspace on the
[Arcavex](https://github.com/payam-ranjbar/arcavex) rendering engine. It works in
any agent harness that has a shell and can read Agent Skills: Claude Code, OpenAI
Codex, pi, and chat "work" modes with a file system.

Invoke it and it will:

1. **Interview** the user: first the organization's type and purpose, then its
   brand material, asking only about what the supplied files do not already answer.
2. **Work out what they are unsure of visually.** Each round is one local HTML page
   with two to four options, comment fields, editable colours, and a **Copy
   feedback** button. The user pastes the copied text back into the chat.
3. **Track everything** in `SETUP.md` and `setup/state.json`, so a long setup
   survives context loss and can be resumed by a different agent.
4. **Scaffold** the workspace: brand kit, shared assets with provenance, template
   registry, three workflow skills, `AGENTS.md`.
5. **Render a starter poster** so the brand has been through the engine once.
6. **Optionally share it through git**, fetching the newest engine from the
   original repository and pinning it.

## Install

The skill lives in `skills/arcavex-org-workspace-initializer/`. Pick the route for your harness.

| Harness | Command |
|---|---|
| Claude Code | `claude plugin marketplace add payam-ranjbar/arcavex-org-workspace-initializer` then `claude plugin install arcavex-org-workspace-initializer@arcavex-skills` |
| pi | `pi install git:github.com/payam-ranjbar/arcavex-org-workspace-initializer` |
| Codex | `codex plugin marketplace add payam-ranjbar/arcavex-org-workspace-initializer`, or ask `$skill-installer` to install from `https://github.com/payam-ranjbar/arcavex-org-workspace-initializer/tree/main/skills/arcavex-org-workspace-initializer` |
| Any of them | `npx skills add payam-ranjbar/arcavex-org-workspace-initializer` |
| No package manager | `git clone` this repo, then `python install.py` |

`python install.py` copies the skill to `~/.agents/skills` (read by Codex and pi)
and `~/.claude/skills`. `--target`, `--project DIR`, `--link`, `--uninstall` and
`--list` are described in `python install.py --help`.

For an upload-based surface, `python release.py build` writes
`dist/arcavex-org-workspace-initializer-<version>.zip`.

The Claude Code, Codex and `npx skills` routes follow each tool's documented
manifest format but have not been exercised against a published copy of this
repository yet; `install.py` and the pi package layout have been tested locally.

## Use

Open an agent session and say what you want, for example:

> Set up an Arcavex workspace for Riverside Makers in `~/work/riverside`.

To resume an unfinished setup, open the session in the organization's directory
and ask to continue; the skill reads `SETUP.md`.

## Requirements

- Python 3.9 or newer (standard library only)
- A browser to open the feedback pages
- The Arcavex engine, for option renders and the starter poster. Without it the
  interview, scaffold and HTML-drawn options still work.
- git, for the optional shared-repo mode

## Repository layout

```
skills/arcavex-org-workspace-initializer/   the skill (this is what gets installed)
  SKILL.md                      phases and rules
  references/                   interview, visual rounds, git mode
  scripts/                      checklist.py, feedback_page.py, scaffold.py, engine_pin.py
  assets/                       feedback page, item list, the workspace kit
.claude-plugin/                 Claude Code plugin + marketplace manifests
.codex-plugin/, .agents/plugins/  Codex plugin + marketplace manifests
package.json                    pi package manifest
install.py                      copy or link the skill into harness folders
release.py                      one version across all manifests; zip; tag
tests/                          python -m unittest discover -s tests
```

## Release

```bash
python release.py bump 0.2.0      # writes the version into all four manifests
python -m unittest discover -s tests
git commit -am "Release 0.2.0"
python release.py tag             # creates v0.2.0 locally
git push origin main v0.2.0       # the tag triggers .github/workflows/release.yml
```

The release workflow runs the tests, checks that every manifest carries the tag's
version, builds the zip and attaches it to a GitHub release. Claude Code and pi
users pick up the new version from the repository; Codex users run
`codex plugin marketplace upgrade`.

## License

MIT
