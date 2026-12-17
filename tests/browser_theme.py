"""Exercise theme selectors with an installed Obsidian app.css and synthetic DOM."""

import json
import struct
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright


def host_css(archive):
    with archive.open("rb") as stream:
        _, size, _, length = struct.unpack("<4I", stream.read(16))
        entry = json.loads(stream.read(length))["files"]["app.css"]
        stream.seek(8 + size + int(entry["offset"]))
        return stream.read(entry["size"]).decode()


HTML = """
<style>
* {transition:none!important;animation:none!important} body {display:block;padding:20px;background:var(--background-primary);
      color:var(--text-normal);font:16px/1.5 Arial}
header {color:var(--text-muted);border-bottom:1px solid var(--background-modifier-border);
        padding-bottom:10px;margin-bottom:16px}
body .workspace-leaf-content {display:block; height:auto}
body .menu, body .modal {position:static;display:block;width:100%;min-width:0;
                       max-width:none;padding:16px}
body .markdown-source-view.mod-cm6 {height:auto;display:block;width:100%}
body .cm-contentContainer, body .cm-content {width:100%!important;max-width:none!important;display:block;white-space:pre-wrap;min-height:145px}
.list-bullet {position:relative;display:inline-block;width:20px}
.list-bullet:after {content:'';display:block;position:static!important;margin:0!important;width:6px;height:6px;border-radius:50%}
h1 {color:var(--h1-color);font-size:24px}
h2 {color:var(--h2-color);font-size:19px}
::selection {background:var(--text-selection)}
pre {padding:10px;background:var(--code-background);color:var(--code-normal)}
</style>
<header>FIELD NOTES &nbsp; / &nbsp; River survey</header>
<main class="workspace-leaf-content"></main>
"""

PAPER = "rgb(248, 243, 231)"
INK = "rgb(40, 34, 23)"
BLUE = "rgb(36, 71, 124)"


