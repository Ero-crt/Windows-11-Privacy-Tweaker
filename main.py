import ctypes
import os
import sys
import winreg
from dataclasses import dataclass

import customtkinter as ctk

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

HKLM = winreg.HKEY_LOCAL_MACHINE
HKCU = winreg.HKEY_CURRENT_USER

# always use the 64-bit registry view, even under 32-bit python
WOW64 = winreg.KEY_WOW64_64KEY

EDGE = r"SOFTWARE\Policies\Microsoft\Edge"


def reg_get(hive, path, name):
    try:
        with winreg.OpenKey(hive, path, 0, winreg.KEY_QUERY_VALUE | WOW64) as key:
            return winreg.QueryValueEx(key, name)[0]
    except OSError:
        return None


def reg_set(hive, path, name, value):
    with winreg.CreateKeyEx(hive, path, 0, winreg.KEY_SET_VALUE | WOW64) as key:
        winreg.SetValueEx(key, name, 0, winreg.REG_DWORD, value)


def reg_del(hive, path, name):
    try:
        with winreg.OpenKey(hive, path, 0, winreg.KEY_SET_VALUE | WOW64) as key:
            winreg.DeleteValue(key, name)
    except FileNotFoundError:
        pass  # already gone = already default


@dataclass(eq=False)
class Tweak:
    label: str
    note: str
    settings: list  # (hive, key path, value name, value when the tweak is on)
    needs_admin: bool = False


# "off" for every tweak just means deleting the values, so Windows falls back
# to whatever its default is

# helped with AI
TWEAKS = [
    Tweak(
        "Minimize Telemetry",
        "Sets it to 'Required', which is the lowest Home/Pro allow. Needs admin.",
        [(HKLM, r"SOFTWARE\Policies\Microsoft\Windows\DataCollection", "AllowTelemetry", 0)],
        needs_admin=True,
    ),
    Tweak(
        "Disable Bing in Start Menu Search",
        "Start search stops sending what you type to Bing. Might need a sign-out.",
        [(HKCU, r"Software\Policies\Microsoft\Windows\Explorer", "DisableSearchBoxSuggestions", 1)],
    ),
    Tweak(
        "Disable Tailored Experiences & Ad ID",
        "Turns off the advertising ID and the personalized tips.",
        [
            (HKCU, r"Software\Microsoft\Windows\CurrentVersion\AdvertisingInfo", "Enabled", 0),
            (HKCU, r"Software\Microsoft\Windows\CurrentVersion\Privacy", "TailoredExperiencesWithDiagnosticDataEnabled", 0),
        ],
    ),
    Tweak(
        "Hide Copilot Taskbar Button",
        "Only hides the button. Win+C or the Copilot key can still open it.",
        [(HKCU, r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "ShowCopilotButton", 0)],
    ),
    Tweak(
        "Stop Edge Running in Background",
        "Kills startup boost and background mode. Needs admin. Edge will say "
        "'managed by your organization', that's normal.",
        [
            (HKLM, EDGE, "StartupBoostEnabled", 0),
            (HKLM, EDGE, "BackgroundModeEnabled", 0),
        ],
        needs_admin=True,
    ),
    Tweak(
        "Hide Edge Sidebar",
        "Needs admin. Edge can ignore this if you're signed in with a personal Microsoft account.",
        [(HKLM, EDGE, "HubsSidebarEnabled", 0)],
        needs_admin=True,
    ),
]


def apply(tweak):
    for hive, path, name, value in tweak.settings:
        reg_set(hive, path, name, value)


def undo(tweak):
    for hive, path, name, _ in tweak.settings:
        reg_del(hive, path, name)


def is_applied(tweak):
    return all(reg_get(hive, path, name) == value
        for hive, path, name, value in tweak.settings)


class PrivacyApp(ctk.CTk):
    def __init__(self, admin):
        super().__init__()
        self.admin = admin
        self.switches = {}

        self.title("Win11 Privacy Tweaks")
        self.geometry("540x680")
        self.resizable(False, False)

        ctk.CTkLabel(
            self, text="Windows 11 Privacy Tweaks",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(pady=15)

        ctk.CTkLabel(
            self,
            text="Switch on = tweak applied, off = Windows default.\n"
            "Nothing gets removed, it's just registry settings.",
            font=ctk.CTkFont(size=12), text_color="gray75",
        ).pack(pady=(0, 10))

        frame = ctk.CTkScrollableFrame(self, height=330)
        frame.pack(pady=5, padx=20, fill="x")
        for tweak in TWEAKS:
            self.add_switch(frame, tweak)

        ctk.CTkButton(
            self, text="Revert Everything to Windows Default",
            command=self.revert_all, height=35,
            fg_color="#b27b00", hover_color="#8c6000",
        ).pack(pady=10, padx=20, fill="x")

        self.log_box = ctk.CTkTextbox(
            self, width=470, height=130,
            font=ctk.CTkFont(family="Consolas", size=11),
        )
        self.log_box.pack(pady=10)
        self.log_box.configure(state="disabled")

        if admin:
            self.log("[INFO] running as admin")
        else:
            self.log("[WARN] not admin, telemetry + Edge tweaks are greyed out")

        self.refresh()

    def add_switch(self, parent, tweak):
        sw = ctk.CTkSwitch(parent, text=tweak.label, command=lambda: self.toggle(tweak))
        sw.pack(anchor="w", padx=15, pady=(12, 0))

        ctk.CTkLabel(
            parent, text=tweak.note, font=ctk.CTkFont(size=11),
            text_color="gray70", wraplength=400, justify="left",
        ).pack(anchor="w", padx=15, pady=(0, 6))

        if tweak.needs_admin and not self.admin:
            sw.configure(state="disabled")
        self.switches[tweak.label] = sw

    def log(self, msg):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def run(self, desc, action):
        try:
            action()
            self.log(f"[OK] {desc}")
        except OSError as e:
            self.log(f"[ERR] {desc}: {e}")

    def toggle(self, tweak):
        if self.switches[tweak.label].get():
            self.run(f"{tweak.label} applied", lambda: apply(tweak))
        else:
            self.run(f"{tweak.label} back to default", lambda: undo(tweak))
        self.refresh()  # re-read the registry so the switch shows what's really set

    def revert_all(self):
        self.log("[*] reverting everything...")
        for tweak in TWEAKS:
            if tweak.needs_admin and not self.admin:
                self.log(f"[SKIP] {tweak.label} (needs admin)")
                continue
            self.run(f"{tweak.label} reverted", lambda t=tweak: undo(t))
        self.refresh()

    def refresh(self):
        for tweak in TWEAKS:
            sw = self.switches[tweak.label]
            if is_applied(tweak):
                sw.select()
            else:
                sw.deselect()


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False

# helped with AI
if __name__ == "__main__":
    admin = is_admin()

    if not admin:
        # ask for elevation; if they hit "No" on the UAC prompt we just
        # carry on without admin
        script = os.path.abspath(sys.argv[0])
        res = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, f'"{script}"', None, 1)
        if res > 32:
            sys.exit(0)

    PrivacyApp(admin).mainloop()
