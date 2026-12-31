# FOSS Wings Boeing 747-400 for Microsoft Flight Simulator 2024

A free Boeing 747-400 for MSFS 2024, in passenger and freighter versions, with a working cockpit, an EFB tablet, animated doors, GSX profiles and a full passenger cabin.

**Status: work in progress, and we are looking for contributors.** See [Help wanted](#help-wanted).

![Cargolux 747-400F with nose and side cargo doors open](docs/sim/cargo_doors.jpg)

## Download
Get the aircraft from the [Releases page](https://github.com/ge9x0/fosswings-747-400/releases/latest).

1. Download `fosswings-747-400-v0.1.2.zip`.
2. Extract the folder `fosswings-aircraft-b744` into your MSFS 2024 `Community` folder.
3. Restart the simulator and look for **Boeing 747-400**, by FOSS Wings.

You need about 4 GB of free disk space. The avionics use the Working Title 747-8 instruments, so the simulator's own 747-8 must be installed.

See what is new in the [changelog](CHANGELOG.md).

## Paint kit
Make your own livery in Blender, Krita or GIMP with the [747-400 paint kit](https://github.com/ge9x0/fosswings-747-400/releases/tag/paint-kit-v1).

## Features
- 747-400 passenger version in KLM, Qantas, Lufthansa, Air France, Japan Airlines and two United liveries, and the 747-400F in Cargolux, UPS, Nippon Cargo and JAL Cargo liveries, with nose and side cargo doors
- CF6-80C2B1F engine data and N1 limits, with our own flight model
- PFD, ND, EICAS and FMC adapted to the -400, with VNAV, LNAV, engine-out and RTA functions
- Electrical, hydraulic, fuel, bleed air, pressurisation, fire and ignition logic behind the cockpit switches
- Working audio and radio panels, transponder, clocks and standby flight display
- EFB tablet: SimBrief import, performance, loading, ground services, doors, checklists, map, failures, and eight aircraft states from cold and dark to ready for takeoff
- Passenger cabin with 378 seats, 4096 px textures, baked lighting and detailed doors, windows and galleys
- GSX profiles for both versions

## Pictures
Taken in Microsoft Flight Simulator 2024, except the cabin, seat and livery pictures, which are renders.

| | |
| --- | --- |
| ![Cockpit at night](docs/sim/cockpit.jpg) | ![Overhead panel](docs/sim/overhead.jpg) |
| ![Cargolux 747-400F, front](docs/sim/cargolux_front.jpg) | ![Cargolux 747-400F, rear](docs/sim/cargolux_rear.jpg) |

![Economy cabin](docs/cabin/economy.jpg)

![Flight deck seats](docs/cabin/cockpit_seats.jpg)

![Lufthansa, Air France and Japan Airlines liveries](docs/cabin/new_liveries.jpg)

## Known limits
- Many systems have been tested by script but not yet confirmed in the simulator. Please report what you find.
- Takeoff speeds and the engine thrust model are our own estimates, not Boeing data.
- Not for real flight.

## Help wanted
You do not need to be an expert, and testing helps as much as code. We are looking for:

| Area | What is needed |
| --- | --- |
| Testing | Fly it, then report what works and what does not, with screenshots |
| 747 knowledge | Pilots and engineers to check systems, FMC behaviour and procedures |
| Flight model | Pitch, thrust, fuel burn, flare and ground handling |
| 3D and textures | Cockpit and exterior detail, cabin, levels of detail, performance |
| Sound | Original recordings and a Wwise sound package |
| JavaScript | EICAS pages, FMC pages, tablet |
| Liveries | New airlines for both versions |

Open an [issue](https://github.com/ge9x0/fosswings-747-400/issues) and say what you would like to do. Please share only work that is yours or that you have permission to share.

## Contact
- Discord: **aviosim**
- GitHub: open an [issue](https://github.com/ge9x0/fosswings-747-400/issues)

## What is in this repository
`project/` holds the aircraft files: flight model, engines, systems, cameras, cockpit behaviours, panels, FMC additions and tablet.

The complete aircraft, with models, textures and sounds, is on the [Releases page](https://github.com/ge9x0/fosswings-747-400/releases/latest). Contributors can also download `fosswings-747-400-source-assets.zip` there and extract it over the repository folder.

## Licence and credits
CC BY-NC-SA 4.0, non-commercial. All credits are in [LICENSE-CREDITS.txt](LICENSE-CREDITS.txt). The avionics are the simulator's own Working Title 747-8 instruments, used by reference. None of their files are included.

## If you are an author
If you made any part of this work and want it removed, open an issue or write to **aviosim** on Discord. We will remove your part, or delete the whole repository.

This project is not affiliated with Boeing, Microsoft, Asobo, Working Title or any airline.
