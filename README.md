# City Clock 3D

A living low-poly city whose plaza regulars walk into formation at the top of every minute to **spell out the time**: hours and minutes in 7-segment digits made of people, with two fountains as the colon.

**[Live Demo](https://digitalurban.org/city-clock-3d/)**: runs in the browser, nothing to install.

This is the 3D sibling of [City Clock](https://github.com/digitalurban/city-clock) (the original 2D canvas version, which is unchanged). It is rebuilt using the techniques from [Build your own World](https://github.com/bjorkgard/world):

- **One file**: `index.html`, with HTML, CSS and JS in a single file (using Three.js and [`@dgreenheck/ez-tree`](https://github.com/dgreenheck/ez-tree), MIT license in `vendor/ez-tree/LICENSE`), and no build step.
- **Built entirely in code**, with no external models. It uses a toy-like clay look, soft shadows and one accent colour (`#E8A33D`) on warm grey.
- **A clean screen like the 2D version**: a small clock and weather chip, and everything else in a ⚙ City Options panel.

## Version 2

![The city from the south, with Central Station in front and the bay beyond](media/v2-city.jpg)

The city now has a coast, a countryside, a main line, and places you can go inside. The full list, build by build, is in [app/WHATS_NEW_2.0.md](app/WHATS_NEW_2.0.md).

| | |
|---|---|
| ![Central Station with the express at platform 2](media/v2-central.jpg) | ![A yacht running before the wind under a striped spinnaker](media/v2-yacht.jpg) |
| **Central Station**: a glass roof, a footbridge and an express to catch | **Yachts** that trim their sails to the live wind |
| ![The Drove Belle at the island](media/v2-ferry.jpg) | ![The Tern Inn lit up at night](media/v2-tern-inn.jpg) |
| **The ferry to Tern Holm** | **The Tern Inn**, on the island |
| ![Inside the clockmaker's shop](media/v2-clockmaker.jpg) | ![The view from the lighthouse gallery](media/v2-gallery.jpg) |
| **Go inside**: every clock at Tempus & Daughter is right | **Climb the lighthouse** and step out on to the gallery |
| ![A fishing boat hauling a net](media/v2-fishing.jpg) | ![Harbour lights reflected in the water](media/v2-harbour-night.jpg) |
| **Fishing boats** that go out on the tide and haul their nets | **The harbour at night**, each lamp mirrored in the water |
| ![Drove Mill in the evening sun](media/v2-mill.jpg) | ![Riding on the top deck of a bus](media/v2-top-deck.jpg) |
| **Drove Mill**, turning to the live wind | **The top deck** of a bus |
| ![A storm breaking on the island](media/v2-storm.jpg) | ![Starlings over the pier at dusk](media/v2-starlings.jpg) |
| **Seas** that follow the forecast | **Starlings** over the pier on winter afternoons |

### New Coastal & Civic Landmarks

![Eastgate Deep-Water Port with sculpted cargo ship, escort tugboat, open-lattice gantry crane, Customs House, Gatehouse and freight lorry](media/v2-eastgate-port.jpg)

| | |
|---|---|
| ![Seaside Art Deco Lido at night with festoon lights and Crittall windows](media/v2-seaside-lido.jpg) | ![Victorian Water Tower and Steam Pump House beside the Canal and southern railway](media/v2-water-tower.jpg) |
| **Seaside Art Deco Lido**: 1936 saltwater pool with lap swimmers, diving tower, Crittall windows and night festoons | **Victorian Water Tower & Pump House**: 1889 octagonal brick tower beside the Canal with wrought-iron gallery, caged ladder, standpipe, water-level gauge, coal bunker and perimeter wall |
| ![Westgate Martello Tower on its stone coastal glacis](media/v2-martello-tower.jpg) | ![Harbour Boatyard and Chandlery with sculpted wooden fishing trawler on the slipway](media/v2-boatyard.jpg) |
| **Westgate Martello Tower**: 1808 Napoleonic brick gun tower with roof pivot cannon | **Harbour Boatyard & Chandlery**: timber boatbuilder's shed, tidal slipway and sculpted wooden coastal fishing trawler on keel chocks |
| ![Carnegie Public Library on Northgate Street with bronze civic statue and Reading Garden](media/v2-library.jpg) | ![Carnegie Public Library glowing 3D Reading Room interior and Statue Garden at dusk](media/v2-library-dusk.jpg) |
| **Carnegie Public Library & Statue Garden**: 1904 Edwardian library on Northgate Street with patinated bronze civic statue, flowerbeds, benches and native `FOLK` readers | **3D Reading Room at Dusk**: Open mullioned windows looking straight into the 2-tier oak Reading Room, bookcases and glowing green banker's lamps |
| ![Seafront Promenade Gardens, Crown Green Bowls and 9-Hole Crazy Golf](media/v2-crazy-golf.jpg) | ![Eastgate Deep-Water Port](media/v2-eastgate-port.jpg) |
| **Seafront Gardens & Crazy Golf**: 9 handcrafted seaside holes (windmill, lighthouse, loop, rowing boat, pier pavilion, castle, beach huts & Market Square clock arch), catenary festoons, Crown Green Bowls Club and native `FOLK` players | **Eastgate Deep-Water Port**: Dredged granite quay, open-lattice gantry crane, Customs House, coastal coasters, escort tugboat and animated freight lorries |

These were taken with **High quality** on (the Mac only): City Options, High quality mode, or `?hq=1` in the address. It adds shafts of light, shadows that soften with distance, leaves that glow against the sun and layered cloud. It is off to begin with because it asks more of the device.

### Showcase film

The Version 2 film is on its way to YouTube, and the link will go here. The film of the first version is [media/showcase.mp4](media/showcase.mp4) (1 min 19, with sound). See [Making the film](#making-the-film). The App Store page is at [app/](app/).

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
| **Central Station** | South of the square at the end of Station Street. Two platforms under an iron and glass train shed, joined by a footbridge, with a waiting room, departure boards that show the real next trains, and a clock tower with a live analog face |
| **The main line** | Past Central on its south side and away through tunnels in the hills at each end. The *Marsh Harrier* express calls at platform 2, and the *Black Shuck* runs through with goods |
| **Northgate and Wharf Road** | Smaller stations with iron and glass canopies, clocks, posters and name boards, at the north and east ends of the radial streets |
| **Canal** | A recessed channel through the east side of the town, with a cobbled quay, lamps, bollards and a lock. There is a bridge wherever a street crosses, at whatever angle. Narrowboats keep to their own lane, turn at the winding hole and slip under the bridges |
| **Mills and Wharfside** | Red-brick Victorian works with sawtooth roofs and chimneys that smoke during working hours line the west bank. Bonded warehouses line the east bank, with taking-in doors and hoists. Both quays are working wharves, with timber jib cranes reaching over the water and stacks of crates, barrels and sacks. A brick-terraced Wharfside lies beyond them |
| **Drove Mill** | A brick tower mill between the river and the cornfields north of the town, at the end of Mill Drove. The cap turns to face the live wind, and the sails speed up with it, stand still in a calm and are held in a gale. It grinds corn into flour, and two lorries take it over a gated level crossing and through the streets to the **Windmill Bakery** by the square |
| **Station Farm** | 26 hedged fields ring the town, worked from a farmstead south of Central Station. Wheat, barley, oilseed rape, sugar beet, potatoes, lavender and hay follow the real month: rape flowers in April and May, lavender in July, wheat is combined in August, beet is lifted from October to January. Tractors and combines work up and down the rows and leave the ground changed behind them, with gulls after the plough. Farm hands, a shepherd and dog, sheep, spring lambs and summer cows. Heavy rain, snow and darkness stop the work, and harvest runs on into the evening. City Options has a Season menu, and `?month=8` previews a month |
| **Shops** | **Green & Sons**, a greengrocer whose stall follows the month and is topped up by the farm van. **Tempus & Daughter**, a clockmaker with 14 clocks in the window that all tell the right time, and a cuckoo on the hour. **Ringway Brewery**, which turns farm barley into beer and sends it to The Local on a horse-drawn dray |
| **School** | A Victorian board school with a playground. On weekdays children walk in along the pavements from 8:18, with a lollipop person holding the traffic, play until the bell at 8:50 and at break and lunch, and go home at 15:15 |
| **Windows** | Every pane looks into a small furnished room worked out in the shader (interior mapping), lit by daylight or its own lamp, with the sky, street and sun reflected in the glass. Ground-floor shops have shelves and counters |
| **Kiosks** | The ten kiosks on the square and the news stand are hollow, with modelled interiors for each trade, side windows you can see through, and two staff who serve and fetch from the shelves |
| **People indoors** | Anyone at home or at work takes a room of that very building, in their own clothes, and the light goes out when they go to bed. Follow someone and the camera finds them in their room. Shops have staff and customers, the school has its classes and the fire station its watch |
| **Allotments** | 15 plots by the railway with sheds, greenhouses and a scarecrow. Twelve crops come and go through the gardening year, and more gardeners turn up at weekends. They walk out from town over the level crossing and along Farm Lane, and shelter in the sheds when it rains |
| **The coast** | North of the farm fields, reached straight from Northgate Street along the lamp- and tree-lined **Pier Walk** avenue: a sandy bay with a harbour, blinking red/green channel markers, 26 beach huts, a festoon-lit pier with animated waterline piling foam and striped cliffs (a nod to Hunstanton). Bathers come out of the huts when it is warm and dry, walkers stroll along the front and out on the pier, and five seals lie on the bar at low water |
| **The tide** | Its size as well as its times come from the marine forecast for the nearest sea. With a range like Hunstanton's the sea goes out over wide flats, past the end of the pier at low water, and comes up nearly to the beach huts at high. A dredged channel keeps the harbour open. The Mediterranean hardly moves. With no forecast it uses 5 m |
| **Surfaces** | Brick, painted brick, stucco, cut stone, weatherboard, planks, decking, corrugated iron, gravel yards, countryside meadows and roof tiles all have relief worked out in the shader (`SURFACE` and `RELIEF` in index.html), which fades out with distance. Mark a new piece with `tag('brick', box(...))` |
| **House fronts** | Walls are cut to whole floors and whole windows (`wholeBays`, `bldBox`). Sills, frames, glazing bars, shutters, flower boxes, cornices, corner stones and ridge tiles are instanced boxes in map squares (`JOIN`), drawn only near the camera, with a shorter reach on a phone. A wall mostly hidden by the house next door is left blank |
| **Air and light** | `overF`, `gloomF`, `wxDimF` and `lampF` smooth weather transitions over ~3 seconds with cached startup weather (`cc3d-last-wx`), pre-warmed linear HDR `PMREM` sky+ground reflections (zero double-compile pop on launch), batched GPU texture uploads, cached `GTAOPass` visibility filtering, directional sunrise/sunset sky (Belt of Venus), sunset-lit clouds, world-space streetlamp & shopfront lightmap (`uLampMap`), Fresnel-faded volumetric lamp mist, warm fountain uplights, stretched wet-street reflections, and full-res wall-base grounding AO. On macOS, the native wrapper pauses WebGL automatically when minimized or occluded and exposes **City** menu shortcuts (`⌘⇧P` Photo Mode, `⌘⇧T` Tour, `⌘⇧H` High Quality, `⌘R` Reload) |
| **Trees** | The branches come from `ez-tree`; the crowns are built in `mkCrown`: solid clumps wrapped in cards of leaves, about 800 triangles a tree. Only the clumps cast a shadow |
| **The bells** | `bellSamples` works out each bell from its partials, and `ringBells` plays the Westminster Quarters and the hour. `cityChime(3)` in the console rings three o'clock |
| **Drove Head** | The lighthouse and the keeper's cottage have rooms behind their windows, a lens in the lantern and a walled garden. The grass, cliff, brick, flint and gravel have real relief, worked out in the shader with no picture files |
| **Tide times** | The next high and low water sit in the top bar (on a phone, on a line under the time). Tap them, or use City Options or the weather menu, for a card with the day's curve, the next four tides and the best time for rock pools. Turn the bar's line off under Alarm & sound. Places with no sea within about 110 km show none |
| **Rock Pools** | Under the cliffs below the light: 24 pools with starfish and anemones. The sea covers them, and a big low tide lays them bare. People come along the beach with nets and leave when the tide turns |
| **The sea** | Three wave trains carry the shape, driven by the live wave height and wind. The rest is light: ripples at three scales, sky at a low angle, light through the backs of the crests, sun and moon glitter paths, dual-layer caustics over submerged sand-ripple ridges, sandbars and kelp/pebble mottling in the shallows, foam that breaks into lace, and glossy wet sand where the last wave reached |
| **Clear water** | The sea is drawn over the real sand and lets it show, less with every bit of depth (`seaA`), so the tide decides how much you see. Surf, dull skies and a low angle close it over. The bed is tinted by the water above it, and stones and weed are worked out where the bent line of sight reaches |
| **Fish** | Five small shoals (`SHOALS`) over the sand and in the harbour. They keep to the depth they like as the tide moves, and dart from boats |
| **True reflections** | `REFL`: with High quality on, on a computer, the coast, river and canal are drawn a second time in a mirror and bent by the ripples. It turns itself off if the frame rate falls. `?refl=0` leaves it out |
| **Sea rescue** | The Lifeboat Station and the *Samphire*, and the coastguard helicopter at the heliport. `cityClock.rescueCall('yacht')` or `rescueCall('dinghy')` sets off a call |
| **Drove Road and the No. 3** | From the town over a level crossing to Little Drove (`HOPRD`, `CROSS3`). The bus `HOP` runs from 06:30 to 22:30 between Market Square and the green, and waits for trains |
| **Rule of the road** | `seaRoom` keeps boats apart: the lower rank eases off, both steer round, and none stops at sea |
| **City Heliport** | `AIRF`, with three helicopters from one `makeHeli`: `HELI` (coastguard), `NEWSH` (films `newsStory()`) and `TOURH` (tours) |
| **Trees** | `treeDay()` and `leafy()` give each tree its own date to turn, drop and leaf; bare ones swap to `TREESETS[].bare` |
| **Front seats** | `CAB`: detailed insides for `heli`, `car`, `bus` and `loco`, built round the eye when first used, with canvas dials (`updateCab`) |
| **Front doors** | `DOPEN`: homes and shops open their door for whoever goes in or out, and `offWall` keeps walkers off the walls |
| **The real sky** | 3,833 stars from a catalogue, the planets, and the moon's position and phase, all worked out for the city's place and time (`ASTRO`, `STARS`). Aurora follows NOAA's Kp forecast, meteor showers their real dates and radiants, and rainbows the sun (`SKYSHOW`) |
| **Balloons** | Four balloons on calm, dry mornings and evenings, and the *Skylark* on Balloon Meadow to ride in |
| **Little Drove** | A village up the river with an inn, a round-towered flint church and a drainage mill |
| **Drove Head Light** | The lighthouse on the headland. It lights at dusk and in fog, when it also sounds its horn. Its single hero optical beam sweeps round once every thirty seconds with a real sweeping `SpotLight` across the cottage, cliffs and sea, and the lantern glows warmly between flashes before flaring bright white-gold as the beam faces you |
| **River Drove** | A tidal river that comes in from the west, bends past Drove Mill and reaches the sea beside the harbour. Its flow reverses with the live tide — flooding inland with clearer seawater on a rising tide, pausing at slack water, and ebbing seaward on a falling tide — with sky reflections, shallow caustics, bank foam and depth absorption. Heavy rain turns it brown and fast. Swans, a heron and wading birds live along it, and walkers follow the bank to a footbridge |
| **Mill Quay** | Three fishing boats, Boy Jack, Silver Darling and Mary Ann. They come and go when there is water enough, sit on the mud when there isn't, and wait in the channel if they are late for the tide. Three hands carry the catch ashore |
| **The Harbour** | Six yachts and three fishing boats, with crews, rigging and gear. The sails swing with the live wind (`trimSails`), and the fishing boats haul nets and carry lights after dark (`workBoat`). The fishing boats leave before dawn and are home by early afternoon. All of them sail back in when the sea gets up |
| **The Regal** | The cinema, facing the park. A new film every Friday, shows at 17:30 and 20:15 and a weekend matinée at 14:30, with a queue that walks in from around the town |
| **Football** | Saturdays from September to April, 14:00, on the cricket ground: eleven a side, two halves of 45 real minutes. The result is fixed by the date, so it is right whenever you look. Frozen or flooded pitches call it off |
| **Anglers** | Up to six along the canal quays, in daylight. They lift their rods when a boat passes |
| **The City Chronicle** | A daily paper, out at 06:00, read from the news stand or City Options. Stories come from the city's own weather, records, sport, fire calls and seasons, with a photograph taken in the city |
| **Farm Shop and Duck Pond** | A shop on the edge of the gravel farmyard selling what the farm grows, and a sky-reflective pond with duck wake ripples and a swaying weeping willow on the tufted wildflower green where people walk out along Farm Lane to feed the ducks. The ducks sleep on the bank at night |
| **Cricket Ground** | On Sundays from May to September, 13:00 to 18:30, two village sides play 20 overs each with tea between the innings. Every ball is played out and the scoreboard keeps the real score. Rain stops it. The Event menu starts a match at any time |
| **Weather Station** | Stevenson screen, rain gauge, turning cups, vane and windsock, all following the live wind |
| **Post Office and Fire Station** | The mail van fetches mailbags off the train at Central Station, the postman starts his round here, and the queue is longest in December. The fire engine waits in its bay, turns out to chimney fires and cats up trees, and backs in again afterwards (`cityFire()` rings the bell) |
| **Seasonal events** | Maypole dancing in early May, a summer fête on summer weekends, a ploughing match on October weekends, and carols round the tree from 10 to 24 December, from 16:00. City Options has an Event menu to see any of them at once |
| **Parks** | Ponds, paths, trees and benches |

## Life

- **The people clock**: 140 plaza regulars each own a fixed slot (5 per segment × 7 segments × 4 digits). For the first 25 seconds of each minute the lit segments' people hurry to their marks, which are highlighted with accent discs. People in unlit segments and other visitors step out of the way. Then everyone disperses.
- **Daily cycles**: up to 420 residents follow the real clock: sleep, commute, work, daytime neighbourhood errands, a coffee break, lunch at their favourite venue, park visits, or an evening out. People lean gently into their stride, sit properly on café chairs and park benches with coffee cups, carry role props (briefcases, backpacks, shopping totes), and switch to woolly beanies on cold or snowy days. Several residents walk tiny bounding dogs through the parks and streets.
- **Steam trains**: two passenger engines, the green *Eastgate Belle* and the crimson *City of Westbridge*, haul chocolate-and-cream coaches round the inner track. The black *Iron Duchess* pulls coal wagons, vans and a brake van round the outer one. The engines have animated coupling rods and puff smoke in time with their speed, harder when pulling away. Trains brake for each station, open their doors, let due commuters off and take waiting ones aboard, and keep a safe distance from the train ahead.
- **Traffic**: cars, taxis, vans and buses drive on the left, through junctions of any shape (three-, four- and five-way). Signals give each pair of opposite approaches its own phase, with offsets between junctions. Cars queue, don't block the box, and give way to pedestrians on the zebra crossings. Density follows rush hour.
- **Service vehicles**: police cars, ambulances and fire engines go out on calls with flashing blue beacons and a siren, and may go through red lights. Bin lorries work weekday mornings, and delivery vans pull up to drop off parcels.
- **Time-of-day routines & rooftop life**: a dawn milk float makes rounds from 5–7:30am, a morning postman walks door-to-door from 7:30–11:30am, and candlelit tables glow outside Bistro, Night Owl and The Local after dusk. Flat-roofed townhouses feature rooftop terraces with evening string lights, terracotta-potted chimneys release smoke wisps on cold/snowy days and nights, and courtyard washing lines flutter in the live wind direction.
- **Working canal & wharfside**: wharfside jib cranes slowly swing and hoist crates over the quays, and a central twin-leaf bascule lift bridge lowers striped barriers and flashes red beacons to hold traffic while narrowboats pass beneath. Narrowboats emit wood-stove smoke on chilly mornings/evenings and light bow, port and starboard navigation lanterns after dark, while white swans glide along the basin by day.
- **Living nighttime windows & landmarks**: individual rooms switch on as residents arrive home, dim room-by-room between 10pm and 1am as the city goes to sleep (with occasional flickering blue-white TV windows), and wake back up at dawn; offices empty out after work. Central Station and the Cathedral feature backlit clock faces and a glowing stained-glass rose window after dark, while moving cars, buses and locomotives cast soft headlight beams onto the tarmac and rails.
- **Hourly chimes, wildlife & seasons**: on the hour, golden acoustic rings expand from the cathedral belfry with a soft chime and startle the plaza pigeons into a circling flock overhead. Sculpted English Oaks, Limes, ornamental cypresses and the Duck Pond Weeping Willow sway gently in the live wind, catch backlit golden-hour sun translucency, and shift by real calendar month (spring cherry blossoms, summer greens, autumn amber/russet, winter evergreens). Raindrops ripple across the plaza, roads, canal and fountains while water runs off building and kiosk eaves, locomotive steam puffs catch warm firebox glow at night, miniature snowmen appear in the parks when it snows, swifts wheel around the cathedral spire at twilight, and warm-night moths and park fireflies appear on mild dry evenings.
- **Dynamic market & plaza life**: a weekend market south of the clock, a newspaper stand open 6am–1pm, a busker with a little crowd, and an ice-cream van (April–September, midday to 6pm) with a queue and its jingle. Produce crates outside the Market kiosk and veg stall visibly deplete as daily veg stock drops. Cyclists ride round the square, and in heavy rain people shelter under the kiosk awnings. Kiosks show a lit, stocked counter when open and a roller shutter when closed.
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
- **Go inside**: open the card of The Local, Books & Co, Tempus & Daughter, the pier, the Tern Inn or the lighthouse and press Go inside. At a station, press Walk from here.
- Double-click (or double-tap) holds the people clock on screen.
- **Driver's view**: pick a car, bus or train and press Drive to ride in the cab.
- **Explore on foot**: board and get off the ferry, buses and trains, go inside The Local, Books & Co, Tempus & Daughter, the Pier Tea Room and The Tern Inn, climb Drove Head Light to its gallery, and walk the town from Market Square at natural pedestrian eye height (`1.05 m`) with WASD or the arrow keys (Shift to run), or the on-screen joystick — head north up Northgate Street and along **Pier Walk** to stroll straight onto The Pier, the beach and up to Drove Head Light.

## City Options (⚙)

- Area switcher, search, walk mode, **Auto-tour camera** (up to 21 stops, one a minute, by water, town and country in turn; it skips places that are dark or shut, and returns to the square for every clock), **Wallpaper mode (`H`)** (hides all HUD elements for a clean full-screen display) and the people clock.
- **Preview time** 24-hour scrub slider (with one-tap **Live** reset), lighting toggle, decorations, **Visual polish** (live toggle for high-detail sandstone paving, mineral tarmac with rain puddles, facade bump relief, animated water ripples, contact shadows and filmic contrast), **Footfall trails** (live glowing pedestrian desire-line heatmap), ambient occlusion, model village blur, and optional clock banner, stats panel and city table.
- Sound (train whistle, thunder, sirens, the ice-cream van, hourly cathedral chimes and the alarm), placed in the city so each gets louder and moves across as you approach, and sliders for traffic and people.
- Location sets the city's local time, live weather and daylight. The place it is set to, with its country, coordinates and local time, is shown under the box. With no location set the clock keeps your device's time.
- An alarm, which always rings on your device's own time, and alerts. City Options shows a green "Set for" with how long until it rings. On the Mac the app also watches the time itself, so it comes to the front and rings even when its window is covered, minimised or closed, and up to ten minutes late if the Mac was asleep. With the app closed, iOS 26 rings it as a system alarm; the Mac and earlier iOS send a notification every 30 seconds for four minutes, until you stop or snooze it.

## Screen saver mode (Mac app)

The Mac app has a **Screen Saver** menu. Set it to start after 5, 10 or 20 idle minutes, or choose Start Now (⇧⌘S). The city fills the main screen with the auto-tour running and returns to the square whenever the people form the time; other screens go black. Any key, click or movement ends it. It runs at 30 frames a second, stays silent apart from the alarm, holds off while another app keeps the display awake (a film or a call), and lets the display sleep after a while. It is off by default, needs the app to be running, and does not lock the Mac. The page behind it is `index.html?saver=1`.

## Weather and light

- **Live** pulls current conditions for London, or the place you set, from [Open-Meteo](https://open-meteo.com) every 15 minutes, including temperature and wind direction (smoke and snow drift with the wind).
- **Your own weather station**: enter a [Weather Underground](https://www.wunderground.com) station ID and your own API key in City Options. The station then supplies temperature, wind, gusts, pressure, humidity, sun and rain (about every 5 minutes), and sets the city's location. Clouds and sky, and snow, still come from Open-Meteo, because a station can't see them. If the station goes quiet for over an hour, or you set a place more than 40 km away, Open-Meteo takes over. The key is kept only on the device.
- **Buses** (Build 65): `BUS_LINES` has two circular lines of eight stops, run both ways round to a timetable (`BUS_ROUND`). `riders` walk to a stop, queue, board, sit where you can see them and walk home. `busCard` gives the departures.
- **Grass** (Build 65): `mapGrass` photographs the district from straight above at load for the colour and height of every patch of grass; the blades, flowers and crop tops in `plantGrass` read that map in the vertex shader and follow the view, so the cost does not grow with the area. `leafHedges` lays leaves over the hedges.
- **Vehicles** (Build 66): `VEH` holds one shape per kind, drawn as instances. `aPaint` marks which parts take the paint, the driver's coat and so on.
- **Crops** (Build 66): `sowPlants` makes a plant for every stage in `STAGE`; `updatePlants` sets them out round the view, and the simple blocks in `cropIM` clear away there.
- **Ferry** (Build 66): `updateFerry` places her from the clock alone, along `FERRY.legs`, so the timetable is exact. `ferryFloats` and `ferryWeather` decide whether she sails; `ferryTimes` looks ahead for the next sailing.
- **Island** (Build 67): `ISLE.at(x, z)` gives the height of Tern Holm anywhere; `updateIsle` runs the surf line, terns and seals; `clearIsle` keeps other boats off it.
- **Lamps on the water** (Build 77): `updateGlints` picks the nearest lamps and `lampGlints` works out, for each point of the sea, where its reflection lies.
- **Rooms** (Build 75): `roomKit` builds each interior far below the town with its light painted into the colours, so it costs almost nothing. `whatHere` decides what the Explore button offers.
- **High quality** (Build 75): `HQ` in `index.html`. Shadows blur by the distance to whatever casts them, and the haze pass walks along each line of sight to add up the sunlit air.
- **Park planting** (Build 69): `PARKPLANT` sets out shrubs, pines and pond plants clear of paths, seats and the playground; `parkWild` says where the grass is left long.
- **The sea** follows the real one. Waves, their direction, the tide and the water temperature come from Open-Meteo's [marine forecast](https://open-meteo.com/en/docs/marine-weather-api) for the nearest sea within about 110 km, and the local wind (from your station, if connected) adds its own chop. Elsewhere the wind alone makes the waves and the moon the tide. It is a forecast on a coarse grid: not for navigation.
- **Weather that leaves a mark**: the last seven and thirty days of rain set the level of the canal and pond, parch the lawns or leave pools on the green. Hard frost whitens grass and roofs, and streets stay wet for a few hours after rain. City Options can switch it off or show high water, drought or frost at any time.
- **Records**: hottest, coldest, wettest and windiest days, starting from the last month and kept on the device. A flag flies on the weather station for a day after a new one.
- **Widgets** (iPhone, iPad and Mac): the weather over the bay, in three sizes and on the Lock Screen. They update about every half hour, so they show the time of the reading rather than a clock.
- **Weather instruments** (tap the wind in the top bar, or City Options): compass, barometer, thermometer, rain gauge, humidity, sun and charts of the day. They work with or without a station.
- **People show the temperature**: every minute, every 5 minutes, or when asked, the crowd spells the temperature instead of the time.
- **Birds and wildlife**: `WILD` in `index.html`. Each kind is one instanced mesh whose wings are hinged in the vertex shader; the winter murmuration runs entirely on the GPU and its timing follows the height of the sun. `updateWild` moves everything.
- Manual modes, the same ten as the 2D version: Clear, Cloudy, Drizzle, Rain, Heavy rain, Thunderstorm (lightning and thunder), Hail, Fog, Snow and Heavy snow. Snow settles on roofs and the ground and melts away afterwards.
- The sun position is computed for London's latitude and the real date and time. You get long low winter shadows, a golden hour, then night with lit windows, glowing street lamps, headlights and lit carriages. The ◐ button forces day or night.
- A gradient **sky dome** follows the sun: blue at midday, peach and gold at sunrise and sunset, deep navy with stars at night, and grey under rain. The city sits in **open countryside** with a patchwork of fields and hedgerows, copses and rolling hills. They fade into the distance in a haze tinted to match the sky.
- Fluffy low-poly clouds drift with the wind and cast soft moving shadows. There are a few on clear days, a full sky when cloudy, and dark grey ones in rain. They fade away as you zoom down below them.

### Weather-linked smoke & steam (`smokeWx`)

Every smoke and steam emitter across the world — steam locomotives (including *No. 47 "Fenland"* on the Westgate Steam Shed turntable), town factories, house & kiosk chimneys, canal narrowboats (including newly launched player boats), coastal rescue distress flares, Little Drove cottages & Smithy forge, Fishing Quay Smokehouse, Long Drove Colliery & pit village, Long Reach houseboats & campfire, Withy Vale cottages & mill, Westfield Brickworks kiln & steam navvy, the bakery, brewery, and allotment bonfire — reads one shared `smokeWx()` atmosphere state each frame:

- **Wind speed & gusts**: Combines live `weather.wind` (or the preset wind speed in `WXWIND` when testing manual weather modes) with a smooth gust wave, scaling the unit wind vector (`weather.windX`, `weather.windZ`) from `0.18×` in calm/fog up to `2.8×` in a storm.
- **Plume rise vs. wind shear**: Calm air lets warm smoke climb tall (`1.32×` vertical rise); strong winds shear plumes lower and flatter (`0.48×` rise in gales).
- **Turbulence**: Lazy, silky curls in calm air; faster flutter and breakup as wind speed increases.
- **Rain, hail & fog damping**: Active rain and hail wash plumes down and thin opacity (down to ~55% in heavy rain), while fog softens contrast (~75%) so smoke blends naturally into the mist.
- **Shared firing rules**: Domestic stoves and chimneys share one `cold` (`≤ 12 °C`, snow, or winter) and `freeze` (`≤ 3 °C` or snow) signal across the town, canal boats, and outlying villages. Outdoor fires (the Long Reach campfire and allotment bonfire) extinguish automatically in rain, snow, or high-wind warnings.

## How the Living Simulation Connects

City Clock 3D is built as a single joined-up clockwork world rather than separate animations. Every subsystem reads from the same real-time clock, calendar, weather, and tide state, and feeds downstream systems:

1. **Master Clock, Sky & Seasons (`updateTime`, `updateEnvironment`, `ASTRO`)**
   - Real local time and date drive the sun, 3,833 catalogue stars, planets, moon phase/altitude, aurora Kp, meteor showers, seasonal crop growth (26 fields + 15 allotment plots), tree leaf-out/autumn-drop (`treeDay()`), and weekly/annual civic events (school terms, Saturday football, Sunday cricket, Friday cinema changes, weekend coastal fairground, and Friday/Sunday bandstand concerts).
2. **Atmosphere, Tides & Warnings (`updateWeatherFx`, `smokeWx`, `updateSea`, `updateMarks`, `updateWarn`)**
   - Live Open-Meteo / Weather Underground readings and marine forecasts drive sea waves, tidal heights (`COAST.y`), River Drove & tidal Withy Brook flow/direction, rock-pool exposure, ferry float windows, fishing boat departures, multi-week drought/flood/frost marks (`MARK`), and unified smoke/steam physics (`smokeWx()`).
   - Yellow/Amber/Red weather warnings (`WARN`) dispatch orange hi-vis crews to erect boards, fold café parasols, lay sandbags, hoist beach flags and the Harbourmaster’s black storm cone, close the pier, launch gritting vans with salt trails, tie down Drove Mill’s sails, hold trains/buses, shelter the brass band & fairground, and cancel the people clock under Red warnings.
3. **Joined-Up Transport Networks**
   - **Road & Bus Network**: Cars, vans, taxis, emergency services, circular town buses (`BUS_LINES`), Line 3 (`HOP`) to Little Drove, and Line 4 (`HOP4`) to Long Drove share junction locks, pedestrian zebra crossings, and gated railway level crossings (`CROSS`, `CROSS2`, `CROSS3`).
   - **Railways**: The double-track City Loop, the main line (*Marsh Harrier* express calling at Central & Withy Halt; *Black Shuck* goods), the Westgate coal branch (`PIT.train`), and Westgate Steam Shed & Turntable all share block signals, platform doors, and commuter flows (`updateRailFolk`, `VALE.L`).
   - **Waterways & Sea**: Canal narrowboats navigate twin locks (`LOCK`, `LOCK2`), the town bascule lift bridge, the winding hole, Canal Basin Wharf, Drove Boatyard, Westfield Brickworks basin, and Long Drove Colliery wharf; at sea, the ferry, yachts, fishing fleet, and lifeboat obey `seaRoom` collision avoidance and tidal depth.
4. **End-to-End Supply Chains & Living Builds (`TRADE`, `FLOUR`, `COAL`, `BRICK`, `BUILD`)**
   - **Grain → Flour → Bread**: Drove Mill grinds grain with the live wind (`FLOUR.store`), flour lorries haul sacks over the level crossing to Windmill Bakery (`FLOUR.bakery`), and Withy Mill’s vintage lorry runs flour along the Withy Vale valley road.
   - **Farm → Shops & Pubs**: Station Farm’s van stocks Green & Sons (`TRADE.crates`) and delivers barley to Ringway Brewery (`TRADE.barley`), which brews barrels (`TRADE.barrels`) hauled by horse-drawn dray to The Local (`TRADE.pub`).
   - **Coal, Bricks & Timber → Civic Construction**: Long Drove Colliery loads coal onto both the branch train (feeding the coal yard and town coal lorries) and canal boats. Westfield Brickworks loads canal barges that advance the 5-stage **Long Drove Bandstand**; Canal Basin Wharf ships timber to **Drove Boatyard** to build and launch a player-named narrowboat onto the live canal; and civic votes construct the **Withy Estuary Boathouse**.
5. **People, Wildlife, Interiors & Reporting**
   - 420 town residents, named `REGULARS`, village populations, and `updateIndoors` map people seamlessly between streets, venues, transport, and lit interior rooms (with 12 walk-in interiors via `roomKit`).
   - Spatial Web Audio (`updateAmbience`, `updateTown`) responds to camera height, proximity, wind speed, rain, tides, trains, lift bridge bells, and birds/crickets.
   - **The City Chronicle** (`writePaper`) and **Spotter’s Almanac** (`ALMANAC`) observe live weather records, sports results, rescues, fire calls, and Living Build milestones to generate each day’s newspaper edition, halftone photographs, and daily photo commissions.

## Where the data comes from

| Data | From | Used for |
|---|---|---|
| Weather, sunrise and forecast | [Open-Meteo](https://open-meteo.com) (CC BY 4.0) | Cloud, rain, snow, fog, wind, temperature |
| Waves, sea temperature and tide | [Open-Meteo marine forecast](https://open-meteo.com/en/docs/marine-weather-api) | The sea, the tide and the ferry's times |
| Your own readings, if you connect a station | [Weather Underground](https://www.wunderground.com) | Temperature, wind, gusts, pressure, humidity and rain |
| Planetary K index forecast | [NOAA Space Weather Prediction Center](https://www.swpc.noaa.gov) | Northern and southern lights |
| Star positions, brightness and colour, constellation lines and the Milky Way | [d3-celestial](https://github.com/ofrohn/d3-celestial), copyright Olaf Frohn, BSD 3-Clause licence | The night sky |
| Sun, moon and planets | Worked out in the app from their orbits | Light, shadows, moonlight, phases |

## Performance

Static geometry is merged into a handful of meshes (one for all building walls, with a tiled window texture and a lit-window emissive map). People, cars, trees, lamps, signals and sleepers are instanced. All 12 walk-in interiors (`ROOMS`) are **lazy-built on first entry** behind the 230 ms fade-to-black so their 3D voxel-cone-tracing textures (`Data3DTexture`) use zero CPU or VRAM on startup. All movement is time-based (units per second), so the simulation runs at the same speed on 60 Hz and 120 Hz displays. Mobile gets fewer people and cars and a smaller shadow map.

### Rendering, PBR Texture Mapping & Lighting Pipeline

- **Filmic `THREE.AgXToneMapping`** with automatic hour/weather exposure adaptation and multi-radius night optical halation + subtle anamorphic glint in `gradePass`.
- **Procedural PBR Roughness, Wetness & Metalness (`SURFACE` + `RELIEF`)**: Brick, painted brick, dressed ashlar stone, slate/terracotta roofs, weatherboard, timber decking, gravel, track ballast, stucco, and corrugated iron dynamically vary roughness between mortar/joints and faces, darken and drop to glossy specular sheen in rain (`uRainWet`) with reflective gravel puddles, and give corrugated iron bare galvanized metalness vs. matte rust patches.
- **Short-Range Parallax Occlusion Mapping (POM) & Macro Anti-Tiling**: Close-range views (such as Walk Mode) step a 3-sample tangent-space height offset on brick, ashlar, and roof tiles for genuine physical depth, while world-space multi-frequency weathering breaks up tarmac and flagstone tiling from overview heights.
- **Grazing Specular-Only Sky IBL**: Building walls keep diffuse IBL off so shadowed facades stay deep and sculptural, while Fresnel grazing reflections (`uSkySheen`) add realistic wet sky sheen on rain-soaked brickwork and sills.
- **Dual-Octave Counter-Drifting Water Normals**: The canal and duck pond blend two rotated cross-drifting normal-map octaves (`uWaterT`), paired with oblique-frustum planar mirror reflections (`REFL`) in High quality mode.
- **Adaptive Shadow Frustum, SSCS & Henyey-Greenstein Haze**: The directional sun/moon shadow frustum tightens automatically to `32 m` forward of the camera in Walk Mode (~3.5× shadow-texel density) and expands smoothly for wide valley overviews, complemented by half-res `GTAOPass`, short-range **Screen-Space Contact Shadows (SSCS)** for street-level props/pedestrians, and a **Henyey-Greenstein Mie phase function** (`g = 0.72`) for sunrise/sunset forward scattering.
- **Voxel-Cone-Traced Walk-In Interiors (`roomMat`)**: All 12 walk-in interiors use per-room 3D voxel occlusion (`Data3DTexture`) combined with **energy-conserving GGX microfacet specular** (for polished oak, brass beer pumps, and glass) and **warm timber-floor hemisphere bounce GI**.

## Making the film

The Version 2 film (1 min 18) is made by `python3 tools/film-2.0.py`: `render`, then `sound SONG`, then `cut OUT`. It is filmed in High quality.

The showcase film for 1.1 (1 min 18, also cut to *Model City*) is made by `python3 tools/showcase.py`: `render`, then `sound SONG`, then `cut`. The film itself is too big for the repository; its still is [media/showcase-1.1-poster.jpg](media/showcase-1.1-poster.jpg). `python3 tools/showcase.py previews` cuts the App Store previews from the same frames.

The 1.0.1 release film is [media/release-1.0.1.mp4](media/release-1.0.1.mp4) (1 min 18), cut to the song *Model City*. [media/whats-new-1.0.1.mp4](media/whats-new-1.0.1.mp4) is the same length and shows the idea, then only what is new since the first release (`python3 tools/film.py cut news`). `python3 tools/film.py render`, `python3 tools/film-score.py "Model City.mp3"` and `python3 tools/film.py cut` make it, along with the three App Store previews; `python3 tools/store-shots.py` makes the App Store screenshots. All of them share `tools/stage.py`, which opens the city at any date and hour.

The showcase is rendered from the live app, frame by frame. `tools/record.mjs` drives headless Google Chrome over the DevTools protocol with a virtual clock, so every frame is perfectly smooth whatever the machine. `tools/director.js` scripts the camera moves, captions and cuts. It needs no npm packages, just Chrome and ffmpeg:

```bash
python3 -m http.server 5180          # in one terminal
node tools/record.mjs --preview      # contact sheet of stills, for checking shots
node tools/record.mjs                # renders media/showcase-video.mp4 (silent, 2x supersampled 1080p)
python3 tools/soundtrack.py music.mp3  # adds ambience, the app's sound effects and music -> media/showcase.mp4
```

