"""Exercise the built starter at a project subpath in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT / "dist", Path(temporary) / "example-tool")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=temporary))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None)
                page = browser.new_page(viewport={"width": 1280, "height": 1000})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.wait_for_selector('#records tbody tr')
                page.select_option('#date','2026-11-18')
                page.select_option('#source','6719')
                page.select_option('#destination','7577')
                page.wait_for_function("document.querySelector('#finding').textContent.includes('8 had US')")
                assert 'DE-CIX New York' in page.locator('#evidence').inner_text()
                assert '2026-11-11' in page.locator('#earlier').inner_text()
                assert page.locator('.route-card').count() == 2
                assert page.locator('.route-crossing').count() == 1
                assert '8 of 8 reached traces matched a US exchange' in page.locator('.route-card').first.inner_text()
                assert '0 of 8 reached traces matched a US exchange' in page.locator('.route-card').last.inner_text()
                assert 'Route between anchors remains unlocated' in page.locator('.route-card').last.inner_text()
                page.locator('#trace-example summary').click()
                assert 'DE-CIX New York member address' in page.locator('#trace-example ol').inner_text()
                assert 'probe_ids=6719' in page.locator('#trace-example a').get_attribute('href')
                page.click('#prev')
                page.wait_for_function("location.search.includes('2026-11-11')")
                assert page.locator('#source').input_value() == '6719'
                page.click('#next')
                page.wait_for_function("location.search.includes('2026-11-18')")
                assert page.locator('#direction').input_value() == '6719-7577'
                with page.expect_download() as out:
                    page.click('#export')
                assert out.value.suggested_filename.endswith('.csv')
                page.click('#reverse')
                page.wait_for_function("document.querySelector('#finding').textContent.includes('0 had US')")
                assert page.locator('#direction').input_value() == '7577-6719'
                assert '8 of 8 reached traces matched a US exchange' in page.locator('.route-card').last.inner_text()
                page.screenshot(path=str(screenshots / "desktop.png"), full_page=True)
                for width in (390, 320):
                    page.set_viewport_size({"width": width, "height": 844})
                    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), width
                    assert page.locator("#source").bounding_box()["width"] >= 175, width
                page.screenshot(path=str(screenshots / "mobile.png"), full_page=True)
                assert page.locator('#research-history').inner_text() == 'Earlier Canadian routing research'
                assert page.locator('a[href="https://doi.org/10.2307/j.ctt15nmj3c.5"]').count() == 1
                assert page.locator('a[href="https://www.cigionline.org/articles/canadian-network-sovereignty/"]').count() == 1
                for width in (320, 390, 1280):
                    page.set_viewport_size({"width": width, "height": 844})
                    page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/?date=2026-12-20&direction=6888-6775#new-york")
                    page.wait_for_selector("#records tbody tr")
                    assert page.url.endswith("#new-york")
                    assert page.locator("#new-york").bounding_box()["y"] < 12
                    assert "188 of 240" in page.locator(".ny-results").inner_text()
                    assert "0 of 238" in page.locator(".ny-results").inner_text()
                    page.click("#new-york summary")
                    assert page.locator("#new-york tbody tr").count() == 30
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    assert page.locator("#new-york .scroll").evaluate("e=>e.scrollWidth<=e.clientWidth")
                    page.screenshot(path=str(screenshots / f"new-york-{width}.png"))
                    page.click('#new-york a[aria-label="0 of 6 to Toronto, November 26, 2026"]')
                    page.wait_for_selector("#records tbody tr")
                    assert page.locator("#date").input_value() == "2026-11-26"
                    assert page.locator("#direction").input_value() == "6775-6888"
                    assert "0 of 6" in page.locator(".route-card").first.inner_text()
                    assert "probe_ids=6775" in page.locator("#sources a").nth(1).get_attribute("href")
                assert not errors, errors
                browser.close()
            print("Browser checks passed: source-backed interaction, CSV and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
