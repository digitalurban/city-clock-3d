# Builds 160 to 165, released as part of 2.2

Made on the branch `v2.3`, and released in 2.2. The App Store text is in `WHATS_NEW_2.2.md`.

## Build 160: a city that lives and works
- **Money.** Everybody has a purse and every shop a till. People are paid by the hour while they are at work and pay for what they have; the shops pay for what the lorries bring; the farm, the mills, the pit, the port and the railway live on that. Prices go up a little when a shop runs low. Every sum leaves one purse and enters another, so the books always balance. It is on the cards, and on a new Money page in City stats
- **Journeys.** Every car has a driver with a name, a home, a car that is always the same colour and number, and a reason to be out. Residents come out of the door, get in, and drive to work, the shops or a friend's, and home again. Others come in from the villages, or pass through. Vans have a round of calls, and taxis pick real people up. Drivers go round a queue if there is another way
- **Country buses.** The people on lines 3 and 4 are villagers with errands. They walk to the stop, wait in line, get on one at a time and come home later
- **Bricks.** Brickfield Cottages, on the corner of Drove Road, are built course by course out of what the brickworks' lorry brings, with a scaffold, a bricklayer and two labourers. It remembers how far it has got
- **Oil.** The tanker fills the tank at the port. It goes into drums, and the port lorries take them to the fire station, the brewery, the station, the post office and The Regal
- **Grain.** The main-line goods train now stops at Withy Halt. Porters send its sacks down a chute to a stage, and the lorry takes them to Withy Mill. If there is no train, the lorry waits
- **Staff.** The coal yard, the goods bank at Westgate, the boatyard, the water mill and the new cottages have people who come in from home and go back again

## Build 161: Fenland Pride turns round
- **The coal train is pulled both ways.** At Westgate, Fenland Pride uncouples, runs on to the turntable, is swung round, goes back past her wagons on a new loop, and couples on at the other end. She sets the hoppers back to the coal drops, each beside its own bin, and leaves chimney first
- **A turntable at the pit.** There is a second one in the field across the line from the colliery, with its own loop, so she turns there as well before the wagons go under the loading bunker
- **Sharing with No. 47.** The two engines take turns with the Westgate turntable, and the coal lorries wait while either crosses their road
- **A brake van at each end,** so there is always one at the tail with the guard in it. He watches the road when the train sets back
- Her card counts the times she has been turned

## Build 162: a livelier sea
- **Real chop.** A small patch of sea is worked out from a wave spectrum on the graphics card every frame and laid over the swell. Rough water is irregular instead of running in long furrows, and the fine waves travel with the real wind
- **Foam where waves break.** White water starts where the surface folds over, gathers on the crests, and fades
- **Sets of waves.** The swell now rises and falls in groups. Boats, the ferry and wakes ride the same swell as before
- **Phones** get a smaller patch, worked out every other frame. It stops whenever the sea is out of sight
- **Settings, Sea style: New or Classic.** Classic is exactly the sea of Build 161. The change is live and is remembered
- After [Abyssal](https://github.com/squall01337/abyssal-ocean) by squall01337 (MIT licence in `vendor/abyssal-ocean`), credited in Settings

## Build 163: small fixes to the new sea
- The fine waves follow the live wind, while the swell follows the wave forecast, so the two can cross as they do at sea
- Choosing New or Classic no longer disturbs the calm, choppy and storm choice, or the other way round

## Build 164: the sea as forecast
- **Swell and wind waves apart.** The app now reads the swell, any second swell and the wind waves separately from the marine forecast, each with its own height, period and direction, and draws each as its own waves
- **Wave period.** It sets how long the waves are and how fast they come in, in about eight metres of water. A long swell is broad and slow; a short wind sea is steep and close together. The surf on the sand and its sound keep the same time
- **True heights** up to about 1.7 m. Above that they are eased down, as breaking does in shallow water, and the crests sharpen
- **Chop and white water** come from the wind speed by published measurements (Cox and Munk; Monahan and O'Muircheartaigh), and the mix of wave lengths from the JONSWAP spectrum
- **On the cards:** Swell and Wind waves rows, such as "0.6 m every 9 s, from the north"
- The pier's landing stage and the ferry float on the new waves, and the waves carry on further out

## Build 165: the fen mill's water, from end to end
- **The mere.** The drain starts from a reedy pool with lily pads, in the low corner beyond Drove Road, instead of fading out in a field
- **The outfall.** The lifted water runs out through the bank in an open brick channel, under a plank bridge, to a flap on the river. The flap shuts when the wheel stops
- At low tide the water runs on down the mud; at high tide it goes straight into the river