def exercise(page, css, mobile, name):
    page.set_content(HTML)
    theme = page.add_style_tag(content=css)
    page.evaluate(
        "c => document.body.className=c",
        "theme-light" + (" is-mobile" if mobile else ""),
    )
    main = page.locator("main")
    press = page.keyboard.press
    frames = []

    def show(title, html):
        page.mouse.move(1, 1)
        page.locator("header").evaluate(
            "(e,t)=>e.textContent='FIELD NOTES  /  '+t", title
        )
        main.evaluate("(e,h)=>e.innerHTML=h", html)

    def style(selector, prop, pseudo=None):
        return page.locator(selector).evaluate(
            "(e,a)=>getComputedStyle(e,a[1])[a[0]]", [prop, pseudo]
        )

    def capture():
        frames.append(Image.open(BytesIO(page.screenshot())).convert("RGB"))

    def focus(selector):
        press("Tab")
        assert page.locator(selector).evaluate("e=>e.matches(':focus-visible')")
        assert style(selector, "outline") == f"{BLUE} solid 2px", style(
            selector, "outline"
        )
        assert style(selector, "outlineOffset") == "-2px"

    def bullet():
        assert style(".list-bullet", "backgroundColor", "::after") == "rgb(81, 70, 56)"

    show(
        "Reading",
        """<article class="markdown-rendered"><h1>River survey</h1>
    <h2>North bank</h2><span class="list-bullet" style="margin:0;position:relative;display:inline-flex;vertical-align:middle;align-items:center;height:1em;width:20px"></span>Clear water at dawn
    <p><a class="internal-link" href="#station">Station 4</a> &nbsp; <mark>Revisit</mark></p>
    <div class="callout"><div class="callout-title"><div class="callout-title-inner">Bring a spare lens</div></div></div></article>""",
    )
    assert style("body", "backgroundColor") == PAPER
    assert style("body", "color") == INK
    assert style("h1", "color") == BLUE
    assert style("h2", "color") == "rgb(49, 94, 63)"
    assert style(".callout-title-inner", "color") == INK
    bullet()
    capture()
    page.click("a")
    assert page.evaluate("location.hash") == "#station"
    show(
        "Station 4",
        """<h2>Measurements</h2><pre><span style="color:var(--code-comment)">// morning</span>
<span style="color:var(--code-keyword)">const</span> depth = 12</pre>
<label><input type="checkbox"> Record depth</label>""",
    )
    page.check("input")
    capture()
    page.uncheck("input")
    show(
        "Editor",
        """<section class="markdown-source-view mod-cm6"><div class="cm-contentContainer">
    <div class="cm-content" contenteditable="true">River survey<br><span class="list-bullet" style="margin:0;position:relative;display:inline-flex;vertical-align:middle;align-items:center;height:1em;width:20px"></span>North bank</div>
    </div></section>""",
    )
    focus(".cm-content")
    assert page.locator(".cm-content").bounding_box()["width"] >= 300
    bullet()
    assert style(".cm-content", "paddingInline") == "8px"
    capture()
    press("Control+a")
    capture()
    page.keyboard.type("New note")
    press("Control+z")
    assert "North bank" in page.inner_text(".cm-content")
    show(
        "File menu",
        '<div class="menu"><button>Rename</button> <button>Move</button></div>',
    )
    focus("button:first-child")
    menu = style(".menu", "backgroundColor")
    if mobile:
        # Host menus use the secondary surface with transparency.
        assert (
            page.locator(".menu").evaluate(
                "e=>getComputedStyle(e).getPropertyValue('--background-secondary').trim()"
            )
            == "#efe8d8"
        )
        assert menu != "rgba(0, 0, 0, 0)"
    else:
        assert menu == PAPER
    capture()
    press("Tab")
    assert page.locator("button:last-child").evaluate("e=>e===document.activeElement")
    show(
        "Appearance",
        '<div class="modal">Base colour scheme<p><select><option>Light</option><option>Dark</option></select></p><button>Apply</button></div>',
    )
    focus("select")
    assert style(".modal", "backgroundColor") == PAPER
    capture()
    normal = style("button", "backgroundColor")
    page.hover("button")
    hovered = style("button", "backgroundColor")
    assert normal == PAPER
    if not mobile:
        assert hovered != normal
    page.select_option("select", "Dark")
    capture()
    page.click("button")
    show(
        "Search",
        '<input type="search" required pattern="[A-Za-z]+" placeholder="Find a station"><p></p>',
    )
    focus("input")
    for query in ("River", "123"):
        page.fill("input", query)
        valid = page.locator("input").evaluate("e=>e.checkValidity()")
        assert valid == query.isalpha()
        page.locator("p").evaluate(
            "(e,t)=>e.textContent=t", "River survey" if valid else "Enter letters only"
        )
        capture()
    show("Dark fallback", "<h1>River survey</h1><button>Open note</button>")
    for scheme in ("", "theme-dark"):
        page.evaluate(
            "s=>document.body.className=s", scheme + (" is-mobile" if mobile else "")
        )

        def colors():
            return [
                style(s, p)
                for s in ("body", "h1", "button")
                for p in ("backgroundColor", "color")
            ]

        themed = colors()
        theme.evaluate("e=>e.sheet.disabled=true")
        assert colors() == themed, (scheme, colors(), themed)
        theme.evaluate("e=>e.sheet.disabled=false")
    capture()
    page.evaluate("document.body.classList.replace('theme-dark','theme-light')")
    assert style("body", "backgroundColor") == PAPER
    if name:
        w, h = frames[0].size
        sheet = Image.new("RGB", (2 * w + 4, 5 * h + 16), "#998872")
        for i, frame in enumerate(frames):
            sheet.paste(frame, ((i % 2) * (w + 4), (i // 2) * (h + 4)))
        sheet.save(Path(sys.argv[2]) / (name + ".webp"), quality=87)


if __name__ == "__main__":
    host = host_css(Path(sys.argv[1]))
    HTML = (
        '<meta name="viewport" content="width=device-width"><style>'
        + host
        + "</style>"
        + HTML
    )
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        print(browser.version)
        for mobile in (False, True):
            for folder in (Path("."), Path("next-release")):
                page = browser.new_page(
                    viewport={"width": 360 if mobile else 680, "height": 370},
                    is_mobile=mobile,
                    has_touch=mobile,
                    offline=True,
                )
                page.set_default_timeout(2500)
                page.route("**/*", lambda route: route.abort())
                exercise(
                    page,
                    (folder / "theme.css").read_text(),
                    mobile,
                    (
                        ("mobile" if mobile else "desktop")
                        if folder.name and len(sys.argv) > 2
                        else None
                    ),
                )
                print(folder, "mobile" if mobile else "desktop", "passed")
                page.close()
        browser.close()
