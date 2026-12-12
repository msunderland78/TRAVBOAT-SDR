"""Explicit browser smoke run, using a protected credentials file (never CLI passwords).

Example: .venv/bin/python tests/browser_smoke.py --credentials-file local/access/login.json
--self-signed --output local/validation/browser
The certificate exception flag tests application behavior, not a human warning-bypass flow.
"""

import argparse
import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--credentials-file", type=Path, required=True)
    parser.add_argument("--origin")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--self-signed", action="store_true")
    parser.add_argument("--audio", action="store_true")
    args = parser.parse_args()
    account = json.loads(args.credentials_file.read_text())
    origin = args.origin or account["origin"]
    args.output.mkdir(parents=True, exist_ok=True)
    results = []
    routes = [
        "marine-vhf",
        "marine-weather",
        "aircraft-voice",
        "fm-radio",
        "am-radio",
        "ham-hf",
        "sensor-sniffer",
        "aircraft-map",
        "marine-ais",
        "weather-satellites",
        "navtex",
        "weather-fax",
    ]
    try:
        with sync_playwright() as p:
            for name in ["chromium", "firefox", "webkit"]:
                print("Checking " + name, flush=True)
                browser = getattr(p, name).launch()
                ctx = browser.new_context(
                    viewport={"width": 1440, "height": 1100}, ignore_https_errors=args.self_signed
                )
                # Prove that rendering/interactions do not need external resources.
                ctx.route(
                    "**/*",
                    lambda route: (
                        route.continue_()
                        if route.request.url.startswith(origin + "/")
                        else route.abort()
                    ),
                )
                page = ctx.new_page()
                errors = []
                receiver_commands = []
                page.on("request", lambda request: receiver_commands.append(request.method)
                        if request.url.endswith("/api/v1/receiver/commands") else None)
                page.on(
                    "pageerror",
                    lambda error: errors.append(str(error).replace(origin, "[SDR_ORIGIN]")),
                )
                page.goto(origin + "/login", wait_until="domcontentloaded")
                page.get_by_label("Username", exact=True).fill(account["username"])
                page.get_by_label("Password", exact=True).fill(account["password"])
                page.get_by_role("button", name="Sign in", exact=True).click()
                page.wait_for_selector(".page")
                page.locator('nav [data-module="home"]').click()
                page.wait_for_selector('[data-page="home"]')
                page.wait_for_function(
                    "() => { const state = document.querySelector('#usb-state');"
                    " return state && state.textContent !== 'Checking USB presence'; }"
                )
                if name == "chromium":
                    page.screenshot(path=str(args.output / "home-desktop.png"), full_page=True)
                for route in routes:
                    page.locator(f'nav [data-module="{route}"]').click()
                    page.wait_for_selector(f'[data-page="{route}"]')
                    if route in {"marine-vhf", "marine-weather", "aircraft-voice"}:
                        assert page.locator("#vhf-state").is_visible()
                    else:
                        assert page.get_by_text("Under construction", exact=True).is_visible()
                    assert page.locator("#audio").count() == 1
                for route, heading in [("navtex", "No NAVTEX messages yet"),
                                       ("weather-fax", "No weather fax charts yet")]:
                    # Direct reload and keyboard navigation retain honest empty states.
                    page.goto(origin + "/" + route, wait_until="domcontentloaded")
                    assert page.get_by_role("heading", name=heading, exact=True).is_visible()
                    assert page.locator(".bulletin-workspace button:enabled").count() == 0
                    assert page.locator('nav [aria-current="page"]').get_attribute("data-module") == route
                    if name == "chromium":
                        page.screenshot(path=str(args.output / f"{route}-desktop.png"), full_page=True)
                page.locator('nav [data-module="navtex"]').focus()
                page.keyboard.press("Enter")
                page.wait_for_selector('[data-page="navtex"]')
                page.go_back()
                page.wait_for_selector('[data-page="weather-fax"]')
                page.go_forward()
                page.wait_for_selector('[data-page="navtex"]')
                page.locator('nav [data-module="marine-vhf"]').click()
                page.wait_for_selector('[data-page="marine-vhf"]')
                page.locator("#channel-search").fill("156.650")
                assert page.locator(".channel-row:visible").count() == 1
                page.locator(".channel-row:visible").click()
                assert page.locator("#frequency-display").inner_text() == "156.650"
                label = "Temporary browser validation " + name
                page.locator("#preset-name").fill(label)
                page.locator("#preset-form button").click()
                page.get_by_text(
                    "Preset saved. The receiver has not been tuned.", exact=True
                ).wait_for()
                page.reload()
                assert page.locator(".preset-load").filter(has_text=label).count() == 1
                page.locator(".preset-row").filter(has_text=label).locator(".preset-delete").click()
                page.get_by_text("Preset deleted.", exact=True).wait_for()
                if name == "chromium":
                    page.evaluate(
                        "document.querySelector('#toast').hidden=true;window.scrollTo(0,0)"
                    )
                    page.screenshot(path=str(args.output / "vhf-desktop.png"), full_page=True)
                audio_result = "not requested"
                if args.audio:
                    page.locator("#audio-play").click()
                    page.wait_for_function(
                        "() => document.querySelector('#audio').currentTime > 1 && !document.querySelector('#audio').paused",
                        timeout=20000,
                    )
                    before = page.locator("#audio").evaluate("audio=>audio.currentTime")
                    page.locator('nav [data-module="marine-ais"]').click()
                    page.wait_for_selector('[data-page="marine-ais"]')
                    page.wait_for_function(
                        "() => document.querySelector('#audio').currentTime > " + str(before + 0.3)
                    )
                    page.locator("#audio-stop").click()
                    assert page.locator("#audio").evaluate("audio=>audio.paused")
                    assert page.locator("#audio-play span").inner_text() == "Test audio"
                    audio_result = (
                        "decoded media clock advanced; survived page navigation; stopped locally"
                    )
                page.locator('nav [data-module="ham-hf"]').click()
                page.wait_for_selector('[data-page="ham-hf"]')
                page.locator('[data-step="1"]').click()
                assert page.locator("#frequency-display").inner_text() == "14.200100"
                page.locator("#mode-select").select_option("LSB")
                assert page.locator("#selected-mode").inner_text() == "LSB"
                page.set_viewport_size({"width": 390, "height": 844})
                for route in ["home"] + routes:
                    page.locator(f'nav [data-module="{route}"]').click()
                    page.wait_for_selector(f'[data-page="{route}"]')
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (
                        route
                    )
                    if name == "chromium" and route in {"navtex", "weather-fax"}:
                        page.screenshot(path=str(args.output / f"{route}-mobile.png"), full_page=True)
                for width in [768, 1024]:
                    page.set_viewport_size({"width": width, "height": 1024})
                    for route in ["navtex", "weather-fax"]:
                        page.locator(f'nav [data-module="{route}"]').click()
                        page.wait_for_selector(f'[data-page="{route}"]')
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                page.set_viewport_size({"width": 390, "height": 844})
                page.locator('nav [data-module="marine-vhf"]').click()
                page.wait_for_selector('[data-page="marine-vhf"]')
                page.evaluate("window.scrollTo(0,0)")
                if name == "chromium":
                    page.screenshot(path=str(args.output / "vhf-mobile.png"), full_page=True)
                # Exercise local freshness handling with a browser-only fixture.
                # This does not send a receiver command or alter another listener.
                stale = page.evaluate("""() => {
                    const original=lastState, originalAt=lastStateAt;
                    try {
                        lastState={...original,receiver:{...original.receiver,
                            state:'receiving',frequency_hz:156800000,task:'marine-vhf',
                            acquisition_enabled:true,metrics:{signal_dbfs:-30,
                            above_noise_db:10,squelch_open:true,spectrum_dbfs:[-70,-30,-70]}}};
                        lastStateAt=performance.now()-13000;
                        ageStatus();
                        return {frequency:document.querySelector('#vhf-frequency').textContent,
                            level:document.querySelector('#vhf-level').textContent,
                            caption:document.querySelector('#vhf-spectrum-caption').textContent,
                            startDisabled:document.querySelector('#vhf-start').disabled};
                    } finally {lastState=original;lastStateAt=originalAt;renderState(original,false);}
                }""")
                assert stale == {
                    "frequency": "—",
                    "level": "—",
                    "caption": "No current spectrum.",
                    "startDisabled": True,
                }
                assert page.locator("#vhf-ppm").is_visible()
                assert page.locator("#vhf-duration").is_visible()
                assert not errors, errors
                assert not receiver_commands, receiver_commands
                results.append(
                    {
                        "engine": name,
                        "version": browser.version,
                        "routes": len(routes) + 1,
                        "preset_roundtrip": True,
                        "mobile_no_overflow": True,
                        "external_requests_blocked": True,
                        "audio": audio_result,
                        "javascript_errors": errors,
                        "receiver_commands": len(receiver_commands),
                        "bulletin_placeholders": "disabled; direct, keyboard, back/forward and tablet checks pass",
                    }
                )
                browser.close()
        (args.output / "results.json").write_text(json.dumps(results, indent=2))
        print(json.dumps(results, indent=2))
    except Exception as error:
        print(
            type(error).__name__ + ": " + str(error).replace(origin, "[SDR_ORIGIN]"),
            file=sys.stderr,
        )
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
