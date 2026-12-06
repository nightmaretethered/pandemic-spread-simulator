# Infectio: Pandemic Spread Simulator

A Python game where you pick a rare disease, click anywhere on a world map to start an outbreak, and watch it spread across the continents by land and by air.

![Simulation running](screenshot.jpg)

## Features

- **4 diseases** (Progeria, FOP, Stiff Person Syndrome, Harlequin Ichthyosis), each with its own colour, infection rate, spread distance and transmission type (`land`, `air` or `both`)
- **Pixel-accurate land detection**: the map is turned into a mask with `pygame.mask.from_threshold`, so infection only spreads over land
- **Frontier-based spread**: each infected pixel tries its four neighbours every frame, up to the disease's maximum spread distance
- **Air travel**: airborne diseases launch up to 5 planes from infected areas to random land points, drawing a fading trail and seeding new outbreaks where they land
- **Live statistics** for infected, dead and cured, with deaths and cures drawn on the map
- **Story dialogue** shown with a typewriter effect, plus hover and click animations
- **Tkinter menus**: main menu with map background, disease selection, a help window describing each disease, and settings
- Press **P** to pause

## How it's built

| Class | Role |
| --- | --- |
| `MainMenu`, `DiseaseSelection`, `HelpWindow`, `SettingsWindow` | Tkinter windows |
| `PandemicSimulator` | Pygame loop at 60 FPS: events → spread → planes → stats → dialogue → draw |

All disease settings live in one `DISEASES` dictionary, so adding a disease is one new entry.

## Run it

```bash
pip install pygame pillow
python pandemic_simulator.py
```

Keep `WorldMap.jpg` and `MainMenuWorldMap.jpg` in the same folder as the script.

## Fixes in this version

Two bugs stopped the simulation window from opening; both are fixed here:
- the map image was converted (`convert_alpha`) before a display mode existed, which pygame rejects
- the window caption used `self.disease_name`, which was never set; the disease name is now passed in

## Tech
Python · Pygame · Tkinter · Pillow
