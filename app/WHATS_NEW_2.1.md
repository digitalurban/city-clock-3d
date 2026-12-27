# City Clock 3D 2.1: what's new

## Weather warnings
- **In the UK** the app reads the Met Office's public warnings feed for the region the city is set to, every five minutes. It works out the county from the nearest of about 190 places, so a warning that names other counties is only listed, not acted on.
- **Outside the UK**, and wherever the feed can't be read (a web browser may not be allowed to), the city judges the next 24 hours of the Open-Meteo forecast. It says that this is not an official warning, and never goes past amber.
- More than three hours before a warning starts, the city only puts the boards out. After that it reacts in full.
- The notice under the top bar opens a card with the Met Office's own wording, the times, the areas, a link to the full warning, and what the city is doing about it.
- City Options has "Weather warnings" (the city reacts; react but keep the people clock; off) and "Try a warning", which shows any level and kind at once, marked as a trial.

| Level | What the city does |
|---|---|
| Yellow | Warning boards in the square, at the quay and on the front. For wind, thunder, fog and snow the boats stay in; for wind the bunting comes down |
| Amber | A crew in orange shuts the kiosks, folds the parasols and lays sandbags. The market, busker and ice-cream van go home, red flags fly, the pier closes, the mill sails are tied down, most people stay in and traffic halves |
| Red | The school shuts, passenger trains wait in the stations and the streets empty. The people spell out a warning sign, then go home, and a notice goes up. "Show now" still calls them out, and an alarm still rings with the band |

- Snow and ice bring out up to three gritters. Heat brings free water, and the kiosks stay open until red.
- When it is over the crew sweeps up the branches and puts everything back.
- The Chronicle leads on it.

## Buses (Build 65)
- Two circular routes with eight stops each, run both ways round, so every stop has a bus every four minutes. They leave Central Station on the minute, from 05:30 to about 23:30.
- Up to 84 passengers. Most walk from home, queue at the stop, get on, sit where you can see them, get off and walk home.
- New double-decker with open windows, a driver, destination blinds, adverts and lights inside at night.
- Stops have a flag, a timetable and a marked bay, with a shelter and bench where the pavement is wide enough. Tap a stop for the next departures. Driving a bus gives the front seat upstairs.
- Buses stop running in a red warning, after setting everyone down.

## Grass and planting (Build 65)
- Blades of grass on the lawns, verges, railway banks, dunes, headland, pastures and allotments. Short in the parks, long where nobody mows. They bend in the wind, turn yellow in a drought and go under the snow.
- Wild flowers from March to September, leafy hedges, planted flower beds, mown stripes in the parks, and leaves coming out of the top of the crops.

## Ferry and island (Build 67)
- Tern Holm is a low island of dunes out in the bay, with a warden's hut, a ruined chapel, a bird hide, pines, a jetty and a boarded path. Terns nest there from April to August, and seals haul out on the west beach. Its beach grows and shrinks with the tide.
- The Drove Belle runs from the harbour quay to the island, on to a floating stage at the pier, and home. She leaves the quay every nine minutes between 08:00 and 20:00, but only while the tide floats her there. The boards and her card give the next sailing and the last one on this tide.
- She stays tied up for fog, storms, rough seas, strong wind and weather warnings. At low water she sits on the sand.
- Up to 26 passengers walk down, queue, go aboard, sit on deck, look round the island and go home. Board her from the boat views.

## Parks and dunes (Build 69)
- Each park keeps its lawn, with long grass and wild flowers along the hedges and under the trees, flowering shrubs in the corners and a pine or two where there is room.
- Park ponds have moving water, reeds and lilies.
- The dunes by the beach are sand with marram grass on top, and there are pines and scrub behind the promenade.

## Street lamps (Build 68)
- Cast-iron columns with glass lanterns and a mantle inside: black in the streets, green in the parks, maroon on the stations. The square has six grander ones with three lanterns and gold bands. The front and the pier have painted columns with globes.

## Cars, vans and lorries (Build 66)
- Four kinds of car, a black cab, and new vans, post van, police car, ambulance, fire engine, bin lorry, flour lorry and milk float. All have windows you can see through, a driver on the right and sometimes a passenger, UK number plates, lamps and mirrors.

## Crops (Build 66)
- Close to, each crop has its own plants for each month: wheat, barley, oilseed rape, sugar beet, potatoes, lavender and hay. Corn ripples in the wind, and the combine leaves stubble behind it. Further off the fields are drawn simply, as before.

## Thresholds for the forecast
| | Yellow | Amber |
|---|---|---|
| Gusts | 80 km/h | 105 km/h |
| Rain in 24 hours | 30 mm, or 15 mm in an hour | 60 mm, or 30 mm in an hour |
| Snow in 24 hours | 3 cm | 12 cm |
| Heat | 33 °C | 38 °C |
| Thunder, ice, dense fog | Any forecast; fog for three hours | |

## Terms to respect
The [Met Office RSS page](https://weather.metoffice.gov.uk/guides/rss) asks for credit and a direct link to the full warning; the card does both. It does not say anything about use in a paid app, so ask the Met Office before release. Their [NSWWS API](https://metoffice.github.io/nswws-public-api/) is the alternative: an open licence and exact warning areas, but it needs a key and a small server.
