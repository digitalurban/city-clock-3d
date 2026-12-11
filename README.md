# City Clock 3D

A living low-poly city whose plaza regulars walk into formation at the top of every minute to **spell out the time**: hours and minutes in 7-segment digits made of people, with two fountains as the colon.

This is the 3D sibling of [City Clock](https://github.com/digitalurban/city-clock) (the original 2D canvas version, which is unchanged). It is rebuilt using the techniques from [Build your own World](https://github.com/bjorkgard/world):

- **One file**: `index.html`, with HTML, CSS and JS in a single file. Three.js loads from a CDN, and there is no build step.
- **Built entirely in code**, with no external models. It uses a toy-like clay look, soft shadows and one accent colour (`#E8A33D`) on warm grey.
- **Strategy-game dashboard**: frosted-glass panels, KPI cards, a detail panel, a process tracker and a tabbed table.

## Run it

Open `index.html` through any static server:

```bash
python3 -m http.server 8000
```

Then visit http://localhost:8000.

## The world

| Area | What's there |
|---|---|
| **Plaza** | 10 kiosks (Cafe Sol, The Local, Market, Bistro, Books & Co, Bean There, Night Owl, Flowers, Pizzeria, Tea Rooms) with striped awnings, outdoor tables and umbrellas, plus benches, planters and the two clock fountains |
| **Central Station** | Platform, glass canopy, clock tower with a live analog face, and tunnel portals at both ends of the line |
| **Canal** | A recessed channel with towpath, bollards, a lock and a bridge at every street. Narrowboats keep to their own lane, turn at the winding hole and slip under the bridges |
| **Mills** | Red-brick Victorian works with sawtooth roofs and chimneys that smoke during working hours |
| **Old Town** | Terraced streets with gable roofs, back gardens and chimneys |
| **Parks** | Ponds, paths, trees and benches |

## Life

- **The people clock**: 140 plaza regulars each own a fixed slot (5 per segment × 7 segments × 4 digits). For the first 25 seconds of each minute the lit segments' people hurry to their marks, which are highlighted with accent discs. People in unlit segments and other visitors step out of the way. Then everyone disperses.
- **Daily cycles**: 210 residents follow the real clock: sleep, commute, work, a coffee break, lunch at their favourite venue, an evening out or home. Weekends follow a different rhythm. About 4 in 10 live out of town and commute by rail.
- **Trains**: passenger services alternate east and west, brake into Platform 1, open their doors, let due commuters off and take waiting ones aboard. A container freight passes through on the far track.
- **Traffic**: cars, taxis, vans and buses drive on the left, with signalled junctions and green-wave offsets. They queue, don't block the box, and give way to pedestrians on the zebra crossings. Density follows rush hour.
- **Nothing overlaps**: junction locks, exit-space checks, crossing occupancy, crowd separation and obstacle push-out.

## Interaction

- Drag to pan, right-drag to rotate, scroll or pinch to zoom.
- Click any person, car, bus, train, boat, kiosk, the station or the fountains. The camera glides to it, follows it if it moves, and a ring, label and glass panel show live stats.
- The **area switcher** flies between Plaza, Station, Canal, Park, Old Town and an Overview.
- **Search** finds people by name, venues, trains and boats.
- **Show now** (or double-click) holds the people clock on screen.

## Dashboard

- **Top bar**: logo, search, area switcher, weather menu, live clock, alerts, day/night toggle and user.
- **KPI cards**: People out, Vehicles moving, Coffees today.
- **Tracker**: a daily-cycle tracker (Sleep → Commute → Work → Lunch → Evening → Home). It switches to a journey tracker for trains and a clock-cycle tracker for plaza regulars.
- **Tabbed table**: People, Venues and Transport.

## Weather and light

- **Live** pulls current conditions for London from [Open-Meteo](https://open-meteo.com) every 30 minutes, including temperature and wind direction (smoke and snow drift with the wind).
- Manual modes: **Clear**, **Rain** (wet dark roads, umbrellas, slower traffic), **Fog** (visibility closes in) and **Snow**.
- The sun position is computed for London's latitude and the real date and time. You get long low winter shadows, a golden hour, then night with lit windows, glowing street lamps, headlights and lit carriages. The ◐ button forces day or night.
- Drifting clouds cast soft shadows across the city on clear days.

## Performance

Static geometry is merged into a handful of meshes (one for all building walls, with a tiled window texture and a lit-window emissive map). People, cars, trees, lamps, signals and sleepers are instanced. All movement is time-based (units per second), so the simulation runs at the same speed on 60 Hz and 120 Hz displays. Mobile gets fewer people and cars and a smaller shadow map.
