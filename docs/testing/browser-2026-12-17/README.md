# Warm Paper Light browser checks, 17 December 2026

Both [3.7.2](../../../theme.css) and [3.7.3](../../../next-release/theme.css) passed on Chromium 151.0.7922.34 with the Obsidian 1.15.1 host stylesheet. The two stylesheets differ only by a comment. The screenshots show 3.7.3.

- [Desktop, 680 x 370](desktop.webp)
- [Mobile layout, 360 x 370](mobile.webp)

Read each sheet from left to right, top to bottom.

| Row | Left | Right |
| --- | --- | --- |
| 1 | Reading, headings, bullet, link, highlight and callout | Link destination with code and checked task |
| 2 | Editor with keyboard focus | Selected text before replacement and undo |
| 3 | File menu with keyboard focus | Appearance with Light selected |
| 4 | Dark selected before applying | Valid search input |
| 5 | Invalid input | Host dark colours |

The [test](../../../tests/browser_theme.py) uses synthetic markup and offline browser contexts. It checks computed colours, both bullet selectors, keyboard focus, editor width and padding, desktop hover and restoration of light colours. Obsidian gives mobile menus a translucent background. With dark or unset appearance, sampled body, heading and button colours matched the host with the theme disabled.

The fixture supplies layout, navigation content, form validation and appearance changes. It disables transitions for stable comparisons. This run did not launch Obsidian, open a vault or exercise native mobile clients. See the [earlier desktop run](../obsidian-ui-2026-11-24/README.md) for separate application evidence.

## Repeat from the repository root

Use Python 3 with Pillow, Playwright and its Chromium browser installed. Supply the local Obsidian 1.15.1 application archive. The script reads only the archive index and app.css in memory.

```sh
python -B tests/browser_theme.py path/to/obsidian-1.15.1.asar
```

Append an existing output directory to save both screenshot sheets.
