# AirDrone easter eggs

Spoilers. This is everything AirDrone does that the menu and the README don't spell out, how to set each one off, and what happens. Checked against version 6.0.0.

## The four big ones

### Rush hour, a hidden fifth course

**How:** on the main menu, type `rush` on the keyboard. The four letters have to be in a row. Nothing needs to be focused.

**What happens:** a fifth course, "05 Rush hour", is added to the course list and selected, and the line under the menu says "Unlisted test point 05 added to the card. Good luck. ﹏𓊝﹏".

The course has seven gates, from 1.2 m up to 6.5 m. The floor fans always blow on it, whatever the Air option on the menu is set to. It works like any other course: you can record demos, train a policy, deploy it and run the benchmark.

The unlock is saved in the browser, so the course stays after a reload. "Clear data" only clears the course's demos and policy, not the unlock. To hide the course again, clear the site's data in the browser.

The in-game hint for this one is in the console: `AirDrone.help()` ends with "The test card knows a name."

### Night shift

**How:** on the main menu, click the ﹏𓊝﹏ next to "Arush Giri" at the bottom.

**What happens:** the hangar goes dark. The main lights drop to about a sixth, the sun patch on the floor goes out, the sky sinks below the horizon and the fog turns dark. The menu says "Night shift. The hangar lights are on standby." It stays dark while you fly. Click the sign again for "Day shift", or reload the page.

### Barrel roll

**How:** while flying with the keyboard, type the Konami code: Up, Up, Down, Down, Left, Right, Left, Right, B, A.

**What happens:** the drone does a full roll in under a second, with a chime and the message "Barrel roll ﹏𓊝﹏". The roll only changes how the drone looks, not the physics, so it can't make you crash.

You need to be armed and above about 1.6 m. Lower than that, you get "Climb above 1.5 m first" (the message rounds the height down a little). The arrow keys in the code also nudge the drone slightly. B normally toggles the detection boxes, but the roll toggles them back, so they end up as they were.

### Bullseye

**How:** land within 3 cm of the centre of the tag on the LAND pad. This counts at the end of a clean demonstration, or at the end of an autonomous lap where you never took over.

**What happens:** the result sheet gets a "Bullseye" stamp. For a demo, the summary also starts with "Bullseye: set down within 3 cm of the tag."

## The console

Open the browser's developer console (F12, then Console). On load the game prints the sign in magenta with "AirDrone, made by Arush Giri", then "Curious? Try AirDrone.help()".

| Command | What it does |
|---|---|
| `AirDrone.help()` | Lists the commands, then gives the hint for Rush hour. Returns ﹏𓊝﹏. |
| `AirDrone.export()` | Downloads the current course's demos and policy as a JSON file, the same as Export JSON. |
| `AirDrone.stats()` | Prints a table of every course: clean demos, policy version, best demo time, best solo time and benchmark pass rate. |
| `AirDrone.about()` | Prints the credit line. Returns `rush`. |
| `AirDrone.version` | `6.0.0` |

`window.__air` also exists. It holds the internal hooks the tests use, and it can break things, so treat it as off-limits.

## Things to spot in the hangar

- **The container stack.** The upper container, the rust-red one marked CXRU 518822, has ﹏𓊝﹏ painted faintly near the top corner of its sides.
- **The pilot station monitor.** One of the two screens on the pilot desk shows a fake robotics terminal. The second-to-last line is `[rush] ﹏𓊝﹏ cell02 ready`.
- **The cage banner.** The banner on the safety net by the pilot station carries the airdrone logo and the wobbly-to-clean flight line from the README banner.

## Things in the files

- **View source.** The top of `index.html` has an ASCII drawing of a quadcopter, with the credit and the sign under it.
- **The page's generator tag.** The `generator` meta tag in the page head is just ﹏𓊝﹏.
- **The stylesheet.** It opens with "AirDrone Autonomy Lab, made by Arush Giri (rush) ﹏𓊝﹏".
- **Exported datasets.** Every JSON export carries `"author": "Arush Giri"` and `"sign": "﹏𓊝﹏"`.
- **The 404 page.** Any wrong address on the live site shows "Missed the gate.", with a magenta flight line swerving under a gate, a "Back to the hangar" button and the sign in the corner.
- **The README.** It ends with "There are a few things hidden in here. ﹏𓊝﹏".

## Controls nobody mentions

The menu lists only the basics, and the README lists most keys. These aren't written down anywhere:

- **Shift:** hold it with the movement keys for fine control. The sticks drop to just under half strength.
- **Q and E:** tilt the camera up and down in the Onboard FPV view.
- **Enter:** presses the main button of whatever sheet is open, such as Start, Resume or Deploy.

## Things it does by itself

- **Switching tabs:** if you switch tabs or minimise the window mid-flight, the game pauses itself.
- **Flat battery:** when the battery runs low, the drone lands on its own. It won't arm again until you reset with R or the Reset button, which fits a fresh pack.
- **Lost hands:** if your hands leave the camera mid-flight, the drone holds position, then flies home after a few seconds.
