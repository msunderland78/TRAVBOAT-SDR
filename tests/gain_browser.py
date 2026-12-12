"""Offline browser check of the converter readout, gain measurement, FM de-emphasis and recording.

Run: .venv/bin/python tests/gain_browser.py [--output DIR]

Serves the real website on a loopback port with a temporary database. Receiver
observations come from the real receiver engine and DSP fed by a modelled front
end, written to a temporary status file; receiver commands go to a recorder.
Nothing here contacts BOATPI5, opens USB or tunes a radio, and it is not a
physical Safari/iOS or audible-output test.
"""

import argparse
import copy
import json
from pathlib import Path
import socket
import sys
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "services/api"), str(ROOT / "services/radio"), str(ROOT / "tests")]

from argon2 import PasswordHasher  # noqa: E402
import numpy as np  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
import uvicorn  # noqa: E402

from sdrapp.config import Settings  # noqa: E402
from sdrapp.db import User  # noqa: E402
from sdrapp.main import create_app  # noqa: E402
from test_gain_sweep import R820T_STEPS, front_end, make_engine  # noqa: E402
from test_vhf import command  # noqa: E402

PASSWORD = "test-only-password-not-a-deployed-secret"
BROWSER = "fixture-browser-0001"
RECORD_NOTE = "weak aircraft on the ground"
STEP = 3 * 65536 / 2 / 1536000  # simulated seconds per block: one block in three is processed


def observations(directory):
    """Named receiver observations from the real engine on a modelled front end."""
    states = {}

    def run(name, carrier, burst=None):
        rx, device, clock = make_engine(directory / name, R820T_STEPS)
        rng = np.random.default_rng(7)
        tune = dict(module="aircraft-voice", client_id=BROWSER)
        keep = lambda: copy.deepcopy(json.loads(json.dumps(rx.snapshot())))  # noqa: E731

        def feed(blocks, gain=None, level=carrier):
            for _ in range(blocks):
                clock[0] += STEP
                rx.process(front_end(rng, device.gain if gain is None else gain, level))
            rx.command({"kind": "heartbeat", "instance": "test-api"})  # the website stays connected

        if name == "steady":
            states["idle"] = keep()
        rx.command(command(rx, frequency_hz=132650000, gain_db=19.7, squelch_db=0, **tune))
        feed(60)
        if name == "steady":
            states["listening"] = keep()
            feed(12, gain=49.6)  # a burst strong enough to reach the converter's limits
            states["clipping"] = keep()
            feed(170)  # more than ten seconds later the hold has cleared
        rx.command(command(rx, action="gain_sweep", **tune))
        while rx.data["gain_sweep"]["state"] == "running":
            done = len(rx.data["gain_sweep"]["results"])
            feed(1, level=2.0 if burst and burst[0] <= done < burst[1] else carrier)
            if name == "steady" and done == 11 and "running" not in states:
                states["running"] = keep()
        feed(30)
        states[name] = keep()
        if name == "steady":
            rx.command(command(rx, action="gain_sweep", **tune))
            while len(rx.data["gain_sweep"]["results"]) < 5:
                feed(1)
            rx.command(command(rx, action="stop", **tune))
            states["interrupted"] = keep()

    for name, carrier, burst in [("steady", 0.0939, None), ("quiet", 0.0, None),
                                 ("intermittent", 0.0, (9, 12))]:
        (directory / name).mkdir()
        run(name, carrier, burst)

    # Weather listening, before and after FM de-emphasis is applied.
    (directory / "weather").mkdir()
    rx, device, clock = make_engine(directory / "weather", R820T_STEPS)
    rng = np.random.default_rng(9)
    weather = dict(module="marine-weather", client_id=BROWSER)
    rx.command(command(rx, frequency_hz=162550000, gain_db=19.7, squelch_db=0, **weather))
    for name, change in [("weather", None), ("weather_on", True)]:
        if change:
            rx.command(command(rx, action="settings", deemphasis=change, **weather))
        for _ in range(40):
            clock[0] += STEP
            rx.process(front_end(rng, 19.7, 0.0939))
        rx.command({"kind": "heartbeat", "instance": "test-api"})
        states[name] = copy.deepcopy(json.loads(json.dumps(rx.snapshot())))

    # Aircraft listening with the look-back held, then a recording running and saved.
    (directory / "record").mkdir()
    rx, device, clock = make_engine(directory / "record", R820T_STEPS)
    rng = np.random.default_rng(13)
    air = dict(module="aircraft-voice", client_id=BROWSER)
    rx.command(command(rx, frequency_hz=132650000, gain_db=19.7, squelch_db=0, **air))

    def listen(blocks):
        for _ in range(blocks):
            clock[0] += STEP
            rx.process(front_end(rng, 19.7, 0.0939))
        rx.command({"kind": "heartbeat", "instance": "test-api"})
        return copy.deepcopy(json.loads(json.dumps(rx.snapshot())))

    states["rec_ready"] = listen(60)
    rx.command(command(rx, action="record", record_seconds=15, note=RECORD_NOTE, **air))
    states["rec_running"] = listen(40)
    rx.command(command(rx, action="record_stop", **air))
    states["rec_saved"] = listen(5)
    return states


