"""Core logic for Cleaner. Kept independent from Android and Kivy for testing."""

# These are review candidates only. Their presence does NOT mean that removal is safe.
KNOWN_CANDIDATES = {
    "com.facebook.katana",
    "com.facebook.system",
    "com.facebook.appmanager",
    "com.facebook.services",
    "com.netflix.mediaclient",
    "com.netflix.partner.activation",
    "com.linkedin.android",
    "com.microsoft.skydrive",
    "com.google.android.videos",
    "com.google.android.apps.tachyon",
    "flipboard.boxer.app",
    "com.booking",
    "com.huawei.tips",
    "com.huawei.hifolder",
    "com.huawei.himovie.overseas",
    "com.huawei.gameassistant",
}


def classify_package(package_name, is_system):
    """Return a conservative category and a human-readable safety note."""
    if package_name in KNOWN_CANDIDATES:
        return "candidate", "Кандидат на проверку — не удалять автоматически"
    if is_system:
        return "system", "Системное приложение — требуется проверка"
    return "user", "Пользовательское приложение"


def matches_filter(app, selected_filter):
    if selected_filter == "Все":
        return True
    mapping = {
        "Системные": "system",
        "Пользовательские": "user",
        "Кандидаты": "candidate",
    }
    return app["category"] == mapping.get(selected_filter)
