# Privileged access: ADB, Shizuku and Root

Target device: Honor 8A, Android 9 (API 28).

## Current status

- Root adapter: implemented with a narrow allowlist of package-manager actions (enable and disable-user). It requires a working su binary and a user-granted root prompt.
- Shizuku: binder availability probe only. Package operations are unavailable until a native Java Shizuku.UserService bridge is added and tested on-device.
- ADB: development/desktop transport only. The APK cannot invoke the host computer's adb executable by itself. A future companion/transport or wireless-debugging implementation is required.

## Safety rules

1. Never batch-disable packages based only on package-name heuristics.
2. Validate package names before passing them to a shell.
3. Show the exact package and action to the user before execution.
4. Keep enable/restore available for every package disabled by Cleaner.
5. Do not expose arbitrary shell command execution in the UI.
6. Do not offer uninstall or data deletion in this initial privileged adapter.

## Root testing

On a rooted test device, grant Cleaner root access when prompted. The adapter only supports:
- pm disable-user --user 0 <package>
- pm enable --user 0 <package>

These actions can break device features if used on essential packages. Test only with a package independently identified as nonessential, and keep a way to restore it.

## Shizuku setup

Install and start Shizuku, then pair/start it using its documented wireless debugging or root method. Grant Cleaner permission when requested. This version only reports whether the Shizuku binder can be reached; it does not yet execute package operations through Shizuku.

## ADB setup

For development from a computer, enable USB debugging and use Android Platform Tools. ADB commands run on the computer, not inside this APK. Do not run package disable commands until the package is positively identified and a restore command is known.
