# City Clock 3D

A living low-poly city whose plaza regulars walk into formation at the top of every minute to **spell out the time**: hours and minutes in 7-segment digits made of people, with two fountains as the colon.

**[Live Demo](https://digitalurban.org/city-clock-3d/)**: runs in the browser, nothing to install.

This is the 3D sibling of [City Clock](https://github.com/digitalurban/city-clock) (the original 2D canvas version, which is unchanged). It is rebuilt using the techniques from [Build your own World](https://github.com/bjorkgard/world):

- **One file**: `index.html`, with HTML, CSS and JS in a single file. Three.js loads from a CDN, and there is no build step.
- **Built entirely in code**, with no external models. It uses a toy-like clay look, soft shadows and one accent colour (`#E8A33D`) on warm grey.
- **A clean screen like the 2D version**: a small clock and weather chip, and everything else in a ⚙ City Options panel.

## Showcase film

![City Clock 3D showcase](media/showcase-poster.jpg)

**[Watch the showcase film](media/showcase.mp4)** (1 min 19, 1080p, with sound). It is rendered straight from the app and is mostly about the city and the time: a sweep over the town, the people walking out to spell 12:00 as the bells chime, the clock up close at street level, a wide orbit of the whole town, snow falling on the digits, and a lamplit night where the clock shows 18:30. Christmas decorations and an alarm street party make brief appearances. Music: *Model City*. See [Making the film](#making-the-film). The App Store page is at [app/](app/).

## Run it

Open `index.html` through any static server:

```bash
python3 -m http.server 8000
```

Then visit http://localhost:8000.

## The world

The city is laid out as an **organic European old town** rather than a grid. The Market Square sits at the exact centre. Streets radiate out from it: some straight to the stations and gates, some with a gentle wander. They are crossed by the curving **Cathedral Ring**, two outer boulevards and the old wall road. Every crossing becomes a junction, and every space between streets becomes an irregular **perimeter block**: a continuous street frontage of houses, with gardens or paved yards in a courtyard behind. Inside the ring the blocks are tall stuccoed town houses with shopfronts and awnings. Outside it there are brick and painted terraces. A cathedral tower rises from the largest courtyard. It has buttresses, louvred belfry openings, pinnacles, a spire, four live clock faces and a gilded weather vane that swings with the wind.

| Area | What's there |
|---|---|
| **Market Square** | At the centre of the town: 10 kiosks (Cafe Sol, The Local, Market, Bistro, Books & Co, Bean There, Night Owl, Flowers, Pizzeria, Tea Rooms) with striped awnings, outdoor tables and umbrellas, plus benches, planters and the two clock fountains |
| **The City Loop** | A double-track steam railway runs right round the town walls on a ballasted embankment with fences and trees, and stations at three of the four sides |
| **Central Station** | South of the square at the end of Station Street. It has a platform, glass canopy, and a clock tower with a live analog face |
| **Northgate and Wharf Road** | Halts with canopies, benches and name boards, at the north and east ends of the radial streets |
| **Canal** | A recessed channel through the east side of the town, with a cobbled quay, lamps, bollards and a lock. There is a bridge wherever a street crosses, at whatever angle. Narrowboats keep to their own lane, turn at the winding hole and slip under the bridges |
| **Mills and Wharfside** | Red-brick Victorian works with sawtooth roofs and chimneys that smoke during working hours line the west bank. Bonded warehouses line the east bank, with taking-in doors and hoists. Both quays are working wharves, with timber jib cranes reaching over the water and stacks of crates, barrels and sacks. A brick-terraced Wharfside lies beyond them |
| **Parks** | Ponds, paths, trees and benches |

## Life

- **The people clock**: 140 plaza regulars each own a fixed slot (5 per segment × 7 segments × 4 digits). For the first 25 seconds of each minute the lit segments' people hurry to their marks, which are highlighted with accent discs. People in unlit segments and other visitors step out of the way. Then everyone disperses.
- **Daily cycles**: 340 residents follow the real clock: sleep, commute, work, a coffee break, lunch at their favourite venue, an evening out or home. Weekends follow a different rhythm. About 4 in 10 live out of town and commute by rail, using whichever of the three stations is nearest their work.
- **Steam trains**: two passenger engines, the green *Eastgate Belle* and the crimson *City of Westbridge*, haul chocolate-and-cream coaches round the inner track. The black *Iron Duchess* pulls coal wagons, vans and a brake van round the outer one. The engines have animated coupling rods and puff smoke in time with their speed, harder when pulling away. Trains brake for each station, open their doors, let due commuters off and take waiting ones aboard, and keep a safe distance from the train ahead.
- **Traffic**: cars, taxis, vans and buses drive on the left, through junctions of any shape (three-, four- and five-way). Signals give each pair of opposite approaches its own phase, with offsets between junctions. Cars queue, don't block the box, and give way to pedestrians on the zebra crossings. Density follows rush hour.
- **Service vehicles**: police cars, ambulances and fire engines go out on calls with flashing blue beacons and a siren, and may go through red lights. Bin lorries work weekday mornings, and delivery vans pull up to drop off parcels.
- **Plaza life**: a weekend market south of the clock, a newspaper stand open 6am–1pm, a busker with a little crowd, and an ice-cream van (April–September, midday to 6pm) with a queue and its jingle. Some regulars walk dogs on leads, cyclists ride round the square, and in heavy rain people shelter under the kiosk awnings. Kiosks show a lit, stocked counter when open and a roller shutter when closed.
- **Seasonal decorations**: bunting and fairy lights for Christmas, New Year, Halloween, Bonfire Night, Valentine's Day, St Patrick's Day, Easter, May Day, the summer solstice and weekends, picked from the date or chosen in City Options.
- **Alarm party**: when the alarm goes off, a bandstand rises and the regulars gather to dance.
- **Birds**: small songbird flocks and plaza birds that hop, peck and scatter.
- **Nothing overlaps**: junction locks, exit-space checks, crossing occupancy, crowd separation and obstacle push-out.

## Interaction

- Drag to pan, right-drag to rotate, scroll or pinch to zoom.
- Click any person, car, bus, train, boat, kiosk, any station or the fountains. The camera glides to it, follows it if it moves, and a ring, label and glass panel show live stats.
- The **area switcher** flies between Plaza, Central, Canal, Wharfside, Park, West End and an Overview.
- Add `?hour=13` to the URL to preview the city at another time of day.
- **Search** finds people by name, venues, trains and boats.
- Double-click (or double-tap) holds the people clock on screen.
- **Driver's view**: pick a car, bus or train and press Drive to ride in the cab.
- **Walk the town**: explore on foot from the plaza with WASD or the arrow keys (Shift to run), or the on-screen joystick.

## City Options (⚙)

- Area switcher, search, walk mode and the people clock.
- Lighting, decorations, an optional clock banner, stats panel and city table.
- Sound (train whistle, thunder, sirens, the ice-cream van and the alarm), and sliders for traffic and people.
- Location for live weather, an alarm, and alerts.

## Weather and light

- **Live** pulls current conditions for London from [Open-Meteo](https://open-meteo.com) every 30 minutes, including temperature and wind direction (smoke and snow drift with the wind).
- Manual modes, the same ten as the 2D version: Clear, Cloudy, Drizzle, Rain, Heavy rain, Thunderstorm (lightning and thunder), Hail, Fog, Snow and Heavy snow. Snow settles on roofs and the ground and melts away afterwards.
- The sun position is computed for London's latitude and the real date and time. You get long low winter shadows, a golden hour, then night with lit windows, glowing street lamps, headlights and lit carriages. The ◐ button forces day or night.
- A gradient **sky dome** follows the sun: blue at midday, peach and gold at sunrise and sunset, deep navy with stars at night, and grey under rain. The city sits in **open countryside** with a patchwork of fields and hedgerows, copses and rolling hills. They fade into the distance in a haze tinted to match the sky.
- Fluffy low-poly clouds drift with the wind and cast soft moving shadows. There are a few on clear days, a full sky when cloudy, and dark grey ones in rain. They fade away as you zoom down below them.

## Performance

Static geometry is merged into a handful of meshes (one for all building walls, with a tiled window texture and a lit-window emissive map). People, cars, trees, lamps, signals and sleepers are instanced. All movement is time-based (units per second), so the simulation runs at the same speed on 60 Hz and 120 Hz displays. Mobile gets fewer people and cars and a smaller shadow map.

## Making the film

The showcase is rendered from the live app, frame by frame. `tools/record.mjs` drives headless Google Chrome over the DevTools protocol with a virtual clock, so every frame is perfectly smooth whatever the machine. `tools/director.js` scripts the camera moves, captions and cuts. It needs no npm packages, just Chrome and ffmpeg:

```bash
python3 -m http.server 5180          # in one terminal
node tools/record.mjs --preview      # contact sheet of stills, for checking shots
node tools/record.mjs                # renders media/showcase-video.mp4 (silent, 2x supersampled 1080p)
python3 tools/soundtrack.py music.mp3  # adds ambience, the app's sound effects and music -> media/showcase.mp4
```

