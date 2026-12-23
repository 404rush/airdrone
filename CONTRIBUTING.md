# Contributing to AirDrone

Thanks for wanting to help. AirDrone is small and friendly to newcomers, so a first pull request is very welcome here.

## Ways to help

- **Report a bug.** Use the bug report template. Say which browser and device you used, whether you flew with hands, keys, touch or a gamepad, and the steps that led to the problem. A line from the browser console helps a lot.
- **Suggest an idea.** Use the feature request template. Describe what you want to do in the game, not only the change you have in mind.
- **Fix something.** Issues labelled `good first issue` are a good place to start.
- **Design a test point.** New courses are a list of gates in `COURSES` near the top of the script. Fly it by hand and let the policy fly it before you send it.
- **Improve the docs.** Typos, clearer steps and better screenshots all count.

## Set up

AirDrone has no build step and no dependencies to install. It is one HTML file.

```bash
git clone https://github.com/404rush/airdrone.git
cd airdrone
python3 -m http.server 8080      # or: npx serve .
```

Open `http://localhost:8080`. Use `localhost`, not the file path, so the browser allows the camera.

Useful while developing:

- The game exposes its internals on `window.__air` for testing and poking around in the console.
- Type `AirDrone.help()` in the console for a few helpers.
- Set Graphics to Light on the test card if your machine runs hot.

## Where things are

`index.html` holds everything, in this order:

1. Styles, grouped by screen: test card, HUD, sheets, touch controls.
2. Markup for the menu, HUD and sheets.
3. The script, roughly:
   - constants, test points (`COURSES`) and the flight model parameters (`P`)
   - the hangar, drone and gate builders
   - the flight model (`step`), flight controller and `simTick`
   - hand tracking (`processHands`, `handGestures`) and other inputs (`gatherInput`)
   - recording, training (`buildPolicy`), the autopilot (`AUTO`) and the benchmark
   - HUD drawing, sheets and the main `frame` loop

## Code style

- Match the code around your change. The script is written in a compact style on purpose, so the whole game stays one readable file.
- Plain modern JavaScript, no frameworks, no build tools.
- Keep the game working offline after the first load. Do not add new network requests without a good reason.
- Keep it accessible: every control should work from the keyboard, and on-screen text should stay readable on a phone.
- UI text is plain, short and in sentence case. Say what happens, for example "Deploy autonomously", not "Submit".

## Test your change

Run the browser tests before you open a pull request:

```bash
cd tests
npm install
pip install -r requirements.txt
python3 -m playwright install chromium
python3 suite.py
```

The full suite takes about ten minutes. While working you can run only the groups you touched, for example `python3 suite.py menu keys`. If you fix a bug, add a check that would have caught it. See [tests/README.md](tests/README.md).

Also try your change by hand in at least one browser, and on a phone if it touches layout or touch controls.

## Pull requests

1. Fork the repository and create a branch from `main`, named after the change, for example `fix-landing-timeout`.
2. Keep each pull request to one change. Small pull requests get reviewed faster.
3. Write commit messages in the imperative: "Fix deploy that never ends", not "Fixed" or "Fixes".
4. Fill in the pull request template: what changed, why, and how you checked it.
5. Add a line to `CHANGELOG.md` under an "Unreleased" heading.

## Code of conduct

Be kind and assume good intent. The full [code of conduct](CODE_OF_CONDUCT.md) applies everywhere in this project.

## License

By contributing you agree that your work is released under the [MIT License](LICENSE) of this project.
