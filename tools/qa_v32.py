"""Exercise V32's pages, layout and controls in Edge against HTTP or a public deployment."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


PAGES = sorted(path.name for path in Path(".").glob("*.html"))
WIDTHS = (320, 390, 430, 768, 1024, 1440, 1920)


def check_fit(page, filename, width):
    bounds = page.evaluate("""() => {
      const doc = document.documentElement;
      const panels = [...document.querySelectorAll('.mm32 [role=tabpanel]:not([hidden]),#nvpop,.clean-dock nav')]
        .filter(node => node.getClientRects().length)
        .map(node => [node.getBoundingClientRect().left, node.getBoundingClientRect().right,
          node.scrollWidth, node.clientWidth, node.getBoundingClientRect().top]);
      return {viewport:doc.clientWidth, content:doc.scrollWidth, panels};
    }""")
    assert bounds["content"] <= bounds["viewport"] + 1, (width, filename, bounds)
    assert all(a >= -1 and b <= bounds["viewport"] + 1 and c <= d + 2 and top >= -1
               for a, b, c, d, top in bounds["panels"]
               if a != b and (filename.endswith('dock') or filename == "memory-map")), (width, filename, bounds)


def run(base, output, live):
    results = []
    with sync_playwright() as session:
        browser = session.chromium.launch(channel="msedge", headless=True)
        for width in ((390, 1440) if live else WIDTHS):
            context = browser.new_context(viewport={"width": width, "height": 750 if width < 700 else 900},
                                          has_touch=width < 600, is_mobile=width < 600, reduced_motion="reduce")
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.set_default_timeout(6500)
            page.set_default_navigation_timeout(30000 if live else 10000)
            for filename in PAGES:
                response = page.goto(base + filename, wait_until="domcontentloaded")
                assert response.ok, (filename, response.status)
                assert "v20261201-32" in page.title(), filename
                footer = page.locator("main #page-sources")
                assert footer.count() == 1 and footer.evaluate("e => !e.open"), filename
                assert not page.locator("main details.rsrc, main .pdfsrc").count(), filename
                if filename.startswith("reader-"):
                    handle = page.locator(".clean-dock summary")
                    assert page.locator(".clean-text p").count() >= 7
                    handle.click()
                    check_fit(page, filename + "-dock", width)
                    handle.click()
                else:
                    tabs = page.locator(".mm32 [role=tab], .mmap [role=tab]")
                    assert tabs.count() >= 5, filename
                    assert page.locator("#nvsum").is_visible(), filename
                    assert page.evaluate("""() => [...document.querySelectorAll('.mm32,.mmap')].every(map => {
                      const tabs = [...map.querySelectorAll('[role=tab]')];
                      if (!tabs.length) return true;
                      if (tabs.length !== 5) return false;
                      return tabs.every((tab, i) => {
                        tab.click();
                        const panels = [...map.querySelectorAll('[role=tabpanel]')];
                        const expected = panels[i] && !panels[i].hidden;
                        if (i === tabs.length - 1) tabs[0].click();
                        return expected;
                      });
                    })"""), filename
                check_fit(page, filename, width)
            page.goto(base + "apostles.html", wait_until="domcontentloaded")
            level_button = page.locator('[data-toclv="1"]')
            box = level_button.bounding_box()
            if not box or box["x"] < 0:
                page.locator('#tocbtn').click()
            count = page.locator('#toc .t1').count()
            for _ in range(3):
                for level, expected in (("1", 0), ("2", count), ("3", count), ("all", count), ("page", 1)):
                    page.locator(f'[data-toclv="{level}"]').click()
                    assert page.locator("#toc .t1:not(.closed)").count() == expected, (width, level, expected)
                    if level in ("1", "2", "3", "all"):
                        children = page.locator('#toc .t2.has:not(.closed)').count()
                        if level in ("2",):
                            assert children == 0
                        if level in ("3", "all"):
                            assert children > 0
            page.locator('#tocq').fill("亚他那修")
            assert page.locator("#toc .t1.hidden").count() > 0
            page.locator('#tocq').fill("")
            assert page.locator("#toc .t1:not(.closed)").count() == 1
            page.locator('#tocx').click()
            page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
            page.locator('#nvsum').click()
            nav = page.locator("#navc .nv-l :is(a,button):visible")
            assert nav.count() >= 5
            positions = [nav.nth(i).bounding_box() for i in range(5)]
            assert all(pos and abs(pos["x"]-positions[0]["x"]) < 2 for pos in positions), (width, positions)
            assert all(a["y"] < b["y"] for a, b in zip(positions, positions[1:])), (width, positions)
            check_fit(page, "apostles-dock", width)
            page.locator('#nvsum').click()
            for n in range(3):
                map_tabs = page.locator(".mm32 [role=tab]")
                for i in range(5):
                    map_tabs.nth(i).click()
                    assert map_tabs.nth(i).get_attribute("aria-selected") == "true"
                    assert page.locator(".mm32 [role=tabpanel]:visible").count() == 1
                    check_fit(page, "memory-map", width)
            page.locator(".mm32 [aria-selected=true]").press("Home")
            assert page.locator(".mm32 [role=tab]").first.get_attribute("aria-selected") == "true"
            page.locator('[data-mark-view="discern"]').click()
            assert page.locator("html").get_attribute('data-mark32') == 'discern'
            page.reload(wait_until="domcontentloaded")
            assert page.locator("html").get_attribute('data-mark32') == 'discern'
            page.locator('[data-mark-view="all"]').click()
            for _ in range(3):
                page.locator('#ap-exe .ex summary').first.click()
                check_fit(page, "exegesis", width)
                page.locator('#ap-exe .ex summary').first.click()
            page.goto(base + "compare.html#cities-in-context", wait_until="domcontentloaded")
            for _ in range(3):
                for i in range(1, 5):
                    page.locator(f'[data-scene="{i}"]').click()
                    assert page.locator(f'[data-city="{i}"]').is_visible()
                    check_fit(page, "city", width)
            film = page.locator(".city-video video")
            assert not film.get_attribute("src")
            page.locator(".city-video summary").click()
            film.evaluate("async v => {v.muted=true; await v.play()}")
            assert film.evaluate("v=>v.readyState>=2 && v.duration >= 19")
            page.locator(".city-video summary").click()
            assert film.evaluate("v=>v.paused")
            for _ in range(3):
                page.locator(".city-table summary").click()
                check_fit(page, "cultural-table", width)
                page.locator(".city-table summary").click()
            page.goto(base + "nicene.html#mx-ni", wait_until="domcontentloaded")
            mapping = page.locator("#mx-ni")
            page.locator('.mm32 [aria-selected=true]').wait_for()
            for _ in range(3):
                mapping.locator('.mx-tabs [data-l="r"]').click()
                expect(mapping).to_have_attribute("data-l", "r")
                mapping.locator(".mx-r img").evaluate("e=>e.decode()")
                check_fit(page, "local-map", width)
                mapping.locator('.mx-tabs [data-l="c"]').click()
                expect(mapping).to_have_attribute("data-l", "c")
            if not live and width == 390:
                page.route("https://server.arcgisonline.com/**", lambda route: route.abort())
                mapping.locator('.mx-tabs [data-l="r"]').click()
                mapping.locator('[data-src="esri-topo"]').click()
                assert mapping.locator(".rm-ol").is_visible()
                mapping.locator(".rm-ol").wait_for(state="hidden", timeout=11500)
                assert mapping.locator('[data-src="local"][aria-selected="true"]').count() == 1
                mapping.locator(".mx-r img").evaluate("e=>e.decode()")
            assert not errors, (width, errors)
            results.append({"width":width, "pages":len(PAGES), "hierarchy":True, "map":True,
                            "memoryViews":5, "repeatCount":3, "dock":True, "markers":True, "film":True,
                            "mapFailureSimulated": not live and width == 390})
            print(f"PASS {width}px {len(PAGES)} pages", flush=True)
            context.close()
        browser.close()
    if output:
        Path(output).write_text(json.dumps(results, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://127.0.0.1:4182/")
    parser.add_argument("--output")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    run(args.base.rstrip("/")+"/", args.output, args.live)
