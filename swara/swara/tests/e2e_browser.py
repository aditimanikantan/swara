"""Drive the real page in Chromium with a synthetic singer as the microphone.

Run the server first, then:  python tests/e2e_browser.py
It checks the wiring only. It says nothing about real voices or real rooms.
"""
from playwright.sync_api import sync_playwright

FAKE = """
window.plan = [];   // one entry per recording: list of [hz, seconds]
navigator.mediaDevices.getUserMedia = async () => {
  const ctx = new AudioContext(), out = ctx.createMediaStreamDestination();
  await ctx.resume();
  let t = ctx.currentTime + 0.4;
  for (const [hz, sec] of (window.plan.shift() || [])) {
    const osc = ctx.createOscillator(), g = ctx.createGain();
    osc.type = "sawtooth"; osc.frequency.value = hz; g.gain.value = 0.3;
    osc.connect(g).connect(out); osc.start(t); osc.stop(t += sec);
  }
  return out.stream;
};
window.SpeechRecognition = window.webkitSpeechRecognition = class {
  start() { window.ear = this; }
  abort() {}
};
"""

SA, RE = 196.0, 196.0 * 2 ** (1 / 12)   # Mayamalavagowla uses R1
with sync_playwright() as p:
    browser = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
    page = browser.new_page(viewport={"width": 420, "height": 900})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.add_init_script(FAKE)
    page.goto("http://127.0.0.1:8000")
    # Sing the arohanam with a deliberately sharp Ri.
    steps = [0, 2, 4, 5, 7, 8, 11, 12]
    phrase = [[SA * 2 ** (s / 12), 0.7] for s in steps]
    page.evaluate(f"window.plan = [[[{SA}, 3]], {phrase}]")
    page.click("#start")
    page.wait_for_selector("#marks span", timeout=90000)
    print("marks:", page.locator("#marks").inner_text().replace("\n", " "))
    page.wait_for_function("document.querySelector('#status').textContent.startsWith('Your turn')", timeout=60000)
    page.screenshot(path="/tmp/swara.png")
    page.evaluate("window.ear.onresult({results: [[{transcript: 'bas'}]]})")
    page.wait_for_selector("#card:not([hidden])", timeout=60000)
    print(page.locator("#cardText").inner_text())
    page.evaluate("window.ear = null")
    print(page.locator("#ragaBox").inner_text())
    print("page errors:", errors)
    browser.close()
