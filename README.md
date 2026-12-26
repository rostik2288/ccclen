# Cleaner — Android Cleaner / Debloater

Cleaner is an Android app inventory and device-maintenance project. The first target is Honor 8A on Android 9 (API 28).

## Current implementation

- Lists enabled installed applications using Android PackageManager.
- Shows package names and distinguishes system from user-installed apps.
- Marks a small list of known packages as **review candidates**, never as guaranteed-safe removals.
- Supports search and category filtering.
- Opens Android's application details page.
- Requests normal Android uninstall confirmation for user-installed apps only.

## Safety model

The app does not silently remove, disable, or modify packages. System packages are never offered the ordinary uninstall action. Candidate classification is advisory and must not be interpreted as a safety guarantee. Before any future privileged action, Cleaner must show the exact package, explain consequences, and require explicit confirmation.

## Planned architecture

- `cleaner_core.py`: platform-independent classification and filtering.
- `main.py`: Kivy UI and Android PackageManager integration.
- Future adapters: ADB/Shizuku and root, isolated behind a privileged-action interface.
- Future storage analyzer: scoped storage / Storage Access Framework; no broad deletion.

## Android permissions and compatibility

The current build requests `QUERY_ALL_PACKAGES` to inventory installed packages. Android and app-store distribution policies may restrict this permission. The initial minimum API is 24; Android 9 / API 28 is in scope.

## Build

The GitHub Actions workflow builds a debug APK with Buildozer and uploads it as an artifact. This repository does not yet implement privileged debloating, cache clearing, or automatic junk-file deletion.
