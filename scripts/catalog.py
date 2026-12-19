"""Check the public install instructions without downloading any binaries."""

import json
import pathlib
import re
import urllib.request


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_table(text, versions, label):
    for name, version in versions.items():
        rows = [line.split("|")[2] for line in text.splitlines()
                if line.startswith("| [") and len(line.split("|")) >= 4
                and re.search(rf"/{name}(?:/SKILL.md)?\)", line.split("|")[1])]
        require(len(rows) == 1 and re.findall(r"`v([\d.]+)`", rows[0]) == [version],
                f"{label} needs one row for {name} v{version}")


def check_skill(name, text, version, kits):
    if name in ("redeye", "slipstone"):
        require(f"(v{version})" in text.split("---", 2)[1]
                and f"git clone --branch v{version} https://github.com/thulite-ai/{name} " in text,
                f"{name} description and checkout must match v{version}")
    if name == "redeye":
        for size, kit in kits.items():
            refs = re.findall(rf"redeye-e-{size}-([\d.]+)", text)
            require(set(refs) == {kit} and f"redeye kit fetch {size}" in text,
                    f"expected {size} kit {kit} in all current examples")
        path = '~/.local/share/redeye/kits/redeye-e-150m-' + kits['150m']
        for cmd in ('redeye kit verify ', '--kit '):
            require(cmd + path in text, f"missing {cmd} example for the default kit")
    if name == "subreap":
        require("--exit-mode thulite" in text and all(str(n) in text for n in (64, 65)),
                "document both Subreap exit modes")


def validate(root, inventory, profile=None, live=False):
    versions = inventory["versions"]
    require(set(versions) == {p.parent.name for p in (root / "skills").glob("*/SKILL.md")},
            "release inventory differs from skill directories")
    check_table((root / "README.md").read_text(encoding="utf-8"), versions, "README")
    if profile:
        check_table(pathlib.Path(profile).read_text(encoding="utf-8"), versions, "profile")
    for name, version in versions.items():
        text = (root / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        check_skill(name, text, version, inventory["redeye_kits"])
        if live:
            url = f"https://api.github.com/repos/thulite-ai/{name}/releases/latest"
            with urllib.request.urlopen(url, timeout=12) as response:
                tag = json.load(response)["tag_name"]
            require(tag == "v" + version, f"{name} latest is {tag}, expected v{version}")
