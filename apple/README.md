# City Clock for iPhone, iPad and Mac

A native wrapper for the 3D city. It's a SwiftUI app with a full-screen `WKWebView`. The web app (`index.html`, three.js and the sounds) is bundled inside, so the city works offline. Only live weather needs the internet.

- **One target, three devices:** iPhone, iPad and Mac. The Mac build is Mac Catalyst ("Optimize for Mac"), so you get one App Store listing with universal purchase.
- **Served from a custom `cityclock://` scheme, not `file://`,** so ES modules, `fetch()` of the sounds and `localStorage` (your settings) behave exactly as on the web.
- **Always up to date:** before every build, Xcode runs `tools/sync-apple.sh`. It copies the latest `index.html`, `vendor/` and `sfx/` into `CityClock/Web`. Improve the web version and the app picks it up on the next build.
- **Ready for App Store review:** it has a privacy manifest (no tracking, no data collected), declares that it uses no non-exempt encryption, and the Mac build is sandboxed with outgoing network access only.

- **Weather widgets:** the `CityWidgetExtension` target (iOS 17 and macOS 14 or later). The city tells it which place and station to show through `WidgetBridge.swift`, using an app group: `group.org.digitalurban.cityclock3d` on iPhone and iPad, and the team ID followed by `.org.digitalurban.cityclock3d` on the Mac. With automatic signing, Xcode registers the group and the new bundle ID the first time you build.

## First run (about 5 minutes)

1. Clone the repo on your Mac and open `apple/CityClock.xcodeproj` in Xcode 15 or later.
2. The team is preset to NAHN2KD3Q8 (digitalurban). Anyone else building it picks their own **Team** under **Signing & Capabilities**.
3. Change the **Bundle Identifier** if you like. The default is `org.digitalurban.cityclock3d`.
4. Pick a destination and press **Run** (⌘R). The destination can be an iPhone or iPad simulator, your own device, or **My Mac (Mac Catalyst)**.

## Shipping to the App Store

1. Open `apple/CityClock.xcodeproj` in Xcode. The team is preset to NAHN2KD3Q8 (digitalurban). Run it once on an
   iPhone or iPad (or **My Mac (Mac Catalyst)**) to check it.
2. In [App Store Connect](https://appstoreconnect.apple.com), go to **Apps → + → New App**: platform iOS, name
   **City Clock 3D**, primary language English (U.K.), bundle ID `org.digitalurban.cityclock3d`, SKU `cityclock3d`.
3. In Xcode, set the destination to **Any iOS Device (arm64)** and choose **Product → Archive**. In the Organizer,
   choose **Distribute App → App Store Connect → Upload**.
4. For the Mac: set the destination to **Any Mac (Mac Catalyst)**, then Archive and Upload again. The macOS platform
   then appears on the same app record. To skip the Mac for now, untick **Mac Catalyst** under
   **General → Supported Destinations**.
5. Fill in the listing from [`/app/APP_STORE.md`](../app/APP_STORE.md): the copy, the screenshots in
   `app/screens/store/`, the previews in `app/preview/`, the URLs below, App Privacy, and the review notes.
   - **Privacy policy URL:** https://digitalurban.org/city-clock-3d/app/privacy.html
   - **Support URL:** https://digitalurban.org/city-clock-3d/app/#support
   - **App Privacy:** "Data Not Collected"
   - **Category:** Entertainment (secondary: Simulation)
   - **Age rating:** 4+
6. Pick the build for version 1.0 and choose **Add for Review**.

## Notes

- **Debug builds** can be inspected from Safari on the Mac, under **Develop → (device) → City Clock**.
- **Live weather** uses Open-Meteo directly from the device, with no keys and no accounts.
- **Version and build numbers:** `MARKETING_VERSION` (1.0) and `CURRENT_PROJECT_VERSION` (1) are in the target's build settings. Bump the build number for every upload.
