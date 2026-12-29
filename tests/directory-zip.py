"""Check the actual ZIP built by make test against final listing limits."""

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from unicodedata import normalize
from zipfile import ZipFile

manifest = ".codex-plugin/plugin.json"
skills = ("gitkb-knowledge", "gitkb-code-intelligence")
path = Path("dist/gitkb-openai-directory.zip")
assert path.stat().st_size <= 100_000_000
with ZipFile(path) as archive:
    expected = [manifest, "assets/logo.svg", *(f"skills/{s}/SKILL.md" for s in skills)]
    assert sorted(archive.namelist()) == sorted(expected)
    for entry in archive.infolist():
        assert not (entry.external_attr >> 16) & 0o111, entry.filename
        assert entry.file_size <= 5 * 1024**2
        text = archive.read(entry).decode()
        assert not re.search(r"(?i)\b(?:mcp|hooks?)\b|kb_\w+", text), entry.filename
        assert not re.search(
            r"(?i)(?:/Users/|/home/|[a-z]:[\\/]+Users[\\/]|~/|BEGIN .*PRIVATE KEY|"
            r"sk-[\w-]{16,}|gh[pousr]_\w+|github_pat_|AKIA[A-Z0-9]{16}|"
            r"(?:password|secret|token|api[_-]?key)[\"']?\s*[:=]|https?://[^/\s]+@)",
            text,
        ), entry.filename

    package = json.loads(archive.read(manifest))
    assert not {"mcpServers", "hooks", "apps"} & package.keys()
    assert package["requires_local_executor"] is True
    assert package["skills"] == "./skills/"
    assert re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", package["name"])
    assert len(package["version"]) <= 64
    assert re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", package["version"])
    assert package["author"]["name"] == "GitKB"
    assert 0 < len(package["description"].strip()) <= 1024

    ui = package["interface"]
    assert ui["displayName"] == ui["developerName"] == "GitKB"
    assert ui["category"] == "Productivity"
    assert package["homepage"] == ui["websiteURL"] == "https://gitkb.com"
    assert ui["privacyPolicyURL"] == "https://gitkb.com/legal/privacy"
    assert ui["termsOfServiceURL"] == "https://gitkb.com/legal/terms"
    assert ui["supportURL"] == "https://github.com/gitkb/gitkb-codex-plugin/issues"
    assert 0 < len(ui["shortDescription"]) <= 30 and ui["shortDescription"].isprintable()
    assert 0 < len(ui["longDescription"]) <= 4000
    prompts = ui["defaultPrompt"]
    assert isinstance(prompts, list) and len(prompts) == 3
    assert len({" ".join(normalize("NFKC", p).split()) for p in prompts}) == 3
    assert all(p.strip() and p.isprintable() and len(p) <= 128 and "@" not in p for p in prompts)

    assert ui["logo"] == ui["composerIcon"] == "./assets/logo.svg"
    svg = ET.fromstring(archive.read(ui["logo"][2:]))
    assert svg.tag == "{http://www.w3.org/2000/svg}svg"
    assert 48 <= int(svg.attrib["width"]) == int(svg.attrib["height"])
    assert svg.attrib["viewBox"].split() == ["0", "0", svg.attrib["width"], svg.attrib["height"]]

    for skill in skills:
        content = archive.read(f"skills/{skill}/SKILL.md").decode()
        assert len(f"{package['name']}:{skill}") <= 64
        assert re.fullmatch(
            rf"---\nname: {skill}\ndescription: [^\n]{{1,1024}}\n---\n\s*\S[\s\S]*", content
        ), skill

print("Directory ZIP checks passed.")
