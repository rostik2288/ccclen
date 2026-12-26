import unittest

from cleaner_core import (
    classify_package,
    is_system_application,
    matches_filter,
)


class CleanerCoreTests(unittest.TestCase):
    def test_factory_system_app_flag(self):
        self.assertTrue(is_system_application(1))

    def test_updated_system_app_flag_is_still_system(self):
        self.assertTrue(is_system_application(128))
        self.assertTrue(is_system_application(1 | 128))

    def test_regular_user_app_is_not_system(self):
        self.assertFalse(is_system_application(0))

    def test_invalid_flags_are_handled(self):
        self.assertFalse(is_system_application(None))
        self.assertFalse(is_system_application("not-an-int"))

    def test_known_candidate_is_only_advisory_category(self):
        category, note = classify_package("com.facebook.katana", True)
        self.assertEqual(category, "candidate")
        self.assertIn("не удалять автоматически", note)

    def test_system_and_user_classification(self):
        self.assertEqual(classify_package("com.example.system", True)[0], "system")
        self.assertEqual(classify_package("com.example.app", False)[0], "user")

    def test_filter_matching(self):
        app = {"category": "system", "enabled": True}
        self.assertTrue(matches_filter(app, "Все"))
        self.assertTrue(matches_filter(app, "Системные"))
        self.assertFalse(matches_filter(app, "Пользовательские"))
        self.assertFalse(matches_filter(app, "Кандидаты"))
        self.assertFalse(matches_filter(app, "Отключённые"))

    def test_disabled_app_filter(self):
        app = {"category": "system", "enabled": False}
        self.assertTrue(matches_filter(app, "Отключённые"))
        self.assertFalse(matches_filter(app, "Системные"))


if __name__ == "__main__":
    unittest.main()
