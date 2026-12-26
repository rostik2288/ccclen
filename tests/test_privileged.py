import subprocess
import unittest

from privileged import BackendError, RootBackend, ShizukuBackend, validate_package_name


class FakeResult:
    def __init__(self, returncode=0, stdout="uid=0(root)", stderr=""):
        self.returncode, self.stdout, self.stderr = returncode, stdout, stderr


class PrivilegedTests(unittest.TestCase):
    def test_valid_package(self):
        self.assertEqual(validate_package_name("com.example.app"), "com.example.app")

    def test_rejects_shell_injection(self):
        for value in ("com.example;reboot", "com.example && id", "bad", ""):
            with self.assertRaises(ValueError):
                validate_package_name(value)

    def test_root_detection(self):
        backend = RootBackend(runner=lambda *a, **k: FakeResult())
        self.assertTrue(backend.available())

    def test_root_detection_rejects_non_root(self):
        backend = RootBackend(
            runner=lambda *a, **k: FakeResult(stdout="uid=2000(shell)")
        )
        self.assertFalse(backend.available())

    def test_root_detection_handles_missing_su(self):
        def runner(*args, **kwargs):
            raise FileNotFoundError("su not found")
        self.assertFalse(RootBackend(runner=runner).available())

    def test_disable_uses_fixed_pm_action(self):
        calls = []

        def runner(args, **kwargs):
            calls.append(args)
            return FakeResult(stdout="new state: disabled-user")

        RootBackend(runner=runner).disable("com.example.app")
        self.assertEqual(calls[0][2], "pm disable-user --user 0 com.example.app")

    def test_enable_uses_fixed_pm_action(self):
        calls = []

        def runner(args, **kwargs):
            calls.append(args)
            return FakeResult(stdout="Package com.example.app new state: enabled")

        RootBackend(runner=runner).enable("com.example.app")
        self.assertEqual(calls[0][2], "pm enable --user 0 com.example.app")

    def test_package_manager_failure_raises_backend_error(self):
        backend = RootBackend(
            runner=lambda *a, **k: FakeResult(returncode=1, stderr="Unknown package")
        )
        with self.assertRaises(BackendError):
            backend.disable("com.example.app")

    def test_timeout_is_reported_as_backend_error(self):
        def runner(*args, **kwargs):
            raise subprocess.TimeoutExpired(args[0], kwargs.get("timeout"))
        with self.assertRaises(BackendError):
            RootBackend(runner=runner).disable("com.example.app")

    def test_enable_rejects_invalid_package(self):
        backend = RootBackend(runner=lambda *a, **k: FakeResult())
        with self.assertRaises(ValueError):
            backend.enable("com.example.app;reboot")

    def test_shizuku_is_explicitly_unavailable_without_bridge(self):
        backend = ShizukuBackend()
        self.assertFalse(backend.available())
        self.assertIn("bridge", backend.status())


if __name__ == "__main__":
    unittest.main()
