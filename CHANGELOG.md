# Changelog

## Unreleased

### Fixed
- The barrel roll asked you to climb above 1.5 m but actually needed 1.6 m. It now starts at 1.5 m, as the message says.
- The Rush hour course description said two of its gates were high. Three are.
- Two keyboard checks failed on GitHub Actions. They held keys for a fixed number of seconds, but a runner drawing about one frame a second only flew a fraction of that. Flight checks now wait for the drone to reach the expected state, and `TEST_FPS` caps the frame rate so slow runners can be tested locally.

## 6.0.0, 2026-12-09

First public release.

### Added
- Touch controls on phones and tablets: two sticks plus Arm, Take off, Home and Camera buttons.
- An on-screen pause button, so the game can be paused without a keyboard.
- The game pauses itself when you switch tabs mid-flight.
- Escape cancels hand calibration and closes the settings sheet.
- `AirDrone` console helpers: `help()`, `stats()`, `export()`, `about()`.
- Brand: a top-down quadcopter mark on a magenta tile, an `airdrone` wordmark in Anybody Italic, and a banner that draws the game's idea as a plan of the test cell. Wordmarks, brand guide and generator script live in `docs/brand/`. The game uses it too: the menu header, HUD colours, flight lines, a banner on the cage and the 404 page.
- Banner, demo animation and screenshots in `docs/`.
- Favicon, app icons, link preview image, web manifest, 404 page and Vercel config.
- Contributing guide, code of conduct, security policy, citation file, issue and pull request templates, and a GitHub Actions workflow that runs the tests.
- Browser test suite in `tests/`.
- A few hidden things.

### Fixed
- Pressing Enter on a test point started a flight, and asked for the camera, instead of selecting it.
- Tab, Space and the arrow keys were blocked everywhere, so the menus could not be used from the keyboard and sliders ignored arrow keys.
- Re-arming after a finished demo could record a fake run that ended the moment it started.
- An autonomous run that landed without flying every gate, or landed on the wrong pad, never ended.
- An autonomous run that stopped making progress never timed out.
- Clearing data during a deploy left the policy flying with no policy, and the next landing threw an error.
- An error inside the benchmark left the game paused for good.
- A non-finite value in the physics froze the drone and stopped the frame loop.
- After an automatic landing on a critical battery the drone could be re-armed and flown at 0%.
- The training sheet's Skip button did not skip.
- The Clear data button came back labelled "Clear".
- Escape from the settings sheet over a paused game resumed the flight behind the open sheet.
- Keyboard focus left on a sheet button could fire that button again from Space or Enter in flight.
- The automatic quality message named a "Performance" setting that does not exist.
- Small screens: the flight mode strip, status bar and panels overlapped on phones.