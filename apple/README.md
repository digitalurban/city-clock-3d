# City Clock for iPhone, iPad and Mac

A native wrapper for the 3D city. It's a SwiftUI app with a full-screen `WKWebView`. The web app (`index.html`, three.js and the sounds) is bundled inside, so the city works offline. Only live weather needs the internet.

- **One target, three devices:** iPhone, iPad and Mac. The Mac build is Mac Catalyst ("Optimize for Mac"), so you get one App Store listing with universal purchase.
- **Served from a custom `cityclock://` scheme, not `file://`,** so ES modules, `fetch()` of the sounds and `localStorage` (your settings) behave exactly as on the web.
- **Always up to date:** before every build, Xcode runs `tools/sync-apple.sh`. It copies the latest `index.html`, `vendor/` and `sfx/` into `CityClock/Web`. Improve the web version and the app picks it up on the next build.
- **Ready for App Store review:** it has a privacy manifest (no tracking, no data collected), declares that it uses no non-exempt encryption, and the Mac build is sandboxed with outgoing network access only.

## First run (about 5 minutes)

1. Clone the repo on your Mac and open `apple/CityClock.xcodeproj` in Xcode 15 or later.
2. The team is preset to NAHN2KD3Q8 (digitalurban). Anyone else building it picks their own **Team** under **Signing & Capabilities**.
3. Change the **Bundle Identifier** if you like. The default is `org.digitalurban.cityclock3d`.
4. Pick a destination and press **Run** (⌘R). The destination can be an iPhone or iPad simulator, your own device, or **My Mac (Mac Catalyst)**.

## Shipping to the App Store

1. In [App Store Connect](https://appstoreconnect.apple.com), go to **Apps → +**. Create the app with the same bundle ID, and tick iOS. The Mac version comes with it as a Catalyst build.
2. In Xcode, set the destination to **Any iOS Device** and choose **Product → Archive**. In the Organizer, choose **Distribute App → App Store Connect → Upload**.
3. For the Mac, set the destination to **Any Mac (Mac Catalyst)**, then Archive and Upload again. Both uploads attach to the same app record.
4. Fill in the listing. Ready-made copy, screenshots, a privacy policy and support pages are in [`/app`](../app). They're live at https://digitalurban.org/city-clock-3d/app/.
   - **Privacy policy URL:** https://digitalurban.org/city-clock-3d/app/privacy.html
   - **Support URL:** https://digitalurban.org/city-clock-3d/app/#support
   - **App Privacy:** "Data Not Collected"
   - **Category:** Entertainment (secondary: Simulation)
   - **Age rating:** 4+

## Notes

- **Debug builds** can be inspected from Safari on the Mac, under **Develop → (device) → City Clock**.
- **Live weather** uses Open-Meteo directly from the device, with no keys and no accounts.
- **Version and build numbers:** `MARKETING_VERSION` (1.0) and `CURRENT_PROJECT_VERSION` (1) are in the target's build settings. Bump the build number for every upload.
