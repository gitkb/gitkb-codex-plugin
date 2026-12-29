# GitKB for Codex

GitKB gives Codex local code intelligence first: symbols, callers, callees, impact analysis, dead-code detection, semantic search over KB documents, and service-edge queries through the `git-kb` CLI and MCP tools. Full GitKB setup adds the persistent knowledge graph for tasks, specs, decisions, architecture, and team sync.

## First Value

Install the plugin, open a Git repo, and ask Codex about the code. A safe first
prompt, which only reads the repository:

```text
Use GitKB to list the symbols in one source file of this repo, then show what calls one of them.
```

More to try:

- "What calls `authenticate()`?"
- "What's the blast radius of changing `src/auth.rs`?"
- "Find likely dead code in this project."
- "Index this repo with GitKB and summarize language support."

Codex should prefer local commands such as:

```bash
git-kb code doctor --json
git-kb code index
git-kb code symbols --json
git-kb code callers "<symbol>" --json
git-kb code callees "<symbol>" --json
git-kb code impact path/to/file --json
git-kb code dead --json
git-kb semantic search "query" --json   # committed KB documents, not source code
```

Raw text search remains appropriate for exact strings, logs, config, docs, generated output, snapshots, and one-off file checks.

## Prerequisites

Install GitKB:

```bash
brew install gitkb/tap/gitkb
# or
curl -fsSL https://get.gitkb.com/install.sh | bash
```

The plugin needs `git-kb` on `PATH`: it runs every hook and the core MCP
server.

**MCP servers.** The code and semantic MCP servers need GitKB 1.0.0 or later
with its `git-kb code` and `git-kb semantic` extensions (the `git-kb-code` and
`git-kb-semantic` programs). From 1.0.0 the install script adds both. With an
install of `git-kb` alone, put them on `PATH` beside it from the release's
`gitkb-code-<platform>.tar.gz` and `gitkb-semantic-<platform>.tar.gz`. A
missing extension's MCP server does not start, and Codex can still guide
installation from the bundled skill. The core `gitkb` server starts only in a
project that ran `git-kb init`; see [When something is missing](#when-something-is-missing).

**Hooks.** Every hook runs `git-kb hook codex`. What the code-search guidance
events (`SessionStart`, `UserPromptSubmit`, `PostToolUse`) do depends on the
installed core:

- GitKB 0.2.19: `git-kb hook codex` still has its own built-in guidance.
- GitKB 1.0.0: these three events are silent and never block.
- A release with gitkb/gitkb-core#1767, plus `git-kb-code`: the guidance comes
  from the extension. Without the extension these events are silent and never
  block.
- No `git-kb` on `PATH`: every hook command fails to start, and Codex reports
  the failure. Install `git-kb` first.

## Optional Full KB Setup

When you want persistent tasks, project knowledge, sync, or the full repo-local Codex assets, initialize GitKB in the repo:

```bash
git-kb init
git-kb init codex
```

`git-kb init codex` remains the source of truth for canonical repo-local GitKB Codex assets. This marketplace plugin is a thin wrapper that delegates hooks to `git-kb hook codex`.

## What This Plugin Ships

- one focused code-intelligence skill;
- Codex lifecycle hooks that call `git-kb hook codex`: safety checks on
  `PreToolUse` and `PermissionRequest`, and code-search guidance on
  `SessionStart`, `UserPromptSubmit` and `PostToolUse`, which core forwards to
  `git-kb-code`;
- MCP configuration for `git-kb mcp`, `git-kb-code mcp` and `git-kb-semantic mcp`;
- inherited session activity context for the MCP process;
- no vendored copy of the full canonical `git-kb init codex` skill set.

## What the hooks block

On `PreToolUse` and `PermissionRequest`, for the `Bash` tool only, `git-kb hook
codex` reads the command Codex is about to run and denies four kinds, with the
reason shown to Codex:

| Command | Why it is denied |
|---|---|
| `git push --force` or `-f` | Use `--force-with-lease` instead. |
| `git reset --hard` | It discards local work. |
| `git clean` with a force flag | It removes untracked work. |
| Recursive `rm` of `/`, `.` or the current tree | It removes the tree. |

Every other command passes with no output. The check reads the command text and
nothing else: it does not run the command, read files, or call the network. If
the hook itself fails, it prints nothing, so it never blocks a tool call by
accident. To run a denied command, run it yourself in a terminal, or uninstall
the plugin.

`SessionStart`, `UserPromptSubmit` and `PostToolUse` only add guidance text to
the session. They cannot deny anything.

## Permissions and data

- **Runs:** `git-kb hook codex`, `git-kb mcp`, `git-kb-code mcp` and
  `git-kb-semantic mcp`, all from your `PATH`. The plugin ships no executable
  and downloads nothing.
- **Reads:** source files in the repository you open, to build the code index,
  and the documents in its `.kb/` directory.
- **Writes:** the code index and knowledge-base documents under the
  repository's `.kb/` directory. Nothing outside the repository.
- **Network:** none for hooks or code intelligence. The knowledge base talks to
  a remote only if the project configured one with `git-kb remote add`, and
  only when a sync command runs. `git-kb semantic init` downloads an embedding
  model, and only when you run it.
- **Authentication:** none to install or use the plugin. A project that syncs
  its knowledge base uses the token that project configured for `git-kb`. The
  plugin does not read, store or forward it.
- **Telemetry:** none from the plugin.

## When something is missing

- **No `git-kb` on `PATH`:** every hook command and MCP server fails to start,
  and Codex reports each failure. Nothing is blocked and nothing is denied.
  Install `git-kb`, then start a new task.
- **No knowledge base in the project** (`git-kb init` was never run): the
  `gitkb` MCP server exits with `No gitkb knowledge base found`, and Codex
  reports that one server as failed. The `gitkb-code` server and the
  `git-kb code` commands still work.
- **`git-kb` without its extensions:** the `gitkb-code` and `gitkb-semantic`
  servers do not start. The skill tells Codex to use text search and to offer
  the install step.
- **A stale or empty code index:** queries return nothing for code that exists.
  The skill tells Codex to run `git-kb code doctor --json` and
  `git-kb code index`.

## ATC Session Activity

When Codex runs through an ATC shim, the plugin forwards the parent's six
`SESSION_ACTIVITY_*` settings to `git-kb mcp`. It also forwards `ATC_ROOT` and
`ATC_CONFIG` when set, so the activity sink uses the same registry as the shim.
Codex filters the MCP environment; installing a newer `git-kb` or `atc` binary
alone does not update this plugin launch configuration.

Install the updated plugin (`0.1.3`) from your marketplace and restart or resume
Codex through the ATC shim to start a new MCP process. Existing MCP processes keep
the environment with which they started. Previously omitted activity records
are not backfilled by this update.

The configuration forwards variable names rather than fixed session values.
Without parent activity context, GitKB keeps its normal behavior. The plugin does
not forward API credentials, generic provider thread IDs, or a global ATC session
ID as a substitute for the activity contract.

## Documentation

- [Getting Started](https://gitkb.com/docs/getting-started/quick-start/)
- [Code Intelligence](https://gitkb.com/docs/core-concepts/code-intelligence/)
- [MCP Setup](https://gitkb.com/docs/getting-started/mcp-setup/)

## License

MIT
