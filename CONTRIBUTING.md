# Contributing

Requires `python3` and the `claude` CLI.

## Add a plugin

```
python3 scripts/marketplace.py new <name> "<description>"
claude --plugin-dir ./plugins/<name>
```

The first command copies `templates/plugin/` and registers the plugin in the marketplace and release files.
Then list it in the README.

A plugin keeps only `plugin.json` inside `.claude-plugin/`. `skills/`, `agents/`, `hooks/` and `scripts/` sit at the
plugin root. Plugins are copied to a cache on install, so they cannot reference files outside their own directory:
use `${CLAUDE_PLUGIN_ROOT}` for bundled files and `${CLAUDE_PLUGIN_DATA}` for state that must survive updates.
See the [plugin reference](https://code.claude.com/docs/en/plugins-reference).

## Check

```
python3 scripts/marketplace.py check
python3 -m unittest discover --start-directory tests
```

## Evals

Optional. [Plugin evals](https://code.claude.com/docs/en/plugin-evals) make billed model calls, so run them only when
needed.

## Versioning and releases

Each plugin follows [SemVer](https://semver.org) independently. Never edit `version`, `CHANGELOG.md` or
`.release-please-manifest.json` by hand.

1. Open a pull request with a [Conventional Commits](https://www.conventionalcommits.org) title and squash merge it.
2. [release-please](https://github.com/googleapis/release-please) opens or updates a release pull request.
3. Merging it bumps `plugin.json`, writes the changelog and publishes a `<name>--v<version>` tag and GitHub release.

| Commit | Release before 1.0.0 | Release from 1.0.0 |
|---|---|---|
| `fix:` | patch | patch |
| `feat:` | minor | minor |
| `feat!:` or `BREAKING CHANGE:` | minor | major |

A plugin's first release is `0.1.0`. Only commits that touch `plugins/<name>/` release that plugin.

Pull requests opened with the default `GITHUB_TOKEN` do not trigger other workflows. To run checks on release pull
requests, add a `RELEASE_PLEASE_TOKEN` repository secret holding a fine-grained token with write access to contents
and pull requests.
