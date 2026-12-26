# Privileged access: ADB, Shizuku and Root

Target device: Honor 8A, Android 9 (API 28).

## Current status

- Root adapter: the Python module can probe root and contains a narrow allowlist of package-manager actions (enable and disable-user). It requires a working su binary and a user-granted root prompt. These operations are **not yet exposed in the app UI**.
- Shizuku: not integrated. The APK does not bundle the Shizuku client library, native UserService bridge, or permission request flow, so it cannot reliably detect or perform Shizuku operations.
- ADB: development/desktop transport only. The APK cannot invoke the host computer's adb executable by itself. A future companion/transport or wireless-debugging implementation is required.

## Safety rules

1. Never batch-disable packages based only on package-name heuristics.
2. Validate package names before passing them to a shell.
3. Show the exact package and action to the user before execution.
4. Keep enable/restore available for every package disabled by Cleaner.
5. Do not expose arbitrary shell command execution in the UI.
6. Do not offer uninstall or data deletion in the privileged adapter.
7. Do not mark an access method as supported in the UI until its complete execution and restore flow is tested.

## Root testing

On a rooted test device, grant Cleaner root access when prompted. The adapter only supports:
- pm disable-user --user 0 <package>
- pm enable --user 0 <package>

These actions can break device features if used on essential packages. Test only with a package independently identified as nonessential, and keep a way to restore it. The current app UI only checks whether root is available; it does not call either package operation.

## Shizuku setup

Install and start Shizuku, then pair/start it using its documented wireless debugging or root method. Grant Cleaner permission when requested. This version does not bundle the Shizuku API/UserService bridge. Installing Shizuku on the phone alone is not enough: Cleaner must also include the client library, permission flow, and native UserService implementation. Until then, the app reports Shizuku as unavailable.

## ADB setup

For development from a computer, enable USB debugging and use Android Platform Tools. ADB commands run on the computer, not inside this APK. Do not run package disable commands until the package is positively identified and a restore command is known.

## Build compatibility

The CI build uses p4a.branch = develop, Android API 36, and NDK 29. This is a build-toolchain choice; the minimum supported device API remains 24.
