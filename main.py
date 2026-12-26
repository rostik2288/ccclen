from kivy.app import App
from kivy.metrics import dp, sp
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from jnius import autoclass

activity = autoclass("org.kivy.android.PythonActivity").mActivity
Intent = autoclass("android.content.Intent")
Settings = autoclass("android.provider.Settings")
Uri = autoclass("android.net.Uri")

# Предустановленный "шлак", который обычно можно отключить без последствий.
# Добавляй сюда только то, в чём уверен.
JUNK = {
    "com.facebook.katana", "com.facebook.system",
    "com.facebook.appmanager", "com.facebook.services",
    "com.netflix.mediaclient", "com.netflix.partner.activation",
    "com.linkedin.android", "com.microsoft.skydrive",
    "com.google.android.videos", "com.google.android.apps.tachyon",
    "flipboard.boxer.app", "com.booking",
    # Honor / Huawei (EMUI)
    "com.huawei.tips", "com.huawei.hifolder",
    "com.huawei.himovie.overseas", "com.huawei.gameassistant",
}


def load_apps():
    pm = activity.getPackageManager()
    found = pm.getInstalledApplications(0)
    result = []
    for i in range(found.size()):
        info = found.get(i)
        package = info.packageName
        if package == activity.getPackageName() or not info.enabled:
            continue
        label = pm.getApplicationLabel(info)
        if not isinstance(label, str):
            label = label.toString()
        if package in JUNK:
            group, mark = 0, "МОЖНО УБРАТЬ"
        elif info.flags & 1:  # FLAG_SYSTEM
            group, mark = 2, "системное, осторожно"
        else:
            group, mark = 1, "установленное"
        result.append((group, label.lower(), label, package, mark))
    return sorted(result)


def open_settings(package):
    action = Settings.ACTION_APPLICATION_DETAILS_SETTINGS
    activity.startActivity(Intent(action, Uri.parse("package:" + package)))


class CleanerApp(App):
    def build(self):
        self.grid = GridLayout(cols=1, size_hint_y=None, spacing=dp(4))
        self.grid.bind(minimum_height=self.grid.setter("height"))
        scroll = ScrollView()
        scroll.add_widget(self.grid)
        self.refresh()
        return scroll

    def refresh(self):
        self.grid.clear_widgets()
        for _, _, label, package, mark in load_apps():
            button = Button(
                text=f"{label}  ({mark})\n{package}",
                size_hint_y=None, height=dp(72), font_size=sp(14),
                halign="center",
            )
            button.bind(on_release=lambda _, p=package: open_settings(p))
            self.grid.add_widget(button)

    def on_pause(self):
        return True

    def on_resume(self):
        self.refresh()


CleanerApp().run()
