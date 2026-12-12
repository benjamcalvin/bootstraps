# Bootstraps

A plugin marketplace of reusable skills, hooks, and project scaffolds for AI coding agents.

## Structure

```
bootstraps/
├── .agents/
│   ├── plugins/
│   │   └── marketplace.json   # Native Codex marketplace manifest
│   └── plugins.json           # Native Antigravity workspace manifest
├── .claude-plugin/
│   └── marketplace.json   # Claude Code marketplace manifest
├── docs/
│   └── adr/
│       └── NNN-short-title.md  # Architecture decision records
├── plugins/               # All distributable plugins
│   └── <plugin>/
│       ├── .antigravity-plugin/
│       │   └── plugin.json  # Antigravity metadata
│       ├── .codex-plugin/
│       │   └── plugin.json  # Codex metadata (when compatible)
│       ├── .claude-plugin/
│       │   └── plugin.json  # Plugin metadata
│       ├── package.json     # OpenCode v2 & Pi package manifest
│       ├── opencode.js      # OpenCode v2 Server plugin entrypoint
│       ├── skills/
│       │   └── <skill-name>/
│       │       ├── SKILL.md   # Skill definition (Agent Skills open standard)
│       │       └── assets/    # Templates, schemas, data files
│       ├── agents/          # Subagent definitions (Markdown with YAML frontmatter)
│       ├── hooks/           # Hook configurations (if any)
│       │   └── hooks.json
│       └── references/      # On-demand documentation
├── validate-all.sh        # Plugin validation script
└── README.md
```

## Autonomy

Run as autonomously as possible by default. Do not ask for confirmation on routine actions — just do them. This includes file edits, running tests, creating branches, committing, and pushing. Only pause to ask when something is genuinely ambiguous or destructive beyond recovery. If the user wants more oversight, they'll say so.

## Versioning

Every change to a plugin **must** include a version bump in that plugin's `.claude-plugin/plugin.json`. Follow semver: patch for fixes, minor for new features or non-breaking changes, major for breaking changes. When a plugin also has `.codex-plugin/plugin.json`, `.antigravity-plugin/plugin.json`, or `package.json`, keep its version synchronized.

## Conventions

- Each plugin is self-contained under `plugins/`
- Skills follow the [Agent Skills open standard](https://agentskills.io/specification) — `SKILL.md` with YAML frontmatter
- Add a plugin to the Codex marketplace only when its complete workflow works in Codex; Claude-specific agents, hooks, and SDKs are not portable merely because the skill format is shared
- One plugin does one thing well
- Plugins can bundle skills, hooks, agents, and assets
- Self-containment forces some guidance to be duplicated across plugins. For PR scope, `bootstrap-docs`' `standards-pr-template.md` holds the authoritative wording; `draft-issue`, `refine-issue`, and `implement`'s referee paraphrase it. For description shape (lead, "Author ran" line, review focus, the rest collapsed under `<details>`), the same template is authoritative; `forge-author`, `implement`'s review comment and run ledger, `scout-verifier`'s comment, and `draft-issue`/`refine-issue`/`cleanup-issue` paraphrase it. For the code comment rule, `standards-code-template.md` is authoritative; `forge-author`, `wrench-revisions`, and `eagle-reviewer` paraphrase it. For owner requests (decisions and runbooks for the owner), `implement`'s `references/owner-request.md` is authoritative; `draft-issue` paraphrases it. Change the template first, then re-sync the paraphrases
- Deprecating a plugin, or marking one work-in-progress, means declaring that status on every surface a user can reach it from: the plugin manifest description and keywords, the marketplace entry description and tags, the skill's frontmatter description and tags, a banner at the top of the skill body, and the README's plugin table, detail section, and install/usage examples. Keep the deprecated plugin installable and bump its version — that is how existing users receive the notice; removing the marketplace entry only strands them on a copy that never shows it. Nothing validates these copies against each other, so re-sync them by hand on every edit
- See existing plugins for schema examples

## Development

1. Create directory under `plugins/`
2. Add `.claude-plugin/plugin.json` (name, description, version, author, license)
3. Add `skills/<skill-name>/SKILL.md` and/or hook configurations
4. Add entry to `.claude-plugin/marketplace.json`
5. For Codex-compatible plugins, add `.codex-plugin/plugin.json` and an entry to `.agents/plugins/marketplace.json`
6. Add `.antigravity-plugin/plugin.json` for Antigravity compatibility
7. Add `package.json` and `opencode.js` for OpenCode v2 compatibility
8. Validate: `./validate-all.sh`
