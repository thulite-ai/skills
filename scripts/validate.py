#!/usr/bin/env python3
"""Zero-dependency validator for multi-harness plugin manifests and Agent Skills."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

import catalog

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXPECTED_NAME = "thulite-skills"
EXPECTED_REPO = "https://github.com/thulite-ai/skills"
EXPECTED_LICENSE = "MIT OR Apache-2.0"

MANIFESTS = [
    "plugin.json",
    ".agents/plugins/marketplace.json",
    ".claude-plugin/marketplace.json",
    ".claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    ".cursor-plugin/plugin.json",
]

KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def load_strict_json(path: pathlib.Path) -> dict:
    def reject_dupes(pairs: list[tuple[str, object]]) -> dict:
        out: dict[str, object] = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"{path}: duplicate JSON key {k!r}")
            out[k] = v
        return out

    raw = path.read_text(encoding="utf-8")
    data = json.loads(raw, object_pairs_hook=reject_dupes)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: top-level JSON value must be an object")
    return data


def parse_frontmatter(path: pathlib.Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        raise ValueError(f"{path}: missing opening YAML frontmatter '---'")
    end = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end = idx
            break
    if end is None:
        raise ValueError(f"{path}: unterminated YAML frontmatter")

    meta: dict[str, str] = {}
    i = 1
    while i < end:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if ":" not in line or line.startswith(" "):
            raise ValueError(f"{path}:{i + 1}: invalid frontmatter line: {line!r}")
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if key in meta:
            raise ValueError(f"{path}:{i + 1}: duplicate frontmatter key {key!r}")
        if val in (">-", ">", "|", "|-"):
            folded: list[str] = []
            i += 1
            while i < end and (lines[i].startswith("  ") or not lines[i].strip()):
                if lines[i].strip():
                    folded.append(lines[i].strip())
                i += 1
            meta[key] = " ".join(folded)
            continue
        meta[key] = val.strip('"').strip("'")
        i += 1

    body = "\n".join(lines[end + 1 :])
    return meta, body


def check_relative_links(md_path: pathlib.Path) -> None:
    text = md_path.read_text(encoding="utf-8")
    for match in LINK_RE.finditer(text):
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target_path = target.split("#", 1)[0]
        if not target_path:
            continue
        resolved = (md_path.parent / target_path).resolve()
        if not resolved.exists():
            raise ValueError(f"{md_path}: broken relative link -> {target}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", help="also check a local organization profile README")
    parser.add_argument("--live", action="store_true", help="compare the latest public GitHub releases")
    args = parser.parse_args()
    catalog.validate(ROOT, load_strict_json(ROOT / "releases.json"), args.profile, args.live)
    versions: dict[str, str] = {}
    for rel in MANIFESTS:
        path = ROOT / rel
        if not path.is_file():
            raise ValueError(f"missing required manifest: {rel}")
        doc = load_strict_json(path)
        if doc.get("name") != EXPECTED_NAME:
            raise ValueError(f"{rel}: expected name={EXPECTED_NAME!r}, got {doc.get('name')!r}")

        if rel.endswith("marketplace.json"):
            plugins = doc.get("plugins")
            if not isinstance(plugins, list) or len(plugins) != 1:
                raise ValueError(f"{rel}: expected exactly 1 plugin entry")
            entry = plugins[0]
            if entry.get("name") != EXPECTED_NAME:
                raise ValueError(f"{rel}: plugin entry name mismatch")
            versions[rel] = str(entry.get("version", ""))
            if rel.startswith(".claude-plugin/"):
                if doc.get("metadata", {}).get("version") != versions[rel]:
                    raise ValueError(f"{rel}: metadata.version != plugin version")
                if entry.get("source") != "./":
                    raise ValueError(f"{rel}: expected source './'")
            else:
                src = entry.get("source", {})
                if src.get("source") != "local" or src.get("path") != "./":
                    raise ValueError(f"{rel}: expected local source path './'")
        else:
            versions[rel] = str(doc.get("version", ""))
            if doc.get("repository") != EXPECTED_REPO:
                raise ValueError(f"{rel}: repository mismatch")
            if doc.get("license") != EXPECTED_LICENSE:
                raise ValueError(f"{rel}: license mismatch")
            if rel in (".codex-plugin/plugin.json", ".cursor-plugin/plugin.json"):
                if doc.get("skills") != "./skills":
                    raise ValueError(f"{rel}: expected skills='./skills'")
                if not (ROOT / doc["skills"]).is_dir():
                    raise ValueError(f"{rel}: skills directory missing")

    unique_versions = set(versions.values())
    if len(unique_versions) != 1 or "" in unique_versions:
        raise ValueError(f"version mismatch across manifests: {versions}")

    skills_dir = ROOT / "skills"
    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    if not skill_dirs:
        raise ValueError("no skill directories found under skills/")

    seen_names: set[str] = set()
    for sdir in skill_dirs:
        skill_md = sdir / "SKILL.md"
        if not skill_md.is_file():
            raise ValueError(f"{sdir}: missing SKILL.md")
        meta, body = parse_frontmatter(skill_md)
        name = meta.get("name", "")
        desc = meta.get("description", "")
        if name != sdir.name:
            raise ValueError(f"{skill_md}: frontmatter name {name!r} != dir {sdir.name!r}")
        if not KEBAB_RE.match(name):
            raise ValueError(f"{skill_md}: name {name!r} must be lowercase kebab-case")
        if name in seen_names:
            raise ValueError(f"duplicate skill name: {name}")
        seen_names.add(name)
        if len(desc) < 25:
            raise ValueError(f"{skill_md}: description too short ({len(desc)} chars)")
        line_count = len(skill_md.read_text(encoding="utf-8").splitlines())
        if line_count > 200:
            raise ValueError(f"{skill_md}: keep SKILL.md concise (<= 200 lines, got {line_count})")
        if not body.strip():
            raise ValueError(f"{skill_md}: empty body")
        check_relative_links(skill_md)

    readme = ROOT / "README.md"
    check_relative_links(readme)
    readme_text = readme.read_text(encoding="utf-8")
    readme_skills = set(re.findall(r"\(skills/([a-z0-9-]+)/SKILL\.md\)", readme_text))
    if readme_skills != seen_names:
        missing = sorted(seen_names - readme_skills)
        extra = sorted(readme_skills - seen_names)
        raise ValueError(f"README skill table mismatch: missing={missing}, extra={extra}")

    print(
        f"validate: OK ({len(MANIFESTS)} manifests @ v{next(iter(unique_versions))}, "
        f"{len(seen_names)} skills verified, all relative links valid)"
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"validate: FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
