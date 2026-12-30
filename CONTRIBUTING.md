# Contributing

Thank you for helping. Testing, corrections and code are all welcome, and English is the project language.

## Report a problem
Open an issue with:
- the version (passenger or freighter) and the livery
- what you did, what you expected and what happened
- a screenshot, and your simulator version

If you know how the real aircraft behaves, describe it in your own words and name your source. Please do not upload copyrighted manuals.

## Change something
1. Fork the repository and create a branch.
2. Make your change. Keep one topic per pull request.
3. Run the tests that cover it (see below).
4. Open a pull request that says what changed and whether you tried it in the simulator.

### Where things are
| You want to change | Look in |
| --- | --- |
| Flight model, engines, systems, cameras | `scripts/config.py` (writes the `.cfg` files) |
| Cockpit switches, animations, lights | `scripts/behaviours.py` |
| Aircraft systems logic and EICAS | `project/PackageSources/html_ui/.../B744/SYS` |
| FMC, PFD and ND | `project/PackageSources/html_ui/.../B744/FMC` |
| Tablet | `project/PackageSources/html_ui/.../B744/EFB` |
| Doors | `scripts/doors.py`, `scripts/door_mechanisms.py` |
| Passenger cabin | `scripts/passenger_cabin.py` |

### Try a panel change quickly
Edit the `.js` or `.css` file inside the installed `fosswings-aircraft-b744` folder, then reload the aircraft. If the file size changes, update its size in `layout.json`.

### Tests
The tests need Node.js, Python 3 with NumPy, and `playwright-core`. Clone the repository to `~/Projects/fosswings-747-400`, because the scripts use that path.

    node --expose-internals tests/engine_syntax.js
    node tests/tablet.js
    node tests/systems.js
    node tests/radios.js
    node tests/failures.js

Some scripts also use local paths for the simulator, the test browser and the model sources. Change them to match your computer. Panels must stay within ES2017, because the simulator's engine does not support newer syntax.

### Names in the code
The code was first written in Albanian, so many internal variable names still are. Comments, messages and file names are in English. New code should use English names, and renaming old ones is a welcome contribution.

## Rules
- Only contribute work that is yours, or that you have permission to share, and say where it comes from.
- Do not add files from Microsoft, Asobo, Working Title or any paid add-on.
- Contributions are published under CC BY-NC-SA 4.0.
