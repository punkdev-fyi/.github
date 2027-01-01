# .github

The front page and shared defaults for [punkdev-fyi](https://github.com/punkdev-fyi).

| Where | What |
|---|---|
| `profile/README.md` | The organisation's front page |
| `profile/banner.svg` | The banner on it |
| `profile/avatar.svg`, `profile/avatar.png` | The organisation's picture. GitHub needs the PNG uploaded by hand, in the organisation's settings |
| `previews/` | Link previews, one per repository. Upload each by hand, under Social preview in that repository's settings |
| `tools/draw-banners.py` | Draws the banners and link previews |
| `tools/thyme.json` | The colours, copied from a [thyme-theme](https://github.com/punkdev-fyi/thyme-theme) release |
| `tools/update-versions.py` | Updates the version numbers on the front page |
| `tools/repository.py` | Creates a repository from the [template](https://github.com/punkdev-fyi/template), or brings one into line |
| `rules/` | The branch and tag rules every repository gets |
| `.github/FUNDING.yml` | The Sponsor button for any repository here without its own |
| `SECURITY.md` | The security policy for any repository here without its own |
| `.github/ISSUE_TEMPLATE/` | The issue forms for any repository here without its own |

When a tool is added or moved, update the table in `profile/README.md`.
Version numbers update themselves: `.github/workflows/versions.yml` checks each
tool's latest release once a day. Run it from the Actions tab to update sooner.
It writes the last column, so a new column goes before that one. The CI badges come
from GitHub and show how each tool's checks went on `main`.
Their heading has spaces that can't wrap, or GitHub shrinks them too small to read.

## Colours

The colours are the [Thyme theme](https://github.com/punkdev-fyi/thyme-theme)'s, from
release v1.1.0. `tools/draw-banners.py` reads them from `tools/thyme.json`, an exact
copy, and stops if that file has been changed.

The lettering is [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono),
drawn as shapes.

## Making a repository

`tools/repository.py new` creates one from the template, fills it in and applies
the shared settings. `--help` lists what it needs. To see how an existing one
differs, without changing it:

```bash
python3 tools/repository.py settings NAME --check
```

## Drawing the banners

The icons and taglines are at the top of `tools/draw-banners.py`. It needs
fonttools, and JetBrains Mono as a `.ttf` file:

```bash
python tools/draw-banners.py JetBrainsMono-Regular.ttf banners
```
