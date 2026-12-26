# Cleaner — Android Cleaner / Debloater

Cleaner is an Android app inventory and device-maintenance project. The first target is Honor 8A on Android 9 (API 28).

## Current implementation

- Lists installed applications through Android PackageManager.
- Shows package names and distinguishes factory system apps, updated system apps, and ordinary user apps.
- Includes disabled applications in the inventory and displays their enabled/disabled state.
- Marks a small list of known packages as **review candidates**, never as guaranteed-safe removals.
- Supports search and category filtering.
- Opens Android's application details page.
- Requests normal Android uninstall confirmation for enabled user-installed apps only.

## Privileged access status

- Root: a limited Python adapter can probe root and contains only pm disable-user / pm enable operations. Those operations are **not connected to the application UI** yet.
- Shizuku: not integrated. The Shizuku API/UserService bridge is not bundled, so the app does not claim to detect or use Shizuku.
- ADB: external computer-side tooling only; the APK does not run host ADB.

Do not interpret a detected access method as proof that package operations are available in the UI.

## Safety model

The app does not silently remove, disable, or modify packages. System packages, including updated system apps, are never offered the ordinary uninstall action. Candidate classification is advisory and must not be interpreted as a safety guarantee. Any future privileged action must show the exact package and action, require explicit confirmation, and retain a tested restore path.

## Architecture

- cleaner_core.py: platform-independent classification and filtering.
- main.py: Kivy UI and Android PackageManager integration.
- privileged.py: restricted root adapter and an explicit Shizuku-not-integrated status.
- tests/: unit tests for classification, filtering, and privileged command validation.

## Android compatibility and build

- Minimum Android API: 24; first device target: Honor 8A / Android 9 (API 28).
- Build SDK: API 36; NDK: 29.
- QUERY_ALL_PACKAGES is requested to inventory installed packages. Distribution through app stores may be subject to package-visibility policy review.
- Buildozer uses the python-for-android develop branch to avoid a known dependency-install failure in the current master branch.
- GitHub Actions runs unit tests and builds a debug APK artifact.

The project does not yet implement Shizuku package operations, ADB transport inside the APK, cache clearing, or automatic junk-file deletion.
