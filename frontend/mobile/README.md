# KalaDrishti Android APK

This folder documents the Android packaging workflow for the existing React frontend.

## Local build

Requirements:
- Node.js 24 (or a version supported by the selected Capacitor 8 release)
- Android Studio with Android SDK installed
- JDK 21 (Android Studio can manage its JDK)

From `frontend/`:

```bash
pnpm install --frozen-lockfile
pnpm test
VITE_BASE_PATH=/ pnpm build
npm install --no-save --package-lock=false @capacitor/core@^8 @capacitor/cli@^8 @capacitor/android@^8
npx cap add android
npx cap sync android
cd android
./gradlew assembleDebug
```

The debug APK is generated at `frontend/android/app/build/outputs/apk/debug/app-debug.apk`.

If the Android platform folder already exists, skip `npx cap add android` and run `npx cap sync android`.

## CI artifact

The `Android APK` GitHub Actions workflow builds the web assets with a root-relative base path, generates the Capacitor Android project, assembles a debug APK, and uploads it as a downloadable workflow artifact.

## Important release notes

- The app currently uses the React frontend bundled locally in the APK. The Panchang API is a separate service.
- Set `VITE_API_BASE_URL` to the HTTPS production API URL when a production backend is available. The current development default points to localhost and will not work on a user's phone.
- The current UI deliberately marks unsupported or unapproved Panchang data unavailable. Packaging does not approve calculation conventions or make the app authoritative.
- This workflow creates a debug APK for device testing, not a signed production APK. A release signing key must be generated and stored securely as CI secrets before a distributable release build.
- Replace the generated Capacitor launcher icon and splash assets with approved KalaDrishti brand assets before public release.
