# GitKB for the OpenAI plugin directory

Run `make directory-zip` to build `dist/gitkb-openai-directory.zip` and
`make test` to check it. The desktop package uses the local `git-kb` CLI.
It includes only the two skills, a Codex manifest and the GitKB site mark.
The installed plugin under `plugin/` keeps its hooks and servers.

The build overlays `interface.json` on selected listing fields and uses the
source version. In the copies, the knowledge skill uses CLI commands for
setup, board, search and show. The code skill drops the hook trigger and
uses CLI output and availability for structured results and fallback.
