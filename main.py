"""Cleaner Android application entry point."""
from kivy.app import App
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

from cleaner_core import classify_package, is_system_application, matches_filter
from privileged import access_status

try:
    from jnius import autoclass
    PythonActivity = autoclass("org.kivy.android.PythonActivity")
    Intent = autoclass("android.content.Intent")
    Uri = autoclass("android.net.Uri")
    ANDROID_AVAILABLE = True
except Exception:
    ANDROID_AVAILABLE = False


def android_activity():
    if not ANDROID_AVAILABLE:
        raise RuntimeError("Android API недоступен вне Android")
    return PythonActivity.mActivity


def scan_installed_apps():
    """Read installed app metadata, including disabled apps. Does not change the device."""
    activity = android_activity()
    pm = activity.getPackageManager()
    installed = pm.getInstalledApplications(0)
    own_package = activity.getPackageName()
    apps = []

    for index in range(installed.size()):
        info = installed.get(index)
        package = str(info.packageName)
        if package == own_package:
            continue

        label = pm.getApplicationLabel(info)
        try:
            label = str(label)
        except Exception:
            label = package

        # Updated factory apps must not be offered as ordinary user apps.
        is_system = is_system_application(info.flags)
        enabled = bool(info.enabled)
        category, note = classify_package(package, is_system)
        apps.append({
            "name": label,
            "package": package,
            "is_system": is_system,
            "enabled": enabled,
            "category": category,
            "note": note,
        })

    return sorted(apps, key=lambda item: item["name"].casefold())


def open_app_settings(package):
    activity = android_activity()
    intent = Intent("android.settings.APPLICATION_DETAILS_SETTINGS")
    intent.setData(Uri.parse("package:" + package))
    activity.startActivity(intent)


def request_user_uninstall(package):
    """Ask Android to show its normal uninstall confirmation for user apps."""
    activity = android_activity()
    intent = Intent(Intent.ACTION_DELETE)
    intent.setData(Uri.parse("package:" + package))
    activity.startActivity(intent)


class CleanerApp(App):
    def build(self):
        self.title = "Cleaner"
        self.apps = []

        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        header = Label(
            text="CLEANER  •  АНАЛИЗ ПРИЛОЖЕНИЙ",
            size_hint_y=None, height=dp(42),
            font_size=sp(18), bold=True,
        )
        root.add_widget(header)

        self.summary = Label(
            text="Сканирование ещё не выполнено",
            size_hint_y=None, height=dp(42), font_size=sp(12),
        )
        root.add_widget(self.summary)

        self.access_label = Label(
            text="Привилегированный доступ: не проверен",
            size_hint_y=None, height=dp(34), font_size=sp(12),
        )
        root.add_widget(self.access_label)
        access_button = Button(
            text="Проверить Root / Shizuku",
            size_hint_y=None, height=dp(42), font_size=sp(13),
        )
        access_button.bind(on_release=lambda *_: self.check_access())
        root.add_widget(access_button)

        self.search = TextInput(
            hint_text="Поиск по названию или package name",
            multiline=False, size_hint_y=None, height=dp(46),
            font_size=sp(15),
        )
        self.search.bind(text=lambda *_: self.render_apps())
        root.add_widget(self.search)

        self.filter = Spinner(
            text="Все",
            values=("Все", "Системные", "Пользовательские", "Кандидаты", "Отключённые"),
            size_hint_y=None, height=dp(44),
        )
        self.filter.bind(text=lambda *_: self.render_apps())
        root.add_widget(self.filter)

        actions = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        scan_button = Button(text="Сканировать", font_size=sp(14))
        scan_button.bind(on_release=lambda *_: self.refresh())
        actions.add_widget(scan_button)
        root.add_widget(actions)

        self.scroll = ScrollView()
        self.list_box = BoxLayout(
            orientation="vertical", size_hint_y=None, spacing=dp(7),
        )
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        self.scroll.add_widget(self.list_box)
        root.add_widget(self.scroll)

        self.refresh()
        return root

    def check_access(self):
        self.access_label.text = "Проверка доступа…"
        try:
            status = access_status()
            self.access_label.text = status["message"]
        except Exception as error:
            self.access_label.text = f"Проверка не удалась: {error}"

    def refresh(self):
        try:
            self.apps = scan_installed_apps()
            system_count = sum(1 for app in self.apps if app["is_system"])
            candidate_count = sum(1 for app in self.apps if app["category"] == "candidate")
            disabled_count = sum(1 for app in self.apps if not app["enabled"])
            self.summary.text = (
                f"Найдено: {len(self.apps)}  •  Системных: {system_count}  "
                f"•  Отключено: {disabled_count}\n"
                f"Кандидатов на проверку: {candidate_count}"
            )
            self.render_apps()
        except Exception as error:
            self.summary.text = "Не удалось получить список приложений"
            self.list_box.clear_widgets()
            self.list_box.add_widget(Label(
                text=f"Ошибка сканирования: {error}",
                size_hint_y=None, height=dp(70),
            ))

    def render_apps(self):
        if not hasattr(self, "list_box"):
            return
        self.list_box.clear_widgets()
        query = self.search.text.strip().casefold()
        selected_filter = self.filter.text

        visible = [
            app for app in self.apps
            if matches_filter(app, selected_filter)
            and (query in app["name"].casefold() or query in app["package"].casefold())
        ]

        if not visible:
            self.list_box.add_widget(Label(
                text="Ничего не найдено",
                size_hint_y=None, height=dp(60),
            ))
            return

        for app in visible:
            card = BoxLayout(
                orientation="vertical", padding=dp(8), spacing=dp(4),
                size_hint_y=None, height=dp(132),
            )
            card.add_widget(Label(
                text=f"[b]{app['name']}[/b]",
                markup=True, halign="left", valign="middle",
                size_hint_y=None, height=dp(28), font_size=sp(15),
            ))
            state = "Включено" if app["enabled"] else "Отключено"
            card.add_widget(Label(
                text=f"{app['package']}\n{state} • {app['note']}",
                halign="left", valign="middle",
                size_hint_y=None, height=dp(48), font_size=sp(11),
            ))

            controls = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(6))
            settings_button = Button(text="Управление", font_size=sp(12))
            settings_button.bind(
                on_release=lambda _, package=app["package"]: open_app_settings(package)
            )
            controls.add_widget(settings_button)

            # Updated system apps are classified as system and never get this action.
            if not app["is_system"] and app["enabled"]:
                uninstall_button = Button(text="Удалить…", font_size=sp(12))
                uninstall_button.bind(
                    on_release=lambda _, package=app["package"]: request_user_uninstall(package)
                )
                controls.add_widget(uninstall_button)
            card.add_widget(controls)
            self.list_box.add_widget(card)

    def on_pause(self):
        return True

    def on_resume(self):
        self.refresh()


if __name__ == "__main__":
    CleanerApp().run()
