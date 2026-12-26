import unittest
from privileged import validate_package_name, RootBackend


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

    def test_disable_uses_fixed_pm_action(self):
        calls = []
        def runner(args, **kwargs):
            calls.append(args)
            return FakeResult(stdout="new state: disabled-user")
        RootBackend(runner=runner).disable("com.example.app")
        self.assertEqual(calls[0][2], "pm disable-user --user 0 com.example.app")

    def test_enable_rejects_invalid_package(self):
        backend = RootBackend(runner=lambda *a, **k: FakeResult())
        with self.assertRaises(ValueError):
            backend.enable("com.example.app;reboot")


if __name__ == "__main__":
    unittest.main()