CHECK = r"""async ({steps}) => {
  const check=(ok,why)=>{if(!ok)throw new Error(why);};
  const text=s=>document.querySelector(s).textContent;
  const panel=document.querySelector('.gain-panel'),canvas=document.querySelector('#gain-sweep-chart');
  const rows=()=>[...panel.querySelectorAll('[data-gain-rows] tr')];
  check(rows().length===steps,'one table row per gain step: '+rows().length);
  const suggested=rows().filter(r=>r.dataset.mark==='suggested'),set=rows().filter(r=>r.dataset.mark==='set');
  check(suggested.length===1&&suggested[0].cells[0].textContent==='22.9 dB · Suggested','suggested row: '+suggested[0]?.cells[0].textContent);
  check(set.length===1&&set[0].cells[0].textContent==='19.7 dB · Set now','set row');
  const railed=rows().filter(r=>r.cells[4].textContent.startsWith('×'));
  check(railed.length>=5&&railed.every(r=>Number(r.cells[0].textContent.split(' ')[0])>=38.6),'rail hits marked with a cross, not color alone');
  check(rows().filter(r=>r.cells[4].textContent==='None').length===steps-railed.length,'clean steps say None');
  check(text('[data-gain-headline]')==='Suggested gain: 22.9 dB','headline '+text('[data-gain-headline]'));
  check(text('[data-gain-advice]').includes('lowest step within 1 dB')&&text('[data-gain-advice]').includes('Rail hits began at 38.6 dB'),'advice wording');
  check(text('[data-gain-summary]').includes('132.650 MHz AM')&&text('[data-gain-summary]').includes('29 of 29 steps'),'summary');
  check(canvas.getAttribute('aria-label').includes('29 steps')&&canvas.getAttribute('aria-label').includes('Suggested gain: 22.9 dB'),'chart text alternative');
  // Both series and the rail marks are actually drawn, in their own colors.
  const pixels=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
  const count=(r,g,b)=>{let n=0;for(let i=0;i<pixels.length;i+=4)if(Math.abs(pixels[i]-r)<12&&Math.abs(pixels[i+1]-g)<12&&Math.abs(pixels[i+2]-b)<12)n++;return n;};
  check(count(0x33,0x8c,0xed)>300,'signal series drawn');check(count(0xe7,0x66,0x24)>300,'noise-floor series drawn');
  check(count(0xdc,0x3c,0x3d)>20,'rail-hit crosses drawn');
  return true;
}"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, help="directory for screenshots")
    args = parser.parse_args()
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sdr-gain-") as temporary:
        work = Path(temporary)
        print("Building receiver observations from the engine and modelled front end…", flush=True)
        states = observations(work)
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        listener.close()
        origin = f"http://127.0.0.1:{port}"
        status_file = work / "status.json"
        app = create_app(Settings(data_dir=work / "state", origin=origin, root=ROOT,
                                  radio_status=status_file, radio_socket=Path("/unused-test.sock")))
        selected, commands, stopping = ["idle"], [], threading.Event()

        def publish():
            while not stopping.is_set():
                state = {**states[selected[0]], "observed_at": time.time()}
                temporary_file = status_file.with_suffix(".tmp")
                temporary_file.write_text(json.dumps(state))
                temporary_file.replace(status_file)
                stopping.wait(0.25)

        async def radio(payload):
            if payload["kind"] == "command":
                commands.append(payload)
                if payload["action"] == "gain_sweep":
                    selected[0] = "running"
                elif payload["action"] == "settings" and payload["deemphasis"]:
                    selected[0] = "weather_on"
                elif payload["action"] == "record":
                    selected[0] = "rec_running"
                elif payload["action"] == "record_stop":
                    selected[0] = "rec_saved"
            return {"ok": True, "revision": states[selected[0]]["revision"]}

        app.state.radio.request = radio
        server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
        threads = [threading.Thread(target=publish, daemon=True),
                   threading.Thread(target=server.run, daemon=True)]
        for thread in threads:
            thread.start()
        while not server.started:
            time.sleep(0.05)
        with app.state.store.session() as db:
            db.add(User(username="operator", role="operator",
                        password_hash=PasswordHasher().hash(PASSWORD)))
        try:
            with sync_playwright() as p:
                for name in ["chromium", "firefox", "webkit"]:
                    browser = getattr(p, name).launch()
                    context = browser.new_context(viewport={"width": 1440, "height": 1100})
                    context.add_init_script(f"sessionStorage.setItem('sdr-controller','{BROWSER}')")
                    context.route("**/*", lambda route: route.continue_()
                                  if route.request.url.startswith(origin + "/") else route.abort())
                    page = context.new_page()
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))

                    def show(state, selector, expected):
                        selected[0] = state
                        page.wait_for_function(
                            "([s,t])=>document.querySelector(s)?.textContent.includes(t)",
                            arg=[selector, expected], timeout=15000)

                    text = lambda selector: page.locator(selector).inner_text()  # noqa: E731
                    measure = page.locator('[data-vhf-action="gain_sweep"]')
                    selected[0], before = "idle", len(commands)
                    page.goto(origin + "/login", wait_until="domcontentloaded")
                    page.get_by_label("Username", exact=True).fill("operator")
                    page.get_by_label("Password", exact=True).fill(PASSWORD)
                    page.get_by_role("button", name="Sign in", exact=True).click()
                    page.wait_for_selector(".page")
                    page.locator('nav [data-module="aircraft-voice"]').click()
                    page.wait_for_selector('[data-page="aircraft-voice"] .gain-panel')
                    show("idle", "#vhf-state", "Idle")
                    assert measure.is_disabled() and text("#vhf-headroom") == "—"
                    assert text("[data-gain-state]") == "Start reception on one frequency first."
                    assert page.locator("[data-gain-result]").is_hidden()
                    assert page.locator("#vhf-converter").get_attribute("data-converter") == "unknown"

                    show("listening", "#vhf-converter-state", "OK")
                    assert text("#vhf-headroom").endswith(" dB") and float(text("#vhf-headroom")[:-3]) > 6
                    assert text("#vhf-rail") == "None" and "Measured over" in text("#vhf-rail-count")
                    assert text("#vhf-level-avg").startswith("2 s average -")
                    assert text("#vhf-snr-avg").startswith("2 s average 1")  # about 18 dB
                    assert text("#vhf-noise").startswith("Noise floor -6")
                    assert page.locator("#vhf-converter").get_attribute("data-converter") == "ok"
                    assert measure.is_enabled()
                    assert text("[data-gain-state]").startswith("Ready: about 58 seconds on 132.650 MHz")
                    assert page.locator("#vhf-gain option").count() == 30  # automatic plus 29 steps

                    show("clipping", "#vhf-converter-state", "Clipping")
                    assert text("#vhf-converter-advice") == "Reduce RF gain"
                    assert text("#vhf-headroom") == "0.0 dB" and text("#vhf-rail").endswith(" %")
                    assert "samples in" in text("#vhf-rail-count")
                    assert page.locator("#vhf-converter").get_attribute("data-converter") == "clipping"

                    states["other"] = {**states["listening"], "owner_client_id": "someone-else-0001"}
                    show("other", "[data-gain-state]", "Another browser controls the receiver")
                    assert measure.is_disabled()

                    show("listening", "[data-gain-state]", "Ready:")
                    measure.click()
                    page.wait_for_function("()=>document.querySelector('#vhf-rx-badge').textContent==='GAIN TEST'")
                    sent = commands[before:]
                    assert len(sent) == 1 and sent[0]["action"] == "gain_sweep"
                    assert sent[0]["module"] == "aircraft-voice" and sent[0]["client_id"] == BROWSER
                    assert sent[0]["expected_revision"] == states["listening"]["revision"]
                    assert text("#vhf-state") == "Measuring gain steps"
                    assert "Measuring step 12 of 29" in text("[data-gain-state]")
                    assert "19.7 dB" in text("[data-gain-state]") and "audio is paused" in text("#vhf-reason")
                    assert "now at" in text("#vhf-gain-state") and "Tuner AGC Off" in text("#vhf-gain-state")
                    assert measure.is_disabled() and page.locator("#vhf-apply-settings").is_disabled()
                    assert "gain measurement to finish" in text("#vhf-settings-state")
                    assert text("[data-gain-headline]") == "Measuring…"
                    assert page.locator("[data-gain-rows] tr").count() == 11
                    assert page.locator("[data-gain-use]").is_disabled()
                    assert page.locator('.stop[data-vhf-action="stop"]').first.is_enabled()

                    show("steady", "[data-gain-headline]", "Suggested gain: 22.9 dB")
                    assert page.evaluate(CHECK, {"steps": 29})
                    assert text("#vhf-rx-badge") == "LIVE AM" and text("#vhf-state") == "Receiving"
                    assert "Tuner AGC: Off · manual 19.7 dB" in text("#vhf-gain-state")
                    box = page.locator("#gain-sweep-chart").bounding_box()
                    page.mouse.move(box["x"] + box["width"] * 0.55, box["y"] + box["height"] / 2)
                    page.wait_for_function(
                        "()=>document.querySelector('[data-gain-readout]').textContent.includes('dB gain · signal')")
                    if name == "chromium" and args.output:
                        page.evaluate("document.querySelector('.gain-panel').scrollIntoView()")
                        page.locator(".tune-panel").screenshot(path=str(args.output / "converter-desktop.png"))
                        page.locator(".gain-panel").screenshot(path=str(args.output / "gain-steady-desktop.png"))
                    page.mouse.move(2, 2)

                    # Drafts fill the selector only; no receiver command is sent.
                    sent_before = len(commands)
                    # The selector still holds this page's own draft (28 dB for a new Aircraft
                    # selection), not the 19.7 dB that the receiver has applied.
                    assert page.locator("#vhf-gain").input_value() == "28"
                    page.locator("[data-gain-use]").click()
                    assert page.locator("#vhf-gain").input_value() == "22.9"
                    assert "Changes not applied" in text("#vhf-settings-state")
                    assert "Apply receiver settings to use it" in text("#toast")
                    page.locator('[data-gain-rows] button[data-gain-draft="25.4"]').click()
                    assert page.locator("#vhf-gain").input_value() == "25.4"
                    time.sleep(1.3)  # a later state push must not undo the draft or send anything
                    assert page.locator("#vhf-gain").input_value() == "25.4"
                    assert len(commands) == sent_before

                    show("quiet", "[data-gain-headline]", "Noise floor only · starting point 25.4 dB")
                    assert "No steady signal was present." in text("[data-gain-advice]")
                    assert "at least 10 dB above the converter's own floor" in text("[data-gain-advice]")
                    if name == "chromium" and args.output:
                        page.locator(".gain-panel").screenshot(path=str(args.output / "gain-quiet-desktop.png"))
                    show("intermittent", "[data-gain-advice]", "Traffic came and went")
                    assert text("[data-gain-headline]").startswith("Noise floor only · starting point")
                    if name == "chromium" and args.output:
                        page.locator(".gain-panel").screenshot(path=str(args.output / "gain-intermittent-desktop.png"))
                    show("interrupted", "[data-gain-headline]", "Measurement interrupted")
                    assert page.locator("[data-gain-use]").is_disabled() and measure.is_disabled()
                    assert page.locator("[data-gain-rows] tr").count() == 5
                    assert "5 of 29 steps" in text("[data-gain-advice]")

                    # Recording: Aircraft only, explicit, and it leaves reception alone.
                    start = page.locator('[data-vhf-action="record"]')
                    finish = page.locator('[data-vhf-action="record_stop"]')
                    assert start.is_disabled() and finish.is_disabled()  # the receiver is stopped
                    assert "Start reception" in text("[data-record-state]")
                    show("rec_ready", "[data-record-state]", "Ready · the last 1 s on 132.650 MHz")
                    assert start.is_enabled() and finish.is_disabled()
                    assert text("[data-record-rows]") == "No recordings saved."
                    assert "0 saved" in text("[data-record-storage]")
                    states["rec_other"] = {**states["rec_ready"], "owner_client_id": "someone-else-0001"}
                    show("rec_other", "[data-record-state]", "Another browser controls the receiver")
                    assert start.is_disabled()
                    show("rec_ready", "[data-record-state]", "Ready")
                    page.locator("#record-seconds").select_option("15")
                    page.locator("#record-note").fill("  " + RECORD_NOTE + " ")
                    start.click()
                    page.wait_for_function(
                        "()=>document.querySelector('[data-record-state]').textContent.startsWith('Recording 132.650 MHz')")
                    assert len(commands) == sent_before + 1 and commands[-1]["action"] == "record"
                    assert commands[-1]["record_seconds"] == 15 and commands[-1]["note"] == RECORD_NOTE
                    assert commands[-1]["module"] == "aircraft-voice"
                    assert "1 s before the button" in text("[data-record-state]")
                    assert "of 15 s after" in text("[data-record-state]")
                    assert text("#vhf-rx-badge") == "LIVE AM" and text("#vhf-state") == "Receiving"
                    assert start.is_disabled() and finish.is_enabled()
                    assert page.locator("#vhf-apply-settings").is_enabled()
                    finish.click()
                    page.wait_for_function(
                        "()=>document.querySelector('[data-record-last]').textContent.startsWith('Saved ')")
                    assert len(commands) == sent_before + 2 and commands[-1]["action"] == "record_stop"
                    assert "Finished early by the operator" in text("[data-record-last]")
                    assert page.locator("[data-record-rows] tr").count() == 1
                    assert RECORD_NOTE in text("[data-record-rows]") and "132.650" in text("[data-record-rows]")
                    assert "1 saved" in text("[data-record-storage]") and "512.0 MB" in text("[data-record-storage]")
                    assert start.is_enabled() and finish.is_disabled()
                    if name == "chromium" and args.output:
                        page.locator(".record-panel").screenshot(path=str(args.output / "record-saved-desktop.png"))
                    sent_before += 2

                    # The other voice pages carry the panel; a result from another section offers no draft.
                    selected[0] = "steady"
                    for route in ["marine-weather", "marine-vhf"]:
                        page.locator(f'nav [data-module="{route}"]').click()
                        page.wait_for_selector(f'[data-page="{route}"] .gain-panel')
                        page.wait_for_function(
                            "()=>document.querySelector('[data-gain-state]').textContent.includes('Another section is using the receiver')"
                            "&&document.querySelector('[data-gain-headline]').textContent.includes('Suggested gain')")
                        assert page.locator("[data-gain-use]").is_disabled() and measure.is_disabled()
                        assert "measured in another section" in text("[data-gain-summary]")
                        assert page.locator("[data-gain-rows] button:not([disabled])").count() == 0
                        assert page.locator("#vhf-converter").get_attribute("data-converter") == "ok"
                        assert page.locator(".record-panel").count() == 0  # Aircraft only

                    page.set_viewport_size({"width": 390, "height": 844})
                    for route in ["marine-vhf", "marine-weather", "aircraft-voice"]:
                        page.locator(f'nav [data-module="{route}"]').click()
                        page.wait_for_selector(f'[data-page="{route}"] .gain-panel')
                        page.wait_for_function(
                            "()=>document.querySelectorAll('[data-gain-rows] tr').length===29")
                        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), route
                    assert page.evaluate(CHECK, {"steps": 29})
                    if name == "chromium" and args.output:
                        page.locator(".gain-panel").screenshot(path=str(args.output / "gain-steady-mobile.png"))
                        page.locator(".tune-panel").screenshot(path=str(args.output / "converter-mobile.png"))
                    assert len(commands) == sent_before and not errors, errors

                    # FM de-emphasis: offered on the FM pages only, a draft until Apply.
                    assert page.locator("#vhf-deemphasis").count() == 0  # Aircraft is AM
                    # Wait for the weather observation first, so the page opens with the
                    # receiver's applied settings and not its own defaults as drafts.
                    show("weather", "[data-gain-state]", "Another section is using the receiver")
                    page.locator('nav [data-module="marine-weather"]').click()
                    page.wait_for_selector('[data-page="marine-weather"] #vhf-deemphasis')
                    show("weather", "#vhf-settings-state", "De-emphasis: Off.")
                    emphasis = page.locator("#vhf-deemphasis")
                    assert emphasis.input_value() == "off"
                    assert "Changes not applied" not in text("#vhf-settings-state")
                    emphasis.select_option("on")
                    assert "De-emphasis: Off. Changes not applied." in text("#vhf-settings-state")
                    assert len(commands) == sent_before
                    page.locator("#vhf-apply-settings").click()
                    page.wait_for_function(
                        "()=>document.querySelector('#vhf-settings-state').textContent.includes('De-emphasis: On.')")
                    assert len(commands) == sent_before + 1
                    assert commands[-1]["action"] == "settings" and commands[-1]["deemphasis"] is True
                    assert commands[-1]["module"] == "marine-weather"
                    assert commands[-1]["frequency_hz"] == 162550000
                    assert "Changes not applied" not in text("#vhf-settings-state")
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    # The choice is receiver-wide: the other FM page opens showing it.
                    page.locator('nav [data-module="marine-vhf"]').click()
                    page.wait_for_selector('[data-page="marine-vhf"] #vhf-deemphasis')
                    assert page.locator("#vhf-deemphasis").input_value() == "on"
                    assert len(commands) == sent_before + 1 and not errors, errors
                    print(name, browser.version, "converter readout, measurement states, drafts, "
                          "de-emphasis setting, recording, three voice pages and 390px layout passed",
                          flush=True)
                    browser.close()
        finally:
            stopping.set()
            server.should_exit = True
            threads[1].join(5)


if __name__ == "__main__":
    main()
