<div align="center">

<img src="docs/media/banner.jpg" alt="airdrone: a wobbly hand-flown path settles into a clean learned path through three gates, ending at a quadcopter" width="100%">

A hand-tracked drone autonomy lab that runs in your browser.

[![License: MIT](https://img.shields.io/badge/license-MIT-17191a.svg)](LICENSE)
[![Deploy with Vercel](https://img.shields.io/badge/deploy-Vercel-17191a.svg?logo=vercel)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2F404rush%2Fairdrone&project-name=airdrone)
![No build step](https://img.shields.io/badge/build-none-2fb3dc.svg)
![three.js r160](https://img.shields.io/badge/three.js-r160-17191a.svg?logo=threedotjs)
![MediaPipe Hands](https://img.shields.io/badge/MediaPipe-hand%20tracking-17191a.svg)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-d63fd0.svg)](CONTRIBUTING.md)

[**Play it**](https://airdrone.vercel.app) &nbsp;|&nbsp; [Watch the demo](#demo) &nbsp;|&nbsp; [How it works](#how-it-works) &nbsp;|&nbsp; [Run it yourself](#quick-start)

</div>

## Demo

<p align="center">
  <img src="docs/media/demo.webp" alt="The trained policy flying Cell 02 on its own, switching between chase and onboard cameras" width="100%">
</p>

The policy flying the Cell 02 circuit by itself after three hand-flown demonstrations. Nobody is touching the controls.

Longer cut: [One take, 42 s, vertical](docs/media/airdrone-one-take.mp4). One unbroken camera move through a whole autonomous lap.

## Contents

- [What it is](#what-it-is)
- [Features](#features)
- [How it works](#how-it-works)
- [Screenshots](#screenshots)
- [Controls](#controls)
- [Quick start](#quick-start)
- [Deploy your own](#deploy-your-own)
- [Under the hood](#under-the-hood)
- [Privacy](#privacy)
- [Browser support](#browser-support)
- [Project structure](#project-structure)
- [Tests](#tests)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License and credits](#license-and-credits)

## What it is

AirDrone puts you in a drone test hangar with a simulated quadcopter and a webcam. Your hands are the sticks. You fly a course of gates from the HOME pad to the LAND pad, and every clean run is recorded as a demonstration. With two of them, AirDrone fits a flight policy and gives it the controls.

When the policy drifts toward trouble you push a stick to take over. That stretch is saved as a correction and weighed more heavily next time, so each round of training flies the hard parts better. It is the same loop used to train real autonomous drones (imitation learning with human corrections) at a scale you can play with in five minutes.

## Features

**Flying**

- Two-handed webcam control. Left hand climbs and turns, right hand flies. No controller needed.
- Keyboard, gamepad and on-screen touch sticks work too.
- Four flight modes, from a gentle position hold to full attitude control.
- Four camera views: chase, onboard FPV, safety pilot station and mocap overview.

**Learning**

- Every run is recorded at 30 Hz. A cyan ghost replays your best one.
- A training sheet shows how much your runs disagree, gate by gate, and a held-out error.
- Take over at any time during an autonomous run. Your correction goes into the next policy.
- A five-run benchmark in changing air tells you when the policy is flight ready.

**Realism**

- A 240 Hz quadcopter model with motor lag, battery sag, drag, ground effect and vortex ring state.
- HVAC drafts and floor fans that push the drone around.
- A geofence with braking, a battery failsafe and return-to-home when your hands leave the frame.
- Cockpit-style display: attitude indicator, flight mode annunciator, caution and warning messages, plan view and a depth camera.

**Everything else**

- Four test points, from a takeoff-and-land drill to a crosswind course over a container stack.
- Export and import your flight data as JSON or CSV.
- Works on phones and tablets.
- A few things hidden for you to find.

## How it works

```mermaid
flowchart LR
    A[Fly the course<br>with your hands] --> B[Clean runs saved<br>as demonstrations]
    B --> C[Fit a policy<br>to the demos]
    C --> D[Policy flies<br>the course alone]
    D -->|drifts toward trouble| E[You take over<br>for a moment]
    E -->|saved as a correction| C
    D -->|5 clean runs in<br>changing air| F[Flight ready]
```

1. **Demonstrate.** Fly a test point from HOME to LAND, gates in order. Crashes, skipped gates and touchdowns before the finish are rejected.
2. **Train.** The policy is a segment-aligned average of your clean demonstrations: runs are lined up gate by gate, so a slow first half and a fast second half still average sensibly. Corrections count 1.7 times as much as plain demonstrations.
3. **Deploy.** The policy tracks its path with pure pursuit and lands on the tag. Push any stick past about half travel to take over, then let go to hand it back.
4. **Benchmark.** Five autonomous runs with randomized gusts, fan strength, battery charge and start position. Pass them and move to the next test point.

## Screenshots

| | |
|:---:|:---:|
| <img src="docs/media/menu.jpg" alt="The test card menu with four test points and flight records" width="100%"> | <img src="docs/media/demo.jpg" alt="Flying a demonstration with the full cockpit display" width="100%"> |
| **The test card.** Pick a test point and conditions. | **Demonstrating.** Recording a run in SPORT mode. |
| <img src="docs/media/training.jpg" alt="The policy fitting sheet with the disagreement chart" width="100%"> | <img src="docs/media/autonomous.jpg" alt="The policy flying with AUTO and POLICY engaged" width="100%"> |
| **Training.** Where your runs disagree, gate by gate. | **Autonomous.** AUTO and POLICY engaged, magenta path. |
| <img src="docs/media/benchmark.jpg" alt="Benchmark result: 5 of 5 runs clean, flight ready" width="100%"> | <img src="docs/media/night.jpg" alt="The hangar with its lights on standby" width="100%"> |
| **Benchmark.** Five runs in changing air. | **After hours.** You will have to find this one. |

<p align="center">
  <img src="docs/media/phone_menu.jpg" alt="AirDrone menu on a phone" width="230">
  &nbsp;&nbsp;
  <img src="docs/media/phone_fly.jpg" alt="Flying with touch sticks on a phone" width="230">
</p>

## Controls

| | Hands | Keyboard | Touch |
|---|---|---|---|
| Arm the motors | both palms open | Space | Arm |
| Take off | raise your left hand | T, or hold W | Take off, or left stick up |
| Climb, descend, turn | left hand up, down, sideways | W S A D | left stick |
| Forward, back, sideways | right hand (move it, or tilt the palm) | arrow keys | right stick |
| Return home | both fists in the air | H | Home |
| Disarm on the ground | both fists | Space | Disarm |
| Pause | | Esc or P | II button |

More keys: C camera, M flight mode, G ghost, L flight paths, B detection boxes, N recenter hands, K calibrate hands, Tab hide the display, R reset the run. Gamepads are picked up automatically.

If your hands leave the frame mid-flight, the drone holds position, then flies home after a few seconds.

## Quick start

**Play online:** open the deployed site in Chrome or Edge, allow the camera, and sit 60 to 90 cm back in good light.

**Run locally:** there is no build step. AirDrone is one HTML file.

```bash
git clone https://github.com/404rush/airdrone.git
cd airdrone
python3 -m http.server 8080      # or: npx serve .
```

Open `http://localhost:8080`. The camera only works on `localhost` or `https`, so opening the file straight from disk gives you keyboard play only.

## Deploy your own

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2F404rush%2Fairdrone&project-name=airdrone)

Or by hand:

1. Push this repository to GitHub.
2. In Vercel choose **Add New, Project** and import it.
3. Keep the framework preset on **Other**. No build command, no output directory.
4. Deploy.

From the command line: `npx vercel --prod`.

`vercel.json` adds security headers and allows the camera on your own domain only. `.vercelignore` keeps the tests and docs out of the deployment.

After the first deploy, replace `https://airdrone.vercel.app` in this README with your address, and change `/og.jpg` in the `og:image` tag of `index.html` to the full URL. Some link previews only accept absolute image addresses.

## Under the hood

| Part | How |
|---|---|
| Rendering | three.js r160 with ambient occlusion, bloom, area lights and a procedural hangar. Graphics quality steps down on its own if the frame rate drops. |
| Hand tracking | MediaPipe Hand Landmarker in video mode, in the browser. Hands are matched across frames so left and right do not swap. |
| Flight model | Fixed 240 Hz step. Thrust from four motors with lag, battery voltage sag under load, quadratic drag, ground effect near the floor, vortex ring state in fast descents, wind from drafts and fans. |
| Flight controller | Position and velocity loops over a second-order attitude loop, per flight mode. Speed-aware geofence and ceiling. |
| Policy | Segment-aligned average of clean demonstrations plus weighted corrections, flown with pure-pursuit tracking and a precision landing phase. |
| Storage | Flight data and policies in `localStorage`, trimmed to the 12 best clean runs and 4 crashes per test point. |

## Privacy

Hand tracking runs entirely in your browser. Camera frames are never uploaded or stored. Flights and policies stay in your browser's storage, and you can export or delete them from the lab panel.

The page loads three.js from jsDelivr, the hand tracking model from Google's storage and the B612 and Anybody fonts (plus one glyph for the maker's sign) from Google Fonts. Your browser caches them after the first visit.

## Browser support

| Browser | Keyboard and touch | Hand tracking |
|---|---|---|
| Chrome, Edge | yes | yes, the best experience |
| Firefox | yes | should work, less tested |
| Safari on macOS and iOS | yes | should work once camera access is allowed, less tested |
| Phones and tablets | touch sticks | front camera, if the device keeps up |

## Project structure

```
airdrone/
├── index.html            the whole game: markup, styles and code
├── 404.html              not-found page
├── favicon.svg           icon, plus icon-192.png and icon-512.png
├── og.jpg                link preview image
├── site.webmanifest      install metadata
├── vercel.json           headers for Vercel
├── docs/
│   ├── brand/            logo, wordmarks, brand guide, generator
│   └── media/            banner, demo, screenshots
├── tests/                browser tests (not deployed)
└── .github/              issue and pull request templates, CI
```

## Tests

`tests/` drives the real game in headless Chrome with software WebGL. It clicks every button and option, flies scripted demonstrations, trains, deploys, benchmarks, imports and exports data, feeds synthetic hand landmarks through the real tracking code, and checks for softlocks: deploys that never end, benchmarks that fail partway, broken physics values, lost focus.

```bash
cd tests
npm install
pip install -r requirements.txt
python3 -m playwright install chromium
python3 suite.py
```

Details in [tests/README.md](tests/README.md).

## Roadmap

Ideas, not promises:

- More test points, and a course editor.
- Share a trained policy as a link and race it against a friend's.
- Replay viewer with a scrubbable timeline.
- A bridge to real hardware over WebSerial, so a policy trained here can be tried on a small indoor drone.

## Contributing

Bug reports, ideas and pull requests are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md), and please follow the [code of conduct](CODE_OF_CONDUCT.md). Security issues go through [SECURITY.md](SECURITY.md).

## License and credits

AirDrone is released under the [MIT License](LICENSE). Use it, change it and share it, privately or commercially. Keep the copyright notice.

Built with:

- [three.js](https://threejs.org) (MIT)
- [MediaPipe Tasks Vision](https://developers.google.com/mediapipe) hand landmarker (Apache 2.0)
- [B612](https://github.com/polarsys/b612), the Airbus cockpit typeface (SIL Open Font License)
- [Anybody](https://fonts.google.com/specimen/Anybody) by Tyler Finck, used for the wordmark (SIL Open Font License)

These load from public CDNs and are not part of this repository.

If you use AirDrone in research or teaching, [CITATION.cff](CITATION.cff) has the citation details.

<br>

<div align="center">

Made by **Arush Giri** ([@404rush](https://github.com/404rush))

<sub>There are a few things hidden in here. ﹏𓊝﹏</sub>

</div>
