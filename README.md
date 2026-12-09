# victor-tools

Personal [Claude Code plugin marketplace](https://code.claude.com/docs/en/plugin-marketplaces).

## Install

```
/plugin marketplace add victand98/claude-tools
/plugin install <plugin>@victor-tools
```

Update with `/plugin marketplace update victor-tools`, or enable auto-update in `/plugin` → Marketplaces.

## Plugins

| Plugin | What it does |
|---|---|
| [prompt-optimizer](plugins/prompt-optimizer) | Turns raw text in any language into an optimized English prompt for Claude |
| [sdd](plugins/sdd) | Spec-driven development for any task: living specs, delta specs, lanes sized by scope, an independent spec review, a worktree per change and a pull or merge request with CI |

## Layout

```
.claude-plugin/marketplace.json   marketplace catalog
plugins/<name>/                   one self-contained plugin each
templates/plugin/                 starting point for new plugins
scripts/marketplace.py            scaffold and check plugins
release-please-config.json        release automation
```

See [CONTRIBUTING.md](CONTRIBUTING.md) to add or release a plugin.

## License

[MIT](LICENSE)
