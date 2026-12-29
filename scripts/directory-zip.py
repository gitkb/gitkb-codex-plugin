"""Build the skills-only desktop package from an explicit set of files."""

import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

manifest = ".codex-plugin/plugin.json"
source = json.loads((Path("plugin") / manifest).read_text())
package = {k: source[k] for k in ("name", "version", "description", "author", "homepage", "skills")}
package["requires_local_executor"] = True
listing = {k: source["interface"][k] for k in ("displayName", "developerName", "category", "defaultPrompt")}
listing.update(json.loads(Path("directory/interface.json").read_text()))
package["interface"] = listing


def cli_skill(name):
    text = Path("plugin/skills", name, "SKILL.md").read_text()
    if name == "gitkb-knowledge":
        text = text.replace(" The `gitkb` MCP tools become available in the next task.", "")
        text = text.replace("Use the `gitkb` MCP tools when they are connected. The CLI does the same with `--json`.",
                            "Use `git-kb` with `--json` for structured output.")
        return re.sub(r"`kb_(?:board|search|show)` \((`git-kb [^`]+`)\)", r"\1", text)
    text = text.replace("Use when Codex or a GitKB hook points you at GitKB for", "Use GitKB for")
    text = text.replace(", or their MCP servers did not start", "")
    return text.replace(
        "When MCP tools are enabled, prefer the matching tools for structured output: "
        "the `gitkb-code` server has the code tools (`kb_symbols`, `kb_callers`, `kb_impact`, ...), "
        "`gitkb-semantic` has `kb_semantic`, and `gitkb` has the KB documents.",
        "Use `--json` for structured output.",
    )


Path("dist").mkdir(exist_ok=True)
with ZipFile("dist/gitkb-openai-directory.zip", "w", ZIP_DEFLATED) as archive:
    archive.writestr(manifest, json.dumps(package, indent=2) + "\n")
    archive.writestr("assets/logo.svg", Path("directory/logo.svg").read_bytes())
    for skill in ("gitkb-knowledge", "gitkb-code-intelligence"):
        archive.writestr(f"skills/{skill}/SKILL.md", cli_skill(skill))
