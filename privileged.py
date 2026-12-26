"""Guarded privileged backends for package state management."""
import re
import subprocess

_PACKAGE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(?:\\.[A-Za-z][A-Za-z0-9_]*)+$")


class BackendError(RuntimeError):
    pass


def validate_package_name(package_name):
    if not isinstance(package_name, str) or not _PACKAGE_RE.fullmatch(package_name):
        raise ValueError("Некорректное имя пакета")
    return package_name


class RootBackend:
    name = "root"

    def __init__(self, runner=None):
        self.runner = runner or subprocess.run

    def available(self):
        try:
            result = self.runner(["su", "-c", "id"], capture_output=True,
                                 text=True, timeout=5, check=False)
            return result.returncode == 0 and "uid=0" in (result.stdout or "")
        except (OSError, subprocess.SubprocessError):
            return False

    def _pm(self, action, package_name):
        package_name = validate_package_name(package_name)
        if action not in ("enable", "disable-user"):
            raise ValueError("Операция не разрешена")
        command = ["su", "-c", f"pm {action} --user 0 {package_name}"]
        try:
            result = self.runner(command, capture_output=True, text=True,
                                 timeout=20, check=False)
        except (OSError, subprocess.SubprocessError) as error:
            raise BackendError(str(error)) from error
        output = ((result.stdout or "") + "\\n" + (result.stderr or "")).strip()
        if result.returncode != 0:
            raise BackendError(output or f"Команда завершилась с кодом {result.returncode}")
        return output or "Команда выполнена"

    def disable(self, package_name):
        return self._pm("disable-user", package_name)

    def enable(self, package_name):
        return self._pm("enable", package_name)


class ShizukuBackend:
    """Detection only until the native Java UserService bridge is bundled."""
    name = "shizuku"

    def available(self):
        try:
            from jnius import autoclass
            shizuku = autoclass("rikka.shizuku.Shizuku")
            return bool(shizuku.pingBinder())
        except Exception:
            return False

    def status(self):
        if self.available():
            return "Shizuku обнаружен; исполнитель UserService ещё не подключён"
        return "Shizuku не обнаружен или разрешение не выдано"


def access_status():
    root = RootBackend()
    shizuku = ShizukuBackend()
    root_ok = root.available()
    shizuku_ok = shizuku.available()
    return {
        "root": root_ok,
        "shizuku": shizuku_ok,
        "message": ("Root доступен" if root_ok else
                    shizuku.status() if shizuku_ok else
                    "Нет подтверждённого привилегированного доступа"),
    }
