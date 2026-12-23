# AirDrone tests

Browser tests that drive the real game in headless Chrome with software WebGL. They do not need a GPU or a camera.

## Setup

```bash
cd tests
npm install                              # a local copy of three.js, so the tests run offline
pip install -r requirements.txt
python3 -m playwright install chromium
```

## Run

```bash
python3 suite.py                 # everything, about 10 minutes
python3 suite.py menu keys       # only some groups
python3 eggs.py                  # the hidden extras (spoilers)
```

Groups: `boot`, `menu`, `keys`, `train`, `crash`, `data`, `hands`, `soft`, `small`.

Each check prints PASS or FAIL with a short note, then a summary.

## How it works

- `lib.py` opens `../index.html`, serves three.js from `node_modules`, and blocks every other network request. Hand tracking is tested by feeding synthetic landmarks into the game's own `processHands`, so the MediaPipe model is not needed.
- `pilot.js` is a scripted pilot that flies any course through its gates and lands on the LAND pad. The tests use it for demonstrations.
- The game exposes test hooks on `window.__air`. They are internal and may change.

Set `CHROME_PATH` to use an installed Chrome, or `THREE_DIR` to point at another copy of three.js.
