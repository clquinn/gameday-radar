# GameDay Radar for iPhone

The iPhone app is built on GitHub's Mac in the cloud (`.github/workflows/ios.yml`).

- Every push to `main` that touches `ios/` builds the app and runs it on an iPhone simulator.
- When the App Store Connect secrets are set (`ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_KEY_P8`, `APPLE_TEAM_ID`), the build on `main` is also signed and uploaded to TestFlight.
- To start a build by hand: Actions → iPhone app → Run workflow.
- Signing: the archive is built unsigned, and Apple signs it in the cloud while it's exported (cloud-managed distribution certificate via the App Store Connect key). That's because every cloud Mac is new and can't hold a certificate.
