# App Store listing: City Clock 3D 1.0

City Clock 3D is a **new app** (bundle ID `org.digitalurban.cityclock3d`), version 1.0, for iPhone, iPad and Mac
(Mac Catalyst, so one listing with universal purchase). Copy below is ready to paste; the character limits are Apple's,
and every field here is within them. The listing's locale is English (U.K.), so the copy uses British spelling.

**Name** (30): `City Clock 3D`

**Subtitle** (30): `Desk clock & tiny living town`

**Promotional text** (170):
> Every minute, 140 people walk into the town square and spell out the time. Steam trains, cafés, festivals and your local weather keep the town busy all day.

**Description:**
> City Clock 3D is a living low-poly town that tells the time.
>
> For the first 25 seconds of every minute, the plaza regulars hurry to their marks. They form giant seven-segment digits, hours and minutes, with the two fountains as the colon. Then everyone scatters back to their day.
>
> AND WHAT A DAY
> • Hundreds of residents live by the real clock: they commute, grab a coffee, lunch at their favourite café and head home.
> • Steam trains circle the City Loop, buses run their routes, and narrowboats drift along the canal.
> • A weekend market, a busker and his crowd, the morning paper stand, a summer ice-cream van, dog walkers and cyclists.
> • Fire engines, police cars and ambulances race to calls on blue lights; bin lorries work weekday mornings.
>
> SEASONS AND WEATHER
> • Decorations follow the calendar: Christmas lights, Halloween pumpkins, Bonfire Night, Easter, May Day, Valentine's Day, St Patrick's Day and weekend bunting.
> • Live local weather with ten types, from drizzle and thunderstorms to hail and snow that settles on the rooftops.
> • The sun follows the real time and date, from long winter shadows to lamplit evenings.
>
> PLAY WITH IT
> • Set an alarm and wake up to a street party, with a bandstand rising in the square.
> • Ride in the cab of a steam train or take the wheel of any car or bus.
> • Walk the town at street level.
> • Tap anyone to follow them and see their day.
>
> CALM BY DESIGN
> City Clock 3D keeps your screen awake, so it makes a lovely desk clock, an ambient display for your iPad or a window on your Mac.
>
> • No adverts
> • No accounts or sign-in
> • No tracking or data collection
> • Works offline (live weather needs a connection)

**Keywords** (100): `ambient,screensaver,nightstand,bedside,alarm,simulation,miniature,diorama,railway,train,weather,zen`

**Support URL:** https://digitalurban.org/city-clock-3d/app/#support
**Marketing URL:** https://digitalurban.org/city-clock-3d/app/
**Privacy Policy URL:** https://digitalurban.org/city-clock-3d/app/privacy.html

**Category:** Entertainment (secondary: Simulation)
**Age rating:** 4+ (no objectionable content)
**App Privacy:** Data Not Collected
**Copyright:** `2026 digitalurban` (App Store Connect adds the ©)
**Version:** 1.0 (build 1)
**Price:** your choice; nothing in the app depends on it

## Screenshots (in `app/screens/store/`)

Taken from the app's own page at each device's screen size, with a caption above each one.

| Device | Size (landscape) | Files |
|---|---|---|
| iPhone 6.9" | 2868 × 1320 | `iphone-1…7.jpg` |
| iPad 13" | 2752 × 2064 | `ipad-1…7.jpg` |
| Mac | 2880 × 1800 | `mac-1…7.jpg` |

Order: the people clock, Christmas in the square, market day, the alarm street party, snow, a lamplit evening, the
steam train cab. App Store Connect scales the 6.9" and 13" sets down for smaller devices. The Mac set goes under the
macOS platform, which appears in App Store Connect once a Mac Catalyst build has been uploaded.

## App previews (in `app/preview/`)

| Device | Size (landscape) | File |
|---|---|---|
| iPhone 6.9" | 1920 × 886 | `city-clock-preview-iphone.mp4` |
| iPad 13" | 1600 × 1200 | `city-clock-preview-ipad.mp4` |

29.5 seconds, 30 fps, H.264 High with a stereo AAC track (the film's soundtrack), within Apple's 15 to 30 second
limit. Rendered from the app itself, using the showcase film's shots: the title, the people clock forming, the
steam train, the town at night and the end card. Set the poster frame to a moment with the clock formed (around 0:10).
To remake them: `tools/make-app-preview.sh <music.mp3>` with the local server running.

## Review notes

> City Clock 3D is self-contained: no login, no accounts and no in-app purchases.
>
> How to review:
> • The people clock forms in the central square during the first 25 seconds of every minute. Double-tap (double-click on Mac) to show the time at any moment.
> • Tap the ⚙ button for City Options: the alarm, decorations, weather, sound, population and walk mode.
> • Tap any person or vehicle to follow it; vehicles and trains offer a driver's view.
>
> Network use: only for live weather. The default location is London. If the user types a place name in City Options, that name is sent to the Open-Meteo geocoding API, and the coordinates to the Open-Meteo forecast API. The app does not use Location Services, and nothing is stored off the device.
