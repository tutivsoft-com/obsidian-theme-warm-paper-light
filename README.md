# Warm Paper Light

A light Obsidian theme with neutral cream surfaces, dark text and restrained colours.

Warm Paper Light supports the Light base colour scheme and requires Obsidian 1.15.1 or later. The [installation manifest](manifest.json) records the published version.

## Preview

![Light mode](screenshot.png)

## Install manually

1. Download `manifest.json` and `theme.css` from [latest published release](https://github.com/tutivsoft-com/obsidian-theme-warm-paper-light/releases/latest).
2. Put both files in `.obsidian/themes/Warm Paper Light/` in your vault.
3. Open **Settings > Appearance** and select **Warm Paper Light**. Set the base colour scheme to **Light**.

## Run the source checks

Run the tests from the repository root with Python 3 and the CSS parser dependencies.

```sh
python -m pip install cssselect2 tinycss2
python -B -m unittest discover -s tests
```

See the [desktop and mobile browser checks](docs/testing/browser-2026-12-17/README.md) for both versions and the [desktop UI verification](docs/testing/obsidian-ui-2026-11-24/README.md) for the test results and screenshots.

See the [original design plan](PLAN.md). [MIT license](LICENSE).

## Next source version

Source version 3.7.3. Warning fixes and smoke checks use the next source [manifest](next-release/manifest.json) and [stylesheet](next-release/theme.css). The root installation files remain at published version 3.7.2. This next version is not published.
