"""
Zapret Launcher v9
• Кастомный titlebar (без белой полоски Windows)
• Три дизайна оформления: Dashboard / macOS Glass / Dark Tech
• Живое переключение оформления и цветовой темы
• Смарт-кнопки: Запустить/Остановить (глобально), Добавить/Убрать из избранного (контекстно)
• Переключение языка RU/EN без перезапуска
• Окно рекламы (placeholder)
• Трей, настройки, компактный режим, PID
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, colorchooser
import subprocess, threading, queue, os, sys, json, ctypes, re, webbrowser
from pathlib import Path

try:
    from PIL import Image, ImageDraw
    import pystray
    HAS_TRAY = True
except ImportError:
    HAS_TRAY = False

# ═══════════════════════════════════════════════════════════════
#  ЛОКАЛИЗАЦИЯ
# ═══════════════════════════════════════════════════════════════

STRINGS = {
    "ru": {
        "title_main": "ZAPRET", "title_sub": " LAUNCHER",
        "admin_yes": "● ADMIN", "admin_no": "● USER",
        "tab_scripts": "Скрипты", "tab_lists": "Списки",
        "scripts_header": "СКРИПТЫ",
        "section_fav": "ИЗБРАННОЕ", "section_all": "ВСЕ СКРИПТЫ",
        "no_results": "Ничего не найдено",
        "no_dir": "Выберите папку zapret",
        "det_placeholder": "Выберите скрипт",
        "det_hint": "Нажмите на скрипт слева для просмотра информации.",
        # Смарт-кнопки
        "btn_run":    "▶  Запустить",
        "btn_stop":   "■  Остановить",
        "btn_fav":    "★  В избранное",
        "btn_unfav":  "✕  Убрать из избр.",
        "btn_open":   "⊞  Открыть файл",
        "status_running": "● Запущен",
        "status_other":   "● Активен (другой)",
        "status_stopped": "○ Не запущен",
        # Шапка кнопки
        "hdr_theme":    "◈ Тема",
        "hdr_settings": "⚙ Настройки",
        "hdr_folder":   "⊞ Папка",
        "hdr_ads":      "📢 Реклама",
        # Навигация
        "nav_scripts": "Скрипты",
        "nav_lists":   "Списки",
        # Списки
        "files_header": "ФАЙЛЫ",
        "editor_header": "РЕДАКТОР",
        "no_file_sel": "— файл не выбран",
        "btn_save":   "✓ Сохранить  Ctrl+S",
        "btn_reload": "↺ Перезагрузить",
        # Статус
        "indicator_off":   "○ не запущено",
        "status_ready":    "Готов",
        "status_no_dir":   "Папка zapret не выбрана — нажмите ⊞ Папка",
        "status_loaded":   "Загружено {bat} скриптов, {lst} списков",
        "status_opened":   "Открыт: {name}  ({lines} строк)",
        "status_saved":    "Сохранено: {name}  ({lines} строк)",
        "status_launching":"Запускаю {name}...",
        "status_stopping": "Останавливаю...",
        # Контекстное меню
        "ctx_run":  "▶  Запустить",
        "ctx_stop": "■  Остановить",
        "ctx_fav":  "★  Избранное / убрать",
        "ctx_open": "⊞  Открыть файл",
        # Диалоги
        "dlg_no_file_t": "Нет файла",
        "dlg_no_file_m": "Выберите файл слева.",
        "dlg_save_err_t": "Ошибка сохранения",
        "dlg_folder_title": "Папка zapret",
        # Настройки
        "settings_title": "Настройки",
        "settings_hdr":   "⚙  НАСТРОЙКИ",
        "settings_hint":  "Изменения применяются сразу",
        "s_section_ui":       "ИНТЕРФЕЙС",
        "s_section_behavior": "ПОВЕДЕНИЕ",
        "s_section_general":  "ОСНОВНЫЕ",
        "s_lang":         "Язык / Language",
        "s_skin":         "Оформление",
        "s_skin_desc":    "Визуальный стиль интерфейса",
        "s_tray_close":   "Сворачивать в трей при закрытии",
        "s_tray_desc":    "Процесс продолжит работу в фоне",
        "s_compact":      "Компактный режим",
        "s_compact_desc": "Уменьшенные отступы в списке",
        "s_autosel":      "Запоминать выбранный скрипт",
        "s_autosel_desc": "Восстанавливать выбор после смены темы",
        "s_show_pid":     "Показывать PID процесса",
        "s_show_pid_desc":"Отображать PID winws.exe в статусбаре",
        "s_close":        "Закрыть",
        # Тема
        "theme_title":  "Цветовая тема",
        "theme_hdr":    "◈  ЦВЕТОВАЯ ТЕМА",
        "theme_hint":   "Клик — применить сразу",
        "theme_custom": "КАСТОМНЫЕ ЦВЕТА",
        "theme_active": "✓ активна",
        "theme_close":  "Закрыть",
        "color_bg": "Фон", "color_panel": "Панель", "color_field": "Поля",
        "color_accent": "Акцент", "color_text": "Текст",
        "color_success": "Актив", "color_danger": "Стоп", "color_warn": "Изб.",
        # Трей
        "tray_show": "Показать", "tray_stop": "Стоп", "tray_quit": "Выход",
        # Реклама
        "ads_title": "Реклама",
        "ads_hdr":   "📢  ПАРТНЁРЫ",
        "ads_empty": "Здесь будет реклама",
        "ads_close": "Закрыть",
        # Скины
        "skin_dashboard": "Dashboard",
        "skin_macos":     "macOS Glass",
        "skin_darktech":  "Dark Tech",
        "skin_dashboard_desc": "Боковая панель · Карточки",
        "skin_macos_desc":     "Стекло · Радиальные фоны · Apple",
        "skin_darktech_desc":  "Тёмный · Минималистичный",
    },
    "en": {
        "title_main": "ZAPRET", "title_sub": " LAUNCHER",
        "admin_yes": "● ADMIN", "admin_no": "● USER",
        "tab_scripts": "Scripts", "tab_lists": "Lists",
        "scripts_header": "SCRIPTS",
        "section_fav": "FAVORITES", "section_all": "ALL SCRIPTS",
        "no_results": "Nothing found",
        "no_dir": "Select zapret folder",
        "det_placeholder": "Select a script",
        "det_hint": "Click a script on the left to see details.",
        "btn_run":    "▶  Run",
        "btn_stop":   "■  Stop",
        "btn_fav":    "★  Add favorite",
        "btn_unfav":  "✕  Remove fav",
        "btn_open":   "⊞  Open file",
        "status_running": "● Running",
        "status_other":   "● Active (other)",
        "status_stopped": "○ Not running",
        "hdr_theme":    "◈ Theme",
        "hdr_settings": "⚙ Settings",
        "hdr_folder":   "⊞ Folder",
        "hdr_ads":      "📢 Ads",
        "nav_scripts": "Scripts",
        "nav_lists":   "Lists",
        "files_header": "FILES",
        "editor_header": "EDITOR",
        "no_file_sel": "— no file selected",
        "btn_save":   "✓ Save  Ctrl+S",
        "btn_reload": "↺ Reload",
        "indicator_off":    "○ not running",
        "status_ready":     "Ready",
        "status_no_dir":    "Zapret folder not selected — click ⊞ Folder",
        "status_loaded":    "Loaded {bat} scripts, {lst} lists",
        "status_opened":    "Opened: {name}  ({lines} lines)",
        "status_saved":     "Saved: {name}  ({lines} lines)",
        "status_launching": "Launching {name}...",
        "status_stopping":  "Stopping...",
        "ctx_run":  "▶  Run",
        "ctx_stop": "■  Stop",
        "ctx_fav":  "★  Toggle favorite",
        "ctx_open": "⊞  Open file",
        "dlg_no_file_t": "No file",
        "dlg_no_file_m": "Select a file on the left.",
        "dlg_save_err_t": "Save error",
        "dlg_folder_title": "Zapret folder",
        "settings_title": "Settings",
        "settings_hdr":   "⚙  SETTINGS",
        "settings_hint":  "Changes apply immediately",
        "s_section_ui":       "INTERFACE",
        "s_section_behavior": "BEHAVIOR",
        "s_section_general":  "GENERAL",
        "s_lang":         "Language / Язык",
        "s_skin":         "Interface skin",
        "s_skin_desc":    "Visual style of the app",
        "s_tray_close":   "Minimize to tray on close",
        "s_tray_desc":    "Process keeps running in background",
        "s_compact":      "Compact mode",
        "s_compact_desc": "Reduced padding in script list",
        "s_autosel":      "Remember selected script",
        "s_autosel_desc": "Restore selection after theme change",
        "s_show_pid":     "Show process PID",
        "s_show_pid_desc":"Display winws.exe PID in status",
        "s_close":        "Close",
        "theme_title":  "Color Theme",
        "theme_hdr":    "◈  COLOR THEME",
        "theme_hint":   "Click to apply immediately",
        "theme_custom": "CUSTOM COLORS",
        "theme_active": "✓ active",
        "theme_close":  "Close",
        "color_bg": "BG", "color_panel": "Panel", "color_field": "Field",
        "color_accent": "Accent", "color_text": "Text",
        "color_success": "Active", "color_danger": "Stop", "color_warn": "Fav",
        "tray_show": "Show", "tray_stop": "Stop", "tray_quit": "Quit",
        "ads_title": "Ads",
        "ads_hdr":   "📢  PARTNERS",
        "ads_empty": "Ads will appear here",
        "ads_close": "Close",
        "skin_dashboard": "Dashboard",
        "skin_macos":     "macOS Glass",
        "skin_darktech":  "Dark Tech",
        "skin_dashboard_desc": "Sidebar · Cards",
        "skin_macos_desc":     "Glass · Radial bg · Apple",
        "skin_darktech_desc":  "Dark · Minimalist",
    },
}

def _lum(c):
    try: r,g,b=int(c[1:3],16),int(c[3:5],16),int(c[5:7],16); return 0.299*r+0.587*g+0.114*b
    except: return 128

def _fg(c): return "#ffffff" if _lum(c)<140 else "#111111"

def _dim(c, f=0.82):
    try:
        r,g,b=int(c[1:3],16),int(c[3:5],16),int(c[5:7],16)
        return f"#{int(r*f):02x}{int(g*f):02x}{int(b*f):02x}"
    except: return c

def _t(T, k, v=None): return T.get(k, v)

# ═══════════════════════════════════════════════════════════════
#  ЦВЕТОВЫЕ ТЕМЫ
# ═══════════════════════════════════════════════════════════════

PRESETS = {
    "Obsidian": {
        "emoji":"⚫","desc":"Чёрный · Абсолютный",
        "swatch_bg":"#0a0a0a","swatch_ac":"#e8e8e8",
        "theme":{
            "bg":"#0a0a0a","bg2":"#131313","bg3":"#1c1c1c",
            "accent":"#e8e8e8","accent2":"#ffffff",
            "text":"#eaeaea","dim":"#666666",
            "success":"#22c55e","danger":"#ef4444","warning":"#f59e0b",
            "border":"#2b2b2b","border2":"#3a3a3a",
        },
    },
    "Slate": {
        "emoji":"⚙","desc":"Тёмно-серый · Индастриал",
        "swatch_bg":"#1a1a1a","swatch_ac":"#a3a3a3",
        "theme":{
            "bg":"#1a1a1a","bg2":"#222222","bg3":"#2b2b2b",
            "accent":"#a3a3a3","accent2":"#c7c7c7",
            "text":"#e0e0e0","dim":"#6b6b6b",
            "success":"#22c55e","danger":"#f43f5e","warning":"#f59e0b",
            "border":"#333333","border2":"#404040",
        },
    },
    "Ash": {
        "emoji":"🌫","desc":"Серый · Нейтральный",
        "swatch_bg":"#3a3a3a","swatch_ac":"#d4d4d4",
        "theme":{
            "bg":"#3a3a3a","bg2":"#454545","bg3":"#505050",
            "accent":"#d4d4d4","accent2":"#ffffff",
            "text":"#f0f0f0","dim":"#9a9a9a",
            "success":"#34d399","danger":"#f87171","warning":"#fbbf24",
            "border":"#5a5a5a","border2":"#686868",
        },
    },
    "Paper": {
        "emoji":"⚪","desc":"Белый · Минимализм",
        "swatch_bg":"#f5f5f5","swatch_ac":"#333333",
        "theme":{
            "bg":"#f5f5f5","bg2":"#ebebeb","bg3":"#ffffff",
            "accent":"#333333","accent2":"#1a1a1a",
            "text":"#151515","dim":"#8a8a8a",
            "success":"#059669","danger":"#dc2626","warning":"#d97706",
            "border":"#d8d8d8","border2":"#c8c8c8",
        },
    },
}

SKINS = ["dashboard", "macos", "darktech"]

DEFAULT_THEME = PRESETS["Obsidian"]["theme"].copy()
CONFIG_FILE   = Path(os.getenv("APPDATA",".")) / "ZapretLauncher" / "config.json"
DEFAULT_CONFIG = {
    "theme": DEFAULT_THEME.copy(), "preset": "Obsidian",
    "zapret_dir": "", "favorites": [], "tray_on_close": True,
    "language": "ru", "compact_mode": False,
    "remember_script": True, "show_pid": False,
    "skin": "dashboard",
}

BAT_INFO = {
    "general.bat":                      ("General",        "⚡","#4f8ef7","TCP Split — базовая фрагментация пакетов для обхода DPI провайдера."),
    "general (ALT).bat":                ("ALT",            "🔀","#6366f1","TCP Split Alt — другие смещения фрагментации, если General не работает."),
    "general (ALT2).bat":               ("ALT 2",          "🔁","#8b5cf6","TCP Split + изменение TTL. Второй вариант параметров."),
    "general (ALT3).bat":               ("ALT 3",          "🌀","#a855f7","Multi-method — комбинирует несколько методов обфускации одновременно."),
    "general (ALT4).bat":               ("ALT 4",          "🔃","#7c3aed","Low MTU Split — агрессивная фрагментация с уменьшенным MTU."),
    "general (ALT5).bat":               ("ALT 5",          "💫","#6d28d9","TLS Fragment — фрагментация TLS ClientHello для обхода SNI-инспекции."),
    "general (ALT6).bat":               ("ALT 6",          "⚙","#5b21b6","DPI Bypass — фрагментация + TTL, против глубокой инспекции пакетов."),
    "general (ALT7).bat":               ("ALT 7",          "🌐","#4338ca","YouTube Opt — специфические параметры под видеопоток YouTube."),
    "general (ALT8).bat":               ("ALT 8",          "💬","#3730a3","Discord Opt — обфускация UDP/QUIC, оптимизировано под Discord."),
    "general (ALT9).bat":               ("ALT 9",          "🚀","#1d4ed8","High Perf — лёгкая фрагментация с минимальными задержками."),
    "general (ALT10).bat":              ("ALT 10",         "🔥","#2563eb","TCP Desync — фейковые сегменты с неверной контрольной суммой."),
    "general (ALT11).bat":              ("ALT 11",         "⭐","#1e40af","TCP Disorder — перестановка порядка TCP-сегментов, обманывает DPI."),
    "general (FAKE TLS AUTO).bat":      ("FAKE TLS AUTO",  "🎭","#047857","Fake TLS SNI — подмена SNI в TLS ClientHello на разрешённый домен."),
    "general (FAKE TLS AUTO ALT).bat":  ("FAKE TLS ALT",   "🎪","#065f46","Fake TLS Alt — другие домены-заглушки для SNI-подмены."),
    "general (FAKE TLS AUTO ALT2).bat": ("FAKE TLS ALT 2", "🎨","#064e3b","Fake TLS + случайные задержки пакетов (jitter)."),
    "general (FAKE TLS AUTO ALT3).bat": ("FAKE TLS ALT 3", "🔮","#14532d","Fake TLS + фрагментация — максимальная эффективность."),
    "general (SIMPLE FAKE).bat":        ("SIMPLE FAKE",    "🎯","#78350f","Simple Fake — фиксированный пакет-приманка, стабильная работа."),
    "general (SIMPLE FAKE ALT).bat":    ("SIMPLE FAKE ALT","🏹","#92400e","Simple Fake Alt — иные параметры пакета-приманки."),
    "general (SIMPLE FAKE ALT2).bat":   ("SIMPLE FAKE ALT2","🗝","#7c2d12","Simple Fake Alt2 — увеличенный фейковый пакет для современных DPI."),
}

LIST_INFO = {
    "list-general.txt":       "Основной список доменов для обхода",
    "list-general-user.txt":  "Ваши домены (пользовательский)",
    "list-google.txt":        "Домены Google / YouTube",
    "list-exclude.txt":       "Исключения (системный)",
    "list-exclude-user.txt":  "Ваши исключения",
    "ipset-all.txt":          "IP-адреса для обхода",
    "ipset-exclude.txt":      "IP исключения (системный)",
    "ipset-exclude-user.txt": "Ваши IP исключения",
}

# ═══════════════════════════════════════════════════════════════
#  УТИЛИТЫ
# ═══════════════════════════════════════════════════════════════

def is_admin():
    try: return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except: return False

def relaunch_as_admin():
    params = " ".join(f'"{a}"' for a in sys.argv)
    ctypes.windll.shell32.ShellExecuteW(None,"runas",sys.executable,params,None,1)
    sys.exit(0)

def load_config():
    cfg = {}
    for k,v in DEFAULT_CONFIG.items():
        cfg[k] = v.copy() if isinstance(v,dict) else v
    if CONFIG_FILE.exists():
        try:
            saved = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            pn = saved.get("preset","Obsidian")
            if pn in PRESETS: cfg["theme"] = dict(PRESETS[pn]["theme"])
            cfg["theme"].update(saved.get("theme",{}))
            for k in ("zapret_dir","favorites","tray_on_close","preset",
                      "language","compact_mode","remember_script","show_pid","skin"):
                if k in saved: cfg[k] = saved[k]
        except: pass
    return cfg

def save_config(cfg):
    CONFIG_FILE.parent.mkdir(parents=True,exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding="utf-8")

def parse_bat_args(bat_path, zapret_dir):
    try:
        content = bat_path.read_text(encoding="utf-8",errors="replace")
        bin_dir   = str(zapret_dir/"bin")+"\\"
        lists_dir = str(zapret_dir/"lists")+"\\"
        gff = zapret_dir/"utils"/"game_filter.enabled"
        if gff.exists():
            mode = gff.read_text().strip().lower()
            if mode=="all":   gft=gfu="1024-65535"
            elif mode=="tcp": gft="1024-65535";gfu="12"
            else:             gft="12";gfu="1024-65535"
        else: gft=gfu="12"
        cj = re.sub(r'\s*\^\s*\r?\n',' ',content)
        m = re.search(r'start\s+"[^"]*"\s+/min\s+"[^"]*winws\.exe"\s+(.*)',cj,re.IGNORECASE)
        if not m: return None
        ar = m.group(1).strip()
        ar = ar.replace('%BIN%',bin_dir).replace('%LISTS%',lists_dir)
        ar = ar.replace('%GameFilterTCP%',gft).replace('%GameFilterUDP%',gfu)
        ar = ar.replace('^!','!').replace('^','')
        toks=[]; cur=""; inq=False
        for c in ar:
            if c=='"': inq=not inq
            elif c==' ' and not inq:
                if cur: toks.append(cur); cur=""
            else: cur+=c
        if cur: toks.append(cur)
        return toks if toks else None
    except: return None

# ═══════════════════════════════════════════════════════════════
#  МЕНЕДЖЕР ПРОЦЕССОВ
# ═══════════════════════════════════════════════════════════════

class ProcessManager:
    def __init__(self):
        self._lock=threading.Lock(); self._proc=None
        self._active=None; self._zapret_dir=None

    def set_dir(self,d): self._zapret_dir=Path(d) if d else None

    @property
    def active(self):
        with self._lock: return self._active

    def is_running(self):
        with self._lock: return self._proc is not None and self._proc.poll() is None

    def pid(self):
        with self._lock:
            if self._proc and self._proc.poll() is None: return self._proc.pid
        return None

    def start(self,bat_path):
        with self._lock:
            if not self._zapret_dir: return False,"Папка zapret не выбрана"
            winws=self._zapret_dir/"bin"/"winws.exe"
            if not winws.exists(): return False,f"winws.exe не найден: {winws}"
            args=parse_bat_args(bat_path,self._zapret_dir)
            if args is None: return False,f"Не удалось прочитать аргументы из {bat_path.name}"
            self._do_stop()
            si=subprocess.STARTUPINFO()
            si.dwFlags|=subprocess.STARTF_USESHOWWINDOW
            si.wShowWindow=subprocess.SW_HIDE
            try:
                self._proc=subprocess.Popen(
                    [str(winws)]+args,startupinfo=si,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                    stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,cwd=str(self._zapret_dir/"bin"))
                self._active=bat_path.name
                return True,f"Запущен: {bat_path.name} (PID {self._proc.pid})"
            except Exception as e: return False,f"Ошибка запуска winws.exe: {e}"

    def stop(self):
        with self._lock: return self._do_stop()

    def _do_stop(self):
        name=self._active; self._active=None
        if self._proc:
            if self._proc.poll() is None:
                try: self._proc.terminate(); self._proc.wait(timeout=3)
                except:
                    try: self._proc.kill()
                    except: pass
            self._proc=None
        return True,(f"Остановлен: {name}" if name else "Не было запущено")

# ═══════════════════════════════════════════════════════════════
#  ПРИЛОЖЕНИЕ
# ═══════════════════════════════════════════════════════════════

class App:
    def __init__(self):
        self.cfg  = load_config()
        self.T    = self.cfg["theme"]
        self.lang = self.cfg.get("language","ru")
        self.skin = self.cfg.get("skin","dashboard")
        self.pm   = ProcessManager()
        self.pm.set_dir(self.cfg.get("zapret_dir",""))
        self._q   = queue.Queue()
        self.bat_files=[]; self.list_files=[]
        self.selected_bat=None; self._tray=None; self.current_list=None
        self._maximized=False; self._drag_x=0; self._drag_y=0
        self._build_root(); self._build_ui(); self._scan(); self._tick()

    # ── helpers ─────────────────────────────────────────────
    def s(self,key,**kw):
        t=STRINGS.get(self.lang,STRINGS["ru"]).get(key,key)
        return t.format(**kw) if kw else t

    def _rebuild(self):
        pb=self.selected_bat; pl=self.current_list
        if pl:
            try: pl.write_text(self.list_editor.get("1.0","end-1c"),encoding="utf-8")
            except: pass
        for w in self.root.winfo_children(): w.destroy()
        self.root.configure(bg=self.T["bg"])
        self._build_ui(); self._scan()
        if pb and self.cfg.get("remember_script",True):
            m=next((f for f in self.bat_files if f.name==pb.name),None)
            if m: self._select(m)
        if pl and pl.exists(): self._load_list(pl)

    # ── ROOT ────────────────────────────────────────────────
    def _build_root(self):
        self.root=tk.Tk()
        self.root.title("Zapret Launcher")
        self.root.overrideredirect(True)   # убираем системный titlebar
        self.root.geometry("1240x800")
        self.root.minsize(1000,640)
        self.root.configure(bg=self.T["bg"])
        self.root.protocol("WM_DELETE_WINDOW",self._on_close)

    def _start_drag(self,e):
        if self._maximized: return
        self._drag_x=e.x_root-self.root.winfo_x()
        self._drag_y=e.y_root-self.root.winfo_y()

    def _do_drag(self,e):
        if self._maximized: return
        self.root.geometry(f"+{e.x_root-self._drag_x}+{e.y_root-self._drag_y}")

    def _toggle_max(self):
        if self._maximized:
            self.root.geometry("1240x800"); self._maximized=False
        else:
            w=self.root.winfo_screenwidth(); h=self.root.winfo_screenheight()
            self.root.geometry(f"{w}x{h}+0+0"); self._maximized=True

    # ── КАСТОМНЫЙ TITLEBAR ──────────────────────────────────
    def _build_titlebar(self):
        T=self.T
        tb=tk.Frame(self.root,bg=T["bg2"],height=40)
        tb.pack(fill="x"); tb.pack_propagate(False)

        # Тонкая нижняя акцентная линия
        tk.Frame(self.root,bg=T["accent"],height=2).pack(fill="x")

        # Логотип / drag-зона
        logo=tk.Frame(tb,bg=T["bg2"])
        logo.pack(side="left",padx=14,fill="y")
        tk.Label(logo,text="⚡",font=("Segoe UI Emoji",13),
            fg=T["accent"],bg=T["bg2"]).pack(side="left")
        tk.Label(logo,text=" ZAPRET",font=("Consolas",11,"bold"),
            fg=T["accent"],bg=T["bg2"]).pack(side="left")
        tk.Label(logo,text=" LAUNCHER",font=("Consolas",11),
            fg=_t(T,"accent2",T["accent"]),bg=T["bg2"]).pack(side="left")

        # Admin badge
        ac=T["success"] if is_admin() else T["warning"]
        tk.Label(tb,text=self.s("admin_yes" if is_admin() else "admin_no"),
            font=("Consolas",8,"bold"),fg=ac,bg=T["bg2"]).pack(side="left",padx=8)

        # Window controls (правая сторона) — кастомные под тему
        wc=tk.Frame(tb,bg=T["bg2"]); wc.pack(side="right")

        def _wbtn(text,cmd,hover_bg,hover_fg="#fff"):
            b=tk.Button(wc,text=text,command=cmd,bg=T["bg2"],
                fg=T["dim"],relief="flat",font=("Consolas",12),
                cursor="hand2",bd=0,highlightthickness=0,padx=14,pady=0,
                activebackground=hover_bg,activeforeground=hover_fg)
            b.pack(side="right",fill="y")
            return b

        def do_min():
            self.root.overrideredirect(False); self.root.iconify()
            def restore(e=None):
                self.root.overrideredirect(True); self.root.deiconify()
                self.root.bind("<Map>",None)
            self.root.bind("<Map>",restore)

        _wbtn("✕",self._on_close,T["danger"])
        _wbtn("□",self._toggle_max,T["bg3"],T["text"])
        _wbtn("−",do_min,T["bg3"],T["text"])

        # Разделитель между controls и остальными кнопками шапки
        tk.Frame(wc,bg=T["border"],width=1).pack(side="right",fill="y",pady=8)

        # Кнопки действий в titlebar (справа от разделителя)
        hdr_actions=[
            ("hdr_folder",   self._choose_dir,   T["dim"]),
            ("hdr_settings", self._open_settings, T["dim"]),
            ("hdr_theme",    self._open_theme,    T["accent"]),
            ("hdr_ads",      self._open_ads,      T["dim"]),
        ]
        for key,cmd,fc in hdr_actions:
            b=tk.Button(wc,text=self.s(key),command=cmd,
                bg=T["bg2"],fg=fc,relief="flat",
                font=("Consolas",9,"bold"),cursor="hand2",
                bd=0,highlightthickness=0,padx=12,pady=0,
                activebackground=T["bg3"],activeforeground=fc)
            b.pack(side="right",fill="y")

        # Перетаскивание через titlebar
        for w in (tb,logo):
            w.bind("<ButtonPress-1>",self._start_drag)
            w.bind("<B1-Motion>",self._do_drag)
            w.bind("<Double-Button-1>",lambda e: self._toggle_max())

    # ── MAIN UI DISPATCHER ──────────────────────────────────
    def _build_ui(self):
        self._build_titlebar()
        skin=self.cfg.get("skin","dashboard")
        if skin=="macos":    self._build_skin_macos()
        elif skin=="darktech": self._build_skin_darktech()
        else:                self._build_skin_dashboard()

    # ════════════════════════════════════════════════════════
    #  SKIN 1: DASHBOARD
    # ════════════════════════════════════════════════════════
    def _build_skin_dashboard(self):
        T=self.T
        root_pane=tk.Frame(self.root,bg=T["bg"])
        root_pane.pack(fill="both",expand=True)

        # Sidebar
        sb=tk.Frame(root_pane,bg=T["bg2"],width=220)
        sb.pack(side="left",fill="y"); sb.pack_propagate(False)
        tk.Frame(root_pane,bg=T["border"],width=1).pack(side="left",fill="y")

        # Sidebar: процесс
        pc=tk.Frame(sb,bg=T["bg3"]); pc.pack(fill="x",padx=12,pady=(12,4))
        tk.Frame(pc,bg=T["accent"],height=3).pack(fill="x")
        pi=tk.Frame(pc,bg=T["bg3"]); pi.pack(fill="x",padx=12,pady=10)
        tk.Label(pi,text="ПРОЦЕСС" if self.lang=="ru" else "PROCESS",
            font=("Consolas",7,"bold"),fg=T["dim"],bg=T["bg3"]).pack(anchor="w")
        self.indicator=tk.Label(pi,text=self.s("indicator_off"),
            font=("Consolas",9,"bold"),fg=T["dim"],bg=T["bg3"])
        self.indicator.pack(anchor="w",pady=(4,0))

        tk.Frame(sb,bg=T["border"],height=1).pack(fill="x",padx=12)

        # Nav tabs
        self._active_tab="scripts"
        nav=tk.Frame(sb,bg=T["bg2"]); nav.pack(fill="x",pady=6)
        self._nav_btns={}
        for tid,icon,lkey in [("scripts","⚡","nav_scripts"),("lists","📄","nav_lists")]:
            f=tk.Frame(nav,bg=T["bg2"],cursor="hand2",height=42)
            f.pack(fill="x",pady=1); f.pack_propagate(False)
            strip=tk.Frame(f,bg=T["bg2"],width=4); strip.pack(side="left",fill="y")
            tk.Label(f,text=icon,font=("Segoe UI Emoji",12),fg=T["dim"],bg=T["bg2"]).pack(side="left",padx=(8,4))
            tk.Label(f,text=self.s(lkey),font=("Consolas",10),fg=T["dim"],bg=T["bg2"],anchor="w").pack(side="left",fill="x",expand=True)
            self._nav_btns[tid]=f
            f.bind("<Button-1>",lambda e,t=tid:self._switch_tab(t))
            for c in f.winfo_children(): c.bind("<Button-1>",lambda e,t=tid:self._switch_tab(t))

        # СТОП в сайдбаре
        tk.Frame(sb,bg=T["border"],height=1).pack(fill="x",padx=12,pady=(8,4))
        tk.Button(sb,text="■  СТОП" if self.lang=="ru" else "■  STOP",
            command=self._stop_action,bg=T["bg2"],fg=T["danger"],
            relief="flat",font=("Consolas",9,"bold"),cursor="hand2",
            anchor="w",padx=16,pady=6,bd=0,highlightthickness=0,
            activebackground=T["bg3"],activeforeground=T["danger"]).pack(fill="x")

        # Statusbar снизу сайдбара
        sb_bot=tk.Frame(sb,bg=T["bg2"]); sb_bot.pack(side="bottom",fill="x")
        tk.Frame(sb_bot,bg=T["border"],height=1).pack(fill="x")
        self.status_var=tk.StringVar(value=self.s("status_ready"))
        tk.Label(sb_bot,textvariable=self.status_var,font=("Consolas",7),
            fg=T["dim"],bg=T["bg2"],wraplength=190,justify="left").pack(padx=12,pady=6,anchor="w")

        # Main content
        main=tk.Frame(root_pane,bg=T["bg"]); main.pack(fill="both",expand=True)
        self.content_scripts=tk.Frame(main,bg=T["bg"])
        self.content_lists=tk.Frame(main,bg=T["bg"])
        self._build_scripts_panel(self.content_scripts)
        self._build_lists_panel(self.content_lists)
        self._switch_tab("scripts")

    def _switch_tab(self,tid):
        T=self.T
        self._active_tab=tid
        for t,f in self._nav_btns.items():
            a=(t==tid)
            f.config(bg=T["bg3"] if a else T["bg2"])
            children=f.winfo_children()
            strip=children[0]; strip.config(bg=T["accent"] if a else T["bg2"])
            for c in children[1:]:
                c.config(bg=T["bg3"] if a else T["bg2"],
                         fg=T["accent"] if a else T["dim"])
        self.content_scripts.pack_forget()
        self.content_lists.pack_forget()
        (self.content_scripts if tid=="scripts" else self.content_lists).pack(fill="both",expand=True)

    def _build_scripts_panel(self,parent):
        T=self.T
        # Top bar
        top=tk.Frame(parent,bg=T["bg"],height=52); top.pack(fill="x",padx=20,pady=(14,0)); top.pack_propagate(False)
        tk.Label(top,text=self.s("scripts_header"),font=("Consolas",13,"bold"),fg=T["text"],bg=T["bg"]).pack(side="left",pady=14)
        # Search
        sf=tk.Frame(top,bg=T["bg3"],height=32); sf.pack(side="right",pady=10); sf.pack_propagate(False)
        tk.Label(sf,text="⌕",font=("Consolas",11),fg=T["dim"],bg=T["bg3"]).pack(side="left",padx=(8,0))
        self.filter_var=tk.StringVar()
        self.filter_var.trace_add("write",lambda *_:self._render_bat_list())
        tk.Entry(sf,textvariable=self.filter_var,bg=T["bg3"],fg=T["text"],
            insertbackground=T["accent"],relief="flat",font=("Consolas",10),
            bd=0,highlightthickness=0,width=20).pack(side="left",padx=6)

        pw=tk.PanedWindow(parent,orient="horizontal",bg=T["bg"],sashwidth=5,bd=0,sashrelief="flat")
        pw.pack(fill="both",expand=True,pady=(8,0))

        left=tk.Frame(pw,bg=T["bg"]); pw.add(left,minsize=250)
        self.bat_canvas=tk.Canvas(left,bg=T["bg"],highlightthickness=1,highlightbackground=T["border"],bd=0)
        sc=tk.Scrollbar(left,orient="vertical",command=self.bat_canvas.yview)
        self.bat_inner=tk.Frame(self.bat_canvas,bg=T["bg"])
        self.bat_canvas.configure(yscrollcommand=sc.set)
        sc.pack(side="right",fill="y"); self.bat_canvas.pack(fill="both",expand=True,padx=(20,0))
        wid=self.bat_canvas.create_window((0,0),window=self.bat_inner,anchor="nw")
        self.bat_inner.bind("<Configure>",lambda e:self.bat_canvas.configure(scrollregion=self.bat_canvas.bbox("all")))
        self.bat_canvas.bind("<Configure>",lambda e:self.bat_canvas.itemconfig(wid,width=e.width))
        self.bat_canvas.bind("<MouseWheel>",lambda e:self.bat_canvas.yview_scroll(-1*(e.delta//120),"units"))

        right=tk.Frame(pw,bg=T["bg"]); pw.add(right,minsize=400)
        self._build_detail_dashboard(right)

    def _build_detail_dashboard(self,parent):
        T=self.T; pad=20

        hero=tk.Frame(parent,bg=T["bg2"]); hero.pack(fill="x",padx=pad,pady=(16,0))
        tk.Frame(hero,bg=T["accent"],height=3).pack(fill="x")
        hi=tk.Frame(hero,bg=T["bg2"]); hi.pack(fill="x",padx=16,pady=14)
        ic=tk.Frame(hi,bg=T["bg2"]); ic.pack(side="left")
        bub=tk.Frame(ic,bg=T["bg3"],width=54,height=54); bub.pack(); bub.pack_propagate(False)
        self.det_icon=tk.Label(bub,text="⚡",font=("Segoe UI Emoji",22),fg=T["accent"],bg=T["bg3"])
        self.det_icon.place(relx=0.5,rely=0.5,anchor="center")
        tc=tk.Frame(hi,bg=T["bg2"]); tc.pack(side="left",padx=(14,0),fill="x",expand=True)
        self.det_title=tk.Label(tc,text=self.s("det_placeholder"),font=("Consolas",15,"bold"),fg=T["text"],bg=T["bg2"],anchor="w")
        self.det_title.pack(anchor="w")
        self.det_sub=tk.Label(tc,text="",font=("Consolas",8),fg=T["dim"],bg=T["bg2"],anchor="w")
        self.det_sub.pack(anchor="w",pady=(2,0))
        self.det_status=tk.Label(tc,text="",font=("Consolas",9,"bold"),fg=T["dim"],bg=T["bg2"],anchor="w")
        self.det_status.pack(anchor="w",pady=(3,0))

        dc=tk.Frame(parent,bg=T["bg3"]); dc.pack(fill="x",padx=pad,pady=(10,0))
        self.det_desc=tk.Label(dc,text=self.s("det_hint"),font=("Consolas",10),
            fg=T["dim"],bg=T["bg3"],wraplength=500,justify="left",anchor="w")
        self.det_desc.pack(fill="x",padx=14,pady=10)

        tk.Frame(parent,bg=T["border"],height=1).pack(fill="x",padx=pad,pady=10)
        self._build_action_buttons(parent,pad)

    def _build_action_buttons(self,parent,pad=20):
        """Смарт-кнопки действий."""
        T=self.T
        bf=tk.Frame(parent,bg=T["bg"]); bf.pack(fill="x",padx=pad,pady=4)
        # Кнопка Run/Stop зависит от состояния
        self._btn_runstop=self._action_btn(bf,self._run_action,T["accent"],0)
        self._btn_fav    =self._action_btn(bf,self._toggle_fav,T["warning"],1)
        self._btn_open   =self._action_btn(bf,self._open_bat,T["bg3"],2)
        bf.columnconfigure(0,weight=2); bf.columnconfigure(1,weight=1); bf.columnconfigure(2,weight=1)
        self._update_action_buttons()

    def _action_btn(self,parent,cmd,color,col):
        T=self.T
        try:
            r,g,b=int(color[1:3],16),int(color[3:5],16),int(color[5:7],16)
            fg="#fff" if (0.299*r+0.587*g+0.114*b)<140 else "#111"
        except: fg=T["text"]
        f=tk.Frame(parent,bg=color,cursor="hand2")
        f.grid(row=0,column=col,padx=4,pady=0,sticky="nsew")
        l=tk.Label(f,text="",font=("Consolas",9,"bold"),fg=fg,bg=color,pady=9,padx=10)
        l.pack(fill="x")
        for w in (f,l):
            w.bind("<Button-1>",lambda e,c=cmd:c())
            w.bind("<Enter>",lambda e,fr=f,lbl=l,c=color:(fr.config(bg=_dim(c)),lbl.config(bg=_dim(c))))
            w.bind("<Leave>",lambda e,fr=f,lbl=l,c=color:(fr.config(bg=c),lbl.config(bg=c)))
        return f

    def _update_action_buttons(self):
        """Обновляет тексты смарт-кнопок."""
        T=self.T
        running=self.pm.is_running()
        # Run/Stop: если запущено — показываем СТОП, иначе ЗАПУСТИТЬ
        txt_rs = self.s("btn_stop") if running else self.s("btn_run")
        cmd_rs = self._stop_action if running else self._run_action
        clr_rs = T["danger"] if running else T["accent"]
        try:
            lbl=self._btn_runstop.winfo_children()[0]
            lbl.config(text=txt_rs)
            self._btn_runstop.config(bg=clr_rs); lbl.config(bg=clr_rs,fg=_fg(clr_rs))
            # Перепривязываем
            for w in (self._btn_runstop,lbl):
                w.unbind("<Button-1>"); w.unbind("<Enter>"); w.unbind("<Leave>")
                w.bind("<Button-1>",lambda e,c=cmd_rs:c())
                w.bind("<Enter>",lambda e,fr=self._btn_runstop,lbl=lbl,c=clr_rs:(fr.config(bg=_dim(c)),lbl.config(bg=_dim(c))))
                w.bind("<Leave>",lambda e,fr=self._btn_runstop,lbl=lbl,c=clr_rs:(fr.config(bg=c),lbl.config(bg=c)))
        except: pass

        # Fav кнопка
        fav=self.selected_bat and self.selected_bat.name in self.cfg.get("favorites",[])
        txt_fav = self.s("btn_unfav") if fav else self.s("btn_fav")
        clr_fav = T["dim"] if fav else T["warning"]
        try:
            lbl=self._btn_fav.winfo_children()[0]; lbl.config(text=txt_fav)
            self._btn_fav.config(bg=clr_fav); lbl.config(bg=clr_fav,fg=_fg(clr_fav))
        except: pass

        # Open кнопка
        try:
            lbl=self._btn_open.winfo_children()[0]; lbl.config(text=self.s("btn_open"))
            self._btn_open.config(bg=T["bg3"]); lbl.config(bg=T["bg3"],fg=_fg(T["bg3"]))
        except: pass

    def _build_lists_panel(self,parent):
        T=self.T
        top=tk.Frame(parent,bg=T["bg"],height=52); top.pack(fill="x",padx=20,pady=(14,0)); top.pack_propagate(False)
        tk.Label(top,text=self.s("files_header"),font=("Consolas",13,"bold"),fg=T["text"],bg=T["bg"]).pack(side="left",pady=14)
        pw=tk.PanedWindow(parent,orient="horizontal",bg=T["bg"],sashwidth=5,bd=0,sashrelief="flat")
        pw.pack(fill="both",expand=True,pady=(8,0))
        left=tk.Frame(pw,bg=T["bg"]); pw.add(left,minsize=200)
        self.list_left=tk.Frame(left,bg=T["bg"]); self.list_left.pack(fill="both",expand=True,padx=20)
        right=tk.Frame(pw,bg=T["bg"]); pw.add(right,minsize=400)
        tb=tk.Frame(right,bg=T["bg2"]); tb.pack(fill="x",padx=20)
        tk.Frame(tb,bg=T["accent"],height=3).pack(fill="x")
        tbi=tk.Frame(tb,bg=T["bg2"]); tbi.pack(fill="x",padx=14,pady=8)
        tk.Label(tbi,text=self.s("editor_header"),font=("Consolas",9,"bold"),fg=T["dim"],bg=T["bg2"]).pack(side="left")
        self.lbl_active_file=tk.Label(tbi,text=self.s("no_file_sel"),font=("Consolas",9),fg=T["accent"],bg=T["bg2"])
        self.lbl_active_file.pack(side="left",padx=8)
        for key,cmd in [("btn_reload",self._reload_list),("btn_save",self._save_list)]:
            tk.Button(tbi,text=self.s(key),command=cmd,bg=T["bg3"],fg=T["text"],
                relief="flat",font=("Consolas",8,"bold"),padx=12,pady=4,cursor="hand2",
                activebackground=T["border"],activeforeground=T["accent"],
                bd=0,highlightthickness=0,width=14).pack(side="right",padx=4)
        ef=tk.Frame(right,bg=T["bg3"]); ef.pack(fill="both",expand=True,padx=20,pady=(8,20))
        self.list_editor=tk.Text(ef,bg=T["bg3"],fg=T["text"],insertbackground=T["text"],
            font=("Consolas",11),relief="flat",wrap="none",bd=0,padx=12,pady=12,
            selectbackground=T["accent"],undo=True)
        sy=tk.Scrollbar(ef,orient="vertical",command=self.list_editor.yview)
        sx=tk.Scrollbar(ef,orient="horizontal",command=self.list_editor.xview)
        self.list_editor.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
        sy.pack(side="right",fill="y"); sx.pack(side="bottom",fill="x")
        self.list_editor.pack(fill="both",expand=True)
        self.list_editor.bind("<Control-s>",lambda e:self._save_list())
        self.list_editor.bind("<Control-S>",lambda e:self._save_list())
        self._active_list_row=None

    # ════════════════════════════════════════════════════════
    #  SKIN 2: macOS GLASS (концепт из vpn-app-macos.html)
    # ════════════════════════════════════════════════════════
    def _build_skin_macos(self):
        T=self.T
        # Три колонки как в концепте: Настройки | Центр (скрипты) | Реклама
        main=tk.Frame(self.root,bg=T["bg"]); main.pack(fill="both",expand=True,padx=12,pady=12)
        main.columnconfigure(0,weight=1); main.columnconfigure(1,weight=2); main.columnconfigure(2,weight=1)
        main.rowconfigure(0,weight=1)

        # Инициализируем нужные атрибуты
        self.filter_var=tk.StringVar()
        self.filter_var.trace_add("write",lambda *_:self._render_bat_list())

        # LEFT — настройки и статус
        left=tk.Frame(main,bg=T["bg2"]); left.grid(row=0,column=0,sticky="nsew",padx=(0,6))
        self._build_macos_left(left)

        # CENTER — список скриптов + detail
        center=tk.Frame(main,bg=T["bg2"]); center.grid(row=0,column=1,sticky="nsew",padx=6)
        self._build_macos_center(center)

        # RIGHT — реклама
        right_col=tk.Frame(main,bg=T["bg2"]); right_col.grid(row=0,column=2,sticky="nsew",padx=(6,0))
        self._build_macos_right(right_col)

        # Статусбар внизу
        sb=tk.Frame(self.root,bg=T["bg2"],height=24); sb.pack(fill="x",side="bottom"); sb.pack_propagate(False)
        tk.Frame(sb,bg=T["border"],height=1).pack(fill="x")
        self.status_var=tk.StringVar(value=self.s("status_ready"))
        tk.Label(sb,textvariable=self.status_var,font=("Consolas",7),fg=T["dim"],bg=T["bg2"]).pack(side="left",padx=12,pady=4)
        self.indicator=tk.Label(sb,text=self.s("indicator_off"),font=("Consolas",8,"bold"),fg=T["dim"],bg=T["bg2"])
        self.indicator.pack(side="right",padx=12)

    def _build_macos_left(self,parent):
        T=self.T
        # Заголовок
        h=tk.Frame(parent,bg=T["bg2"],height=38); h.pack(fill="x"); h.pack_propagate(False)
        tk.Label(h,text="НАСТРОЙКИ" if self.lang=="ru" else "SETTINGS",
            font=("Consolas",8,"bold"),fg=T["dim"],bg=T["bg2"]).pack(side="left",padx=14,pady=12)
        tk.Frame(parent,bg=T["border"],height=1).pack(fill="x")

        # Список скриптов (здесь он слева)
        sc_f=tk.Frame(parent,bg=T["bg2"]); sc_f.pack(fill="both",expand=True)
        self.bat_canvas=tk.Canvas(sc_f,bg=T["bg2"],highlightthickness=1,highlightbackground=T["border"],bd=0)
        sc=tk.Scrollbar(sc_f,orient="vertical",command=self.bat_canvas.yview)
        self.bat_inner=tk.Frame(self.bat_canvas,bg=T["bg2"])
        self.bat_canvas.configure(yscrollcommand=sc.set)
        sc.pack(side="right",fill="y"); self.bat_canvas.pack(fill="both",expand=True)
        wid=self.bat_canvas.create_window((0,0),window=self.bat_inner,anchor="nw")
        self.bat_inner.bind("<Configure>",lambda e:self.bat_canvas.configure(scrollregion=self.bat_canvas.bbox("all")))
        self.bat_canvas.bind("<Configure>",lambda e:self.bat_canvas.itemconfig(wid,width=e.width))
        self.bat_canvas.bind("<MouseWheel>",lambda e:self.bat_canvas.yview_scroll(-1*(e.delta//120),"units"))

    def _build_macos_center(self,parent):
        T=self.T
        # Статус-бар
        sb=tk.Frame(parent,bg=T["bg3"]); sb.pack(fill="x",padx=10,pady=(10,6))
        self.indicator_dot=tk.Frame(sb,bg=T["dim"],width=8,height=8); self.indicator_dot.pack(side="left",padx=(10,6),pady=10)
        self.indicator=tk.Label(sb,text=self.s("indicator_off"),font=("Consolas",9,"bold"),fg=T["dim"],bg=T["bg3"])
        self.indicator.pack(side="left")
        self.status_var=tk.StringVar(value=self.s("status_ready"))
        tk.Label(sb,textvariable=self.status_var,font=("Consolas",7),fg=T["dim"],bg=T["bg3"]).pack(side="right",padx=10)

        # Большая кнопка подключения
        self._run_card=tk.Frame(parent,bg=T["accent"],cursor="hand2")
        self._run_card.pack(fill="x",padx=10,pady=(0,8))
        run_inner=tk.Frame(self._run_card,bg=T["accent"]); run_inner.pack(fill="x",padx=16,pady=14)
        self._run_ico=tk.Label(run_inner,text="🔒",font=("Segoe UI Emoji",22),fg="#fff",bg=T["accent"])
        self._run_ico.pack(side="left")
        run_txt=tk.Frame(run_inner,bg=T["accent"]); run_txt.pack(side="left",padx=(12,0),fill="x",expand=True)
        self._run_title=tk.Label(run_txt,text=self.s("btn_run"),font=("Consolas",14,"bold"),fg="#fff",bg=T["accent"],anchor="w")
        self._run_title.pack(anchor="w")
        self.det_sub=tk.Label(run_txt,text="",font=("Consolas",8),fg="rgba(255,255,255,0.7)",bg=T["accent"],anchor="w")
        self.det_sub.pack(anchor="w")
        for w in (self._run_card,run_inner,run_txt,self._run_ico,self._run_title,self.det_sub):
            w.bind("<Button-1>",lambda e:self._smart_run())

        # Detail info
        di=tk.Frame(parent,bg=T["bg3"]); di.pack(fill="x",padx=10,pady=(0,8))
        di_i=tk.Frame(di,bg=T["bg3"]); di_i.pack(fill="x",padx=12,pady=10)
        self.det_icon=tk.Label(di_i,text="⚡",font=("Segoe UI Emoji",18),fg=T["accent"],bg=T["bg3"])
        self.det_icon.pack(side="left")
        tc=tk.Frame(di_i,bg=T["bg3"]); tc.pack(side="left",padx=(10,0))
        self.det_title=tk.Label(tc,text=self.s("det_placeholder"),font=("Consolas",12,"bold"),fg=T["text"],bg=T["bg3"],anchor="w")
        self.det_title.pack(anchor="w")
        self.det_status=tk.Label(tc,text="",font=("Consolas",8,"bold"),fg=T["dim"],bg=T["bg3"],anchor="w")
        self.det_status.pack(anchor="w")
        self.det_desc=tk.Label(di,text=self.s("det_hint"),font=("Consolas",9),fg=T["dim"],bg=T["bg3"],
            wraplength=380,justify="left",anchor="w")
        self.det_desc.pack(fill="x",padx=12,pady=(0,10))

        # Кнопки
        bf=tk.Frame(parent,bg=T["bg"]); bf.pack(fill="x",padx=10,pady=(0,10))
        bf.columnconfigure(0,weight=1); bf.columnconfigure(1,weight=1)
        self._btn_runstop=self._action_btn(bf,self._run_action,T["accent"],0)
        self._btn_fav    =self._action_btn(bf,self._toggle_fav,T["warning"],1)
        self._btn_open   =tk.Frame(bf,bg=T["bg3"],cursor="hand2")  # dummy
        self._update_action_buttons()

    def _smart_run(self):
        if self.pm.is_running(): self._stop_action()
        else: self._run_action()

    def _build_macos_right(self,parent):
        T=self.T
        h=tk.Frame(parent,bg=T["bg2"],height=38); h.pack(fill="x"); h.pack_propagate(False)
        tk.Label(h,text=self.s("ads_hdr"),font=("Consolas",8,"bold"),fg=T["dim"],bg=T["bg2"]).pack(side="left",padx=14,pady=12)
        tk.Frame(parent,bg=T["border"],height=1).pack(fill="x")
        self._build_ads_content(parent)
        # list_left и list_editor как dummy (нет вкладки списков в этом ските)
        self.list_left=tk.Frame(parent,bg=T["bg2"])  # hidden
        self.lbl_active_file=tk.Label(parent,bg=T["bg2"])
        self.list_editor=tk.Text(parent)

    def _build_ads_content(self,parent):
        """Заглушка рекламы — оформление как в концепте."""
        T=self.T
        body=tk.Frame(parent,bg=T["bg2"]); body.pack(fill="both",expand=True,padx=10,pady=10)

        # Главная карточка
        card=tk.Frame(body,bg=T["bg3"]); card.pack(fill="x",pady=(0,8))
        tk.Frame(card,bg=T["accent"],height=3).pack(fill="x")
        ci=tk.Frame(card,bg=T["bg3"]); ci.pack(fill="x",padx=14,pady=12)
        ico=tk.Frame(ci,bg=T["accent"],width=44,height=44); ico.pack(anchor="w"); ico.pack_propagate(False)
        tk.Label(ico,text="🛡️",font=("Segoe UI Emoji",20),bg=T["accent"]).place(relx=0.5,rely=0.5,anchor="center")
        tk.Label(ci,text="ProxyShield",font=("Consolas",12,"bold"),fg=T["text"],bg=T["bg3"],anchor="w").pack(anchor="w",pady=(8,0))
        tk.Label(ci,text="Безлимитная скорость.\n60+ стран · Без логов." if self.lang=="ru" else "Unlimited speed.\n60+ countries · No logs.",
            font=("Consolas",8),fg=T["dim"],bg=T["bg3"],justify="left",anchor="w").pack(anchor="w",pady=(4,8))
        tk.Button(ci,text="Попробовать" if self.lang=="ru" else "Try free",
            bg=T["accent"],fg=_fg(T["accent"]),relief="flat",font=("Consolas",9,"bold"),
            padx=14,pady=5,cursor="hand2",bd=0,highlightthickness=0).pack(anchor="w")

        for ico_e,name,sub,grad in [
            ("🔥","Cipher VPN","-50% на год" if self.lang=="ru" else "−50% annual","#dc2626"),
            ("🌐","NetGuard Pro","7 дней бесплатно" if self.lang=="ru" else "7 days free","#16a34a"),
        ]:
            row=tk.Frame(body,bg=T["bg3"]); row.pack(fill="x",pady=(0,6))
            ri=tk.Frame(row,bg=T["bg3"]); ri.pack(fill="x",padx=12,pady=8)
            ic_f=tk.Frame(ri,bg=grad,width=34,height=34); ic_f.pack(side="left"); ic_f.pack_propagate(False)
            tk.Label(ic_f,text=ico_e,font=("Segoe UI Emoji",16),bg=grad).place(relx=0.5,rely=0.5,anchor="center")
            txt=tk.Frame(ri,bg=T["bg3"]); txt.pack(side="left",padx=(10,0),fill="x",expand=True)
            tk.Label(txt,text=name,font=("Consolas",10,"bold"),fg=T["text"],bg=T["bg3"],anchor="w").pack(anchor="w")
            tk.Label(txt,text=sub,font=("Consolas",8),fg=T["dim"],bg=T["bg3"],anchor="w").pack(anchor="w")
            tk.Button(ri,text="Детали" if self.lang=="ru" else "Details",
                bg=T["bg2"],fg=T["accent"],relief="flat",font=("Consolas",8,"bold"),
                padx=10,pady=4,cursor="hand2",bd=0,highlightthickness=0).pack(side="right")

        tk.Label(body,text=self.s("ads_empty"),font=("Consolas",8),fg=T["dim"],bg=T["bg2"],
            justify="center").pack(expand=True,pady=20)

    # ════════════════════════════════════════════════════════
    #  SKIN 3: DARK TECH (концепт из vpn-app-v3.html)
    # ════════════════════════════════════════════════════════
    def _build_skin_darktech(self):
        T=self.T
        main=tk.Frame(self.root,bg=T["bg"]); main.pack(fill="both",expand=True,padx=10,pady=10)
        main.columnconfigure(0,weight=1); main.columnconfigure(1,weight=2); main.columnconfigure(2,weight=1)
        main.rowconfigure(0,weight=1)

        self.filter_var=tk.StringVar()
        self.filter_var.trace_add("write",lambda *_:self._render_bat_list())

        left=tk.Frame(main,bg=T["bg2"]); left.grid(row=0,column=0,sticky="nsew",padx=(0,5))
        self._build_darktech_left(left)

        center=tk.Frame(main,bg=T["bg2"]); center.grid(row=0,column=1,sticky="nsew",padx=5)
        self._build_darktech_center(center)

        right=tk.Frame(main,bg=T["bg2"]); right.grid(row=0,column=2,sticky="nsew",padx=(5,0))
        self._build_darktech_right(right)

        sb=tk.Frame(self.root,bg=T["bg2"],height=22); sb.pack(fill="x",side="bottom"); sb.pack_propagate(False)
        self.status_var=tk.StringVar(value=self.s("status_ready"))
        tk.Label(sb,textvariable=self.status_var,font=("Consolas",7),fg=T["dim"],bg=T["bg2"]).pack(side="left",padx=10,pady=3)
        self.indicator=tk.Label(sb,text=self.s("indicator_off"),font=("Consolas",7,"bold"),fg=T["dim"],bg=T["bg2"])
        self.indicator.pack(side="right",padx=10)

    def _build_darktech_left(self,parent):
        T=self.T
        h=tk.Frame(parent,bg=T["bg2"],height=36); h.pack(fill="x"); h.pack_propagate(False)
        tk.Label(h,text="СКРИПТЫ" if self.lang=="ru" else "SCRIPTS",
            font=("Consolas",8,"bold"),fg=T["dim"],bg=T["bg2"]).pack(side="left",padx=12,pady=10)
        tk.Frame(parent,bg=T["border"],height=1).pack(fill="x")
        sf=tk.Frame(parent,bg=T["bg3"]); sf.pack(fill="x",padx=8,pady=6)
        tk.Label(sf,text="⌕",font=("Consolas",10),fg=T["dim"],bg=T["bg3"]).pack(side="left",padx=(6,0))
        tk.Entry(sf,textvariable=self.filter_var,bg=T["bg3"],fg=T["text"],insertbackground=T["accent"],
            relief="flat",font=("Consolas",9),bd=0,highlightthickness=0,width=16).pack(side="left",padx=4,pady=5)
        tk.Frame(parent,bg=T["border"],height=1).pack(fill="x")
        self.bat_canvas=tk.Canvas(parent,bg=T["bg2"],highlightthickness=1,highlightbackground=T["border"],bd=0)
        sc=tk.Scrollbar(parent,orient="vertical",command=self.bat_canvas.yview)
        self.bat_inner=tk.Frame(self.bat_canvas,bg=T["bg2"])
        self.bat_canvas.configure(yscrollcommand=sc.set)
        sc.pack(side="right",fill="y"); self.bat_canvas.pack(fill="both",expand=True)
        wid=self.bat_canvas.create_window((0,0),window=self.bat_inner,anchor="nw")
        self.bat_inner.bind("<Configure>",lambda e:self.bat_canvas.configure(scrollregion=self.bat_canvas.bbox("all")))
        self.bat_canvas.bind("<Configure>",lambda e:self.bat_canvas.itemconfig(wid,width=e.width))
        self.bat_canvas.bind("<MouseWheel>",lambda e:self.bat_canvas.yview_scroll(-1*(e.delta//120),"units"))

    def _build_darktech_center(self,parent):
        T=self.T
        # Status strip
        ss=tk.Frame(parent,bg=T["bg3"]); ss.pack(fill="x",padx=10,pady=(10,6))
        ssi=tk.Frame(ss,bg=T["bg3"]); ssi.pack(fill="x",padx=12,pady=8)
        self._dt_dot=tk.Frame(ssi,bg=T["dim"],width=8,height=8); self._dt_dot.pack(side="left",pady=2)
        self.indicator=tk.Label(ssi,text=self.s("indicator_off"),font=("Consolas",9,"bold"),fg=T["dim"],bg=T["bg3"])
        self.indicator.pack(side="left",padx=(8,0))
        self.status_var=tk.StringVar(value=self.s("status_ready"))
        tk.Label(ssi,textvariable=self.status_var,font=("Consolas",7),fg=T["dim"],bg=T["bg3"]).pack(side="right")

        # Главная кнопка
        self._run_card=tk.Frame(parent,bg=T["accent"],cursor="hand2",height=88)
        self._run_card.pack(fill="x",padx=10,pady=(0,8)); self._run_card.pack_propagate(False)
        rci=tk.Frame(self._run_card,bg=T["accent"]); rci.pack(fill="both",expand=True,padx=16,pady=0)
        self._run_ico=tk.Label(rci,text="🔒",font=("Segoe UI Emoji",22),fg="#fff",bg=T["accent"])
        self._run_ico.pack(side="left")
        rt=tk.Frame(rci,bg=T["accent"]); rt.pack(side="left",padx=(12,0),fill="x",expand=True)
        self._run_title=tk.Label(rt,text=self.s("btn_run"),font=("Consolas",15,"bold"),fg="#fff",bg=T["accent"],anchor="w")
        self._run_title.pack(anchor="w")
        self.det_sub=tk.Label(rt,text="",font=("Consolas",8),fg="#ffffff80",bg=T["accent"],anchor="w")
        self.det_sub.pack(anchor="w")
        rm=tk.Frame(rci,bg=T["accent"]); rm.pack(side="right")
        self.det_status=tk.Label(rm,text="",font=("Consolas",8,"bold"),fg="#ffffffaa",bg=T["accent"],anchor="e")
        self.det_status.pack(anchor="e")
        for w in (self._run_card,rci,rt,rm,self._run_ico,self._run_title,self.det_sub,self.det_status):
            w.bind("<Button-1>",lambda e:self._smart_run())

        # Detail
        di=tk.Frame(parent,bg=T["bg3"]); di.pack(fill="x",padx=10,pady=(0,8))
        dii=tk.Frame(di,bg=T["bg3"]); dii.pack(fill="x",padx=12,pady=10)
        self.det_icon=tk.Label(dii,text="⚡",font=("Segoe UI Emoji",16),fg=T["accent"],bg=T["bg3"])
        self.det_icon.pack(side="left")
        tc=tk.Frame(dii,bg=T["bg3"]); tc.pack(side="left",padx=(10,0))
        self.det_title=tk.Label(tc,text=self.s("det_placeholder"),font=("Consolas",11,"bold"),fg=T["text"],bg=T["bg3"],anchor="w")
        self.det_title.pack(anchor="w")
        self.det_desc=tk.Label(di,text=self.s("det_hint"),font=("Consolas",8),fg=T["dim"],bg=T["bg3"],
            wraplength=350,justify="left",anchor="w")
        self.det_desc.pack(fill="x",padx=12,pady=(0,8))

        # Кнопки
        bf=tk.Frame(parent,bg=T["bg"]); bf.pack(fill="x",padx=10,pady=(0,8))
        bf.columnconfigure(0,weight=2); bf.columnconfigure(1,weight=1)
        self._btn_runstop=self._action_btn(bf,self._run_action,T["accent"],0)
        self._btn_fav    =self._action_btn(bf,self._toggle_fav,T["warning"],1)
        self._btn_open   =tk.Frame(bf,bg=T["bg"])  # dummy
        self._update_action_buttons()

    def _build_darktech_right(self,parent):
        T=self.T
        h=tk.Frame(parent,bg=T["bg2"],height=36); h.pack(fill="x"); h.pack_propagate(False)
        tk.Label(h,text="SPONSORED",font=("Consolas",8,"bold"),fg=T["dim"],bg=T["bg2"]).pack(side="left",padx=12,pady=10)
        tk.Frame(parent,bg=T["border"],height=1).pack(fill="x")
        self._build_ads_content(parent)
        self.list_left=tk.Frame(parent,bg=T["bg2"])
        self.lbl_active_file=tk.Label(parent,bg=T["bg2"])
        self.list_editor=tk.Text(parent)

    # ═══════════════════════════════════════════════════════
    #  ОБЩИЙ RENDER СКРИПТОВ
    # ═══════════════════════════════════════════════════════
    def _render_bat_list(self):
        T=self.T
        for w in self.bat_inner.winfo_children(): w.destroy()
        flt=self.filter_var.get().lower()
        favs=self.cfg.get("favorites",[])
        shown=[f for f in self.bat_files if flt in f.name.lower() or flt in BAT_INFO.get(f.name,("",))[0].lower()]
        fav_s=[f for f in shown if f.name in favs]
        rest_s=[f for f in shown if f.name not in favs]
        if fav_s:
            self._sec_lbl(self.s("section_fav"))
            for f in fav_s: self._bat_row(f)
        if rest_s:
            if fav_s: self._sec_lbl(self.s("section_all"))
            for f in rest_s: self._bat_row(f)
        if not shown:
            tk.Label(self.bat_inner,text=self.s("no_results"),
                fg=T["dim"],bg=T["bg2"] if self.skin=="darktech" else T["bg"],
                font=("Consolas",10)).pack(pady=20)

    def _round_rect(self,canvas,x1,y1,x2,y2,r,**kw):
        pts=[x1+r,y1, x2-r,y1, x2,y1, x2,y1+r, x2,y2-r, x2,y2, x2-r,y2, x1+r,y2,
             x1,y2, x1,y2-r, x1,y1+r, x1,y1]
        return canvas.create_polygon(pts,smooth=True,**kw)

    def _icon_badge(self,parent,bg,color,icon,size=24):
        c=tk.Canvas(parent,width=size,height=size,bg=bg,highlightthickness=0,bd=0)
        self._round_rect(c,1,1,size-1,size-1,7,fill=color,outline="")
        c.create_text(size/2,size/2,text=icon,font=("Segoe UI Emoji",10),fill="#ffffff")
        return c

    def _traffic_dots(self,parent,bg,state):
        """macOS-style 3-dot status light: red=stopped, yellow=other script running, green=this one running."""
        T=self.T
        c=tk.Canvas(parent,width=34,height=10,bg=bg,highlightthickness=0,bd=0)
        dim=T["border2"]
        cols=[T["danger"] if state=="stopped" else dim,
              T["warning"] if state=="other"   else dim,
              T["success"] if state=="running" else dim]
        for i,clr in enumerate(cols):
            x0=i*13
            c.create_oval(x0,1,x0+9,10,fill=clr,outline="")
        return c

    def _sec_lbl(self,text):
        T=self.T; bg=T["bg2"] if self.skin in ("macos","darktech") else T["bg"]
        f=tk.Frame(self.bat_inner,bg=bg); f.pack(fill="x",pady=(14,4),padx=2)
        tk.Label(f,text=text.upper(),font=("Consolas",7,"bold"),fg=T["dim"],bg=bg).pack(side="left",padx=6)

    def _bat_row(self,bat_path):
        T=self.T
        info=BAT_INFO.get(bat_path.name)
        title=info[0] if info else bat_path.stem
        icon =info[1] if info else "?"
        color=info[2] if info else T["accent"]
        is_fav=bat_path.name in self.cfg.get("favorites",[])
        running_mine=(self.pm.active==bat_path.name and self.pm.is_running())
        running_other=self.pm.is_running() and not running_mine
        state="running" if running_mine else ("other" if running_other else "stopped")
        compact=self.cfg.get("compact_mode",False)
        py=6 if compact else 9
        bg_n=T["bg2"] if self.skin in ("macos","darktech") else T["bg"]
        bg_h=T["bg3"]

        # Grouped-list look: rows sit flush together with a hairline divider, no per-row card border
        card=tk.Frame(self.bat_inner,bg=bg_n,cursor="hand2")
        card.pack(fill="x")
        inn=tk.Frame(card,bg=bg_n); inn.pack(fill="x",padx=10,pady=py)

        badge=self._icon_badge(inn,bg_n,color,icon,size=22 if compact else 26)
        badge.pack(side="left")

        mid=tk.Frame(inn,bg=bg_n); mid.pack(side="left",fill="x",expand=True,padx=(10,6))
        tk.Label(mid,text=title,font=("Consolas",8 if compact else 9,"bold"),
            fg=T["success"] if running_mine else T["text"],bg=bg_n,anchor="w").pack(fill="x")

        badges=tk.Frame(inn,bg=bg_n); badges.pack(side="right")
        if is_fav:
            tk.Label(badges,text="★",fg=T["warning"],bg=bg_n,font=("Consolas",9)).pack(side="left",padx=(0,8))
        if running_mine and self.cfg.get("show_pid") and self.pm.pid():
            tk.Label(badges,text=f"PID {self.pm.pid()}",fg=T["dim"],bg=bg_n,font=("Consolas",7)).pack(side="left",padx=(0,8))
        dots=self._traffic_dots(badges,bg_n,state); dots.pack(side="left")

        div=tk.Frame(self.bat_inner,bg=T["border"],height=1); div.pack(fill="x",padx=10)

        def sel(e,p=bat_path): self._select(p)
        for w in (card,inn,mid,badges):
            w.bind("<Button-1>",sel)
        for c in mid.winfo_children(): c.bind("<Button-1>",sel)

        def on_e(e):
            card.config(bg=bg_h); inn.config(bg=bg_h); mid.config(bg=bg_h); badges.config(bg=bg_h)
            for c in mid.winfo_children(): c.config(bg=bg_h)
            badge.config(bg=bg_h); dots.config(bg=bg_h)
        def on_l(e):
            card.config(bg=bg_n); inn.config(bg=bg_n); mid.config(bg=bg_n); badges.config(bg=bg_n)
            for c in mid.winfo_children(): c.config(bg=bg_n)
            badge.config(bg=bg_n); dots.config(bg=bg_n)
        for w in (card,inn): w.bind("<Enter>",on_e); w.bind("<Leave>",on_l)

        m=tk.Menu(self.root,tearoff=0,bg=T["bg3"],fg=T["text"],activebackground=T["border"],activeforeground=T["accent"])
        m.add_command(label=self.s("ctx_run"),  command=lambda p=bat_path:self._run_bat(p))
        m.add_command(label=self.s("ctx_stop"), command=self._stop_action)
        m.add_separator()
        m.add_command(label=self.s("ctx_fav"),  command=lambda p=bat_path:self._toggle_fav_bat(p))
        m.add_command(label=self.s("ctx_open"), command=lambda p=bat_path:os.startfile(str(p)))
        card.bind("<Button-3>",lambda e,mn=m:mn.tk_popup(e.x_root,e.y_root))

    def _select(self,bat_path):
        self.selected_bat=bat_path
        info=BAT_INFO.get(bat_path.name)
        T=self.T
        try: self.det_icon.config(text=info[1] if info else "?",fg=info[2] if info else T["accent"])
        except: pass
        try: self.det_title.config(text=info[0] if info else bat_path.stem)
        except: pass
        try: self.det_sub.config(text=bat_path.name)
        except: pass
        try: self.det_desc.config(text=info[3] if info else "")
        except: pass
        # Обновляем большую кнопку в macos/darktech скинах
        try:
            self._run_title.config(text=self.s("btn_stop") if self.pm.is_running() else self.s("btn_run"))
            self._run_ico.config(text="🔓" if self.pm.is_running() else "🔒")
        except: pass
        self._update_action_buttons()
        self._refresh_det()

    def _refresh_det(self):
        if not self.selected_bat: return
        T=self.T
        running=self.pm.is_running()
        mine=self.pm.active==self.selected_bat.name
        if running and mine:
            txt=self.s("status_running")
            if self.cfg.get("show_pid") and self.pm.pid(): txt+=f"  PID {self.pm.pid()}"
            try: self.det_status.config(text=txt,fg=T["success"])
            except: pass
        elif running:
            try: self.det_status.config(text=self.s("status_other"),fg=T["warning"])
            except: pass
        else:
            try: self.det_status.config(text=self.s("status_stopped"),fg=T["dim"])
            except: pass
        self._update_action_buttons()

    # ═══════════════════════════════════════════════════════
    #  SCAN & LISTS
    # ═══════════════════════════════════════════════════════
    def _scan(self):
        d=self.cfg.get("zapret_dir","")
        if not d or not Path(d).exists():
            self.bat_files=[]; self.list_files=[]
            self._render_bat_list(); self._render_list_left()
            self.status_var.set(self.s("status_no_dir")); return
        base=Path(d); self.pm.set_dir(d)
        order=list(BAT_INFO.keys())
        self.bat_files=sorted([f for f in base.glob("*.bat") if f.name!="service.bat"],
            key=lambda f:order.index(f.name) if f.name in order else 999)
        ld=base/"lists"
        self.list_files=sorted(ld.glob("*.txt")) if ld.exists() else []
        self._render_bat_list(); self._render_list_left()
        self.status_var.set(self.s("status_loaded",bat=len(self.bat_files),lst=len(self.list_files)))

    def _choose_dir(self):
        d=filedialog.askdirectory(title=self.s("dlg_folder_title"))
        if d: self.cfg["zapret_dir"]=d; save_config(self.cfg); self._scan()

    def _render_list_left(self):
        T=self.T
        try:
            for w in self.list_left.winfo_children(): w.destroy()
        except: return
        bg_outer=T["bg"] if self.skin=="dashboard" else T["bg2"]
        if not self.list_files:
            tk.Label(self.list_left,
                text="Нет файлов\nВыберите папку" if self.lang=="ru" else "No files\nSelect folder",
                fg=T["dim"],bg=bg_outer,font=("Consolas",9),justify="center").pack(pady=20); return
        for lf in self.list_files:
            desc=LIST_INFO.get(lf.name,"")
            is_active=(self.current_list and self.current_list.resolve()==lf.resolve())
            card=tk.Frame(self.list_left,bg=T["bg3"] if is_active else bg_outer,cursor="hand2")
            card.pack(fill="x",pady=(0,4))
            tk.Frame(card,bg=T["accent"] if is_active else T["border"],width=4).pack(side="left",fill="y")
            inn=tk.Frame(card,bg=T["bg3"] if is_active else bg_outer)
            inn.pack(side="left",fill="both",expand=True,padx=10,pady=8)
            tk.Label(inn,text=lf.name,font=("Consolas",9,"bold"),
                fg=T["accent"] if is_active else T["text"],
                bg=T["bg3"] if is_active else bg_outer,anchor="w").pack(anchor="w")
            if desc:
                tk.Label(inn,text=desc,font=("Consolas",7),fg=T["dim"],
                    bg=T["bg3"] if is_active else bg_outer,wraplength=180,justify="left").pack(anchor="w")
            def open_l(e,p=lf):
                if self.current_list and self.current_list!=p:
                    try: self.current_list.write_text(self.list_editor.get("1.0","end-1c"),encoding="utf-8")
                    except: pass
                self._load_list(p)
            bg_h=T["bg3"]
            for w in (card,inn):
                w.bind("<Button-1>",open_l)
            for c in inn.winfo_children(): c.bind("<Button-1>",open_l)
            if not is_active:
                for w in (card,inn):
                    w.bind("<Enter>",lambda e,c=card,i=inn:(c.config(bg=bg_h),i.config(bg=bg_h)))
                    w.bind("<Leave>",lambda e,c=card,i=inn,bn=bg_outer:(c.config(bg=bn),i.config(bg=bn)))

    def _load_list(self,path):
        self.current_list=path
        try:
            content=None
            for enc in ("utf-8","cp1251","cp866"):
                try: content=path.read_text(encoding=enc,errors="strict"); break
                except: continue
            if content is None: content=path.read_text(encoding="utf-8",errors="replace")
        except Exception as e: content=f"Ошибка чтения файла: {e}"
        try:
            self.list_editor.delete("1.0","end"); self.list_editor.insert("1.0",content)
            self.list_editor.edit_reset()
        except: pass
        try: self.lbl_active_file.config(text=path.name)
        except: pass
        self.status_var.set(self.s("status_opened",name=path.name,lines=len(content.splitlines())))
        self._render_list_left()

    def _save_list(self):
        if not self.current_list:
            messagebox.showwarning(self.s("dlg_no_file_t"),self.s("dlg_no_file_m")); return
        try:
            content=self.list_editor.get("1.0","end-1c")
            self.current_list.write_text(content,encoding="utf-8")
            self.status_var.set(self.s("status_saved",name=self.current_list.name,lines=len(content.splitlines())))
        except Exception as e: messagebox.showerror(self.s("dlg_save_err_t"),str(e))

    def _reload_list(self):
        if self.current_list: self._load_list(self.current_list)
        else: messagebox.showwarning(self.s("dlg_no_file_t"),self.s("dlg_no_file_m"))

    # ═══════════════════════════════════════════════════════
    #  ACTIONS
    # ═══════════════════════════════════════════════════════
    def _run_bat(self,bat_path):
        self.status_var.set(self.s("status_launching",name=bat_path.name))
        def worker():
            ok,msg=self.pm.start(bat_path)
            self._q.put(("status",msg)); self._q.put(("refresh",None))
        threading.Thread(target=worker,daemon=True).start()

    def _run_action(self):
        if self.selected_bat: self._run_bat(self.selected_bat)

    def _stop_action(self):
        self.status_var.set(self.s("status_stopping"))
        def worker():
            ok,msg=self.pm.stop()
            self._q.put(("status",msg)); self._q.put(("refresh",None))
        threading.Thread(target=worker,daemon=True).start()

    def _toggle_fav(self):
        if self.selected_bat: self._toggle_fav_bat(self.selected_bat)

    def _toggle_fav_bat(self,bat_path):
        favs=self.cfg.setdefault("favorites",[])
        if bat_path.name in favs: favs.remove(bat_path.name)
        else: favs.append(bat_path.name)
        save_config(self.cfg); self._render_bat_list()
        if self.selected_bat==bat_path: self._select(bat_path)

    def _open_bat(self):
        if self.selected_bat: os.startfile(str(self.selected_bat))

    # ═══════════════════════════════════════════════════════
    #  ОКНО РЕКЛАМЫ
    # ═══════════════════════════════════════════════════════
    def _open_ads(self):
        T=self.T
        win=tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.geometry("480x560")
        win.configure(bg=T["bg"])
        win.grab_set()
        # Центрируем
        win.update_idletasks()
        x=self.root.winfo_x()+(self.root.winfo_width()-480)//2
        y=self.root.winfo_y()+(self.root.winfo_height()-400)//2
        win.geometry(f"480x560+{x}+{y}")

        # Titlebar попапа
        tb=tk.Frame(win,bg=T["bg2"],height=38); tb.pack(fill="x"); tb.pack_propagate(False)
        tk.Frame(win,bg=T["accent"],height=2).pack(fill="x")
        tk.Label(tb,text=self.s("ads_hdr"),font=("Consolas",11,"bold"),fg=T["accent"],bg=T["bg2"]).pack(side="left",padx=14,pady=10)
        tk.Button(tb,text="✕",command=win.destroy,bg=T["bg2"],fg=T["dim"],relief="flat",
            font=("Consolas",12),cursor="hand2",bd=0,highlightthickness=0,padx=14,
            activebackground=T["danger"],activeforeground="#fff").pack(side="right",fill="y")

        body=tk.Frame(win,bg=T["bg"]); body.pack(fill="both",expand=True,padx=16,pady=16)
        self._build_ads_content(body)

        tk.Frame(win,bg=T["border"],height=1).pack(fill="x",side="bottom")
        tk.Button(win,text=self.s("ads_close"),command=win.destroy,
            bg=T["bg3"],fg=T["text"],relief="flat",font=("Consolas",9),
            padx=24,pady=7,cursor="hand2",activebackground=T["border"],
            bd=0,highlightthickness=0).pack(pady=10,side="bottom")

    # ═══════════════════════════════════════════════════════
    #  ЦВЕТОВАЯ ТЕМА
    # ═══════════════════════════════════════════════════════
    def apply_theme(self,new_theme,preset_name="Custom"):
        self.T.update(new_theme)
        self.cfg["theme"]=dict(self.T); self.cfg["preset"]=preset_name
        save_config(self.cfg); self._rebuild()

    def _open_theme(self):
        T=self.T
        win=tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.geometry("820x400")
        win.configure(bg=T["bg"]); win.grab_set()
        x=self.root.winfo_x()+(self.root.winfo_width()-820)//2
        y=self.root.winfo_y()+(self.root.winfo_height()-400)//2
        win.geometry(f"820x400+{x}+{y}")

        tb=tk.Frame(win,bg=T["bg2"],height=38); tb.pack(fill="x"); tb.pack_propagate(False)
        tk.Frame(win,bg=T["accent"],height=2).pack(fill="x")
        tk.Label(tb,text=self.s("theme_hdr"),font=("Consolas",11,"bold"),fg=T["accent"],bg=T["bg2"]).pack(side="left",padx=16,pady=10)
        tk.Label(tb,text=self.s("theme_hint"),font=("Consolas",8),fg=T["dim"],bg=T["bg2"]).pack(side="left",padx=8)
        tk.Button(tb,text="✕",command=win.destroy,bg=T["bg2"],fg=T["dim"],relief="flat",
            font=("Consolas",12),cursor="hand2",bd=0,highlightthickness=0,padx=14,
            activebackground=T["danger"],activeforeground="#fff").pack(side="right",fill="y")

        cards=tk.Frame(win,bg=T["bg"]); cards.pack(fill="both",expand=True,padx=12,pady=12)
        current=self.cfg.get("preset","")
        cols=4
        for idx,(name,p) in enumerate(PRESETS.items()):
            ri,ci=divmod(idx,cols)
            self._make_theme_card(cards,win,name,p,ri,ci,current==name)
        for ci in range(cols): cards.columnconfigure(ci,weight=1)

        tk.Frame(win,bg=T["border"],height=1).pack(fill="x",padx=12)
        cf=tk.Frame(win,bg=T["bg"]); cf.pack(fill="x",padx=14,pady=8)
        tk.Label(cf,text=self.s("theme_custom"),font=("Consolas",8,"bold"),fg=T["dim"],bg=T["bg"]).pack(anchor="w",pady=(0,6))
        cr=tk.Frame(cf,bg=T["bg"]); cr.pack(fill="x")
        for k,lk in [("bg","color_bg"),("bg2","color_panel"),("bg3","color_field"),("accent","color_accent"),
                     ("text","color_text"),("success","color_success"),("danger","color_danger"),("warning","color_warn")]:
            cell=tk.Frame(cr,bg=T["bg"]); cell.pack(side="left",padx=6)
            tk.Label(cell,text=self.s(lk),font=("Consolas",7),fg=T["dim"],bg=T["bg"]).pack()
            sw=tk.Label(cell,bg=T[k],width=5,height=2,relief="flat",cursor="hand2",
                highlightbackground=T["border"],highlightthickness=1); sw.pack()
            def pick(e=None,key=k,w=win):
                c=colorchooser.askcolor(self.T[key],parent=w)
                if c[1]:
                    nt=dict(self.T); nt[key]=c[1]; w.destroy(); self.apply_theme(nt,"Custom")
            sw.bind("<Button-1>",pick)

        tk.Frame(win,bg=T["border"],height=1).pack(fill="x",side="bottom")
        tk.Button(win,text=self.s("theme_close"),command=win.destroy,
            bg=T["bg3"],fg=T["text"],relief="flat",font=("Consolas",9),
            padx=24,pady=7,cursor="hand2",activebackground=T["border"],
            bd=0,highlightthickness=0).pack(pady=10,side="bottom")

    def _make_theme_card(self,parent,win,name,p,ri,ci,active):
        bg_c=p["swatch_bg"]; ac_c=p["swatch_ac"]
        try:
            r,g,b=int(bg_c[1:3],16),int(bg_c[3:5],16),int(bg_c[5:7],16)
            lum_v=0.299*r+0.587*g+0.114*b
            txt_c="#111" if lum_v>128 else "#ddd"
            dim_c="#555" if lum_v>128 else "#888"
        except: txt_c="#aaa"; dim_c="#666"; lum_v=0
        border_c=ac_c if active else ("#555" if lum_v<128 else "#aaa")
        card=tk.Frame(parent,bg=border_c,padx=2,pady=2,cursor="hand2")
        card.grid(row=ri,column=ci,padx=5,pady=5,sticky="nsew")
        inner=tk.Frame(card,bg=bg_c); inner.pack(fill="both",expand=True)
        tk.Frame(inner,bg=ac_c,height=3).pack(fill="x")
        body=tk.Frame(inner,bg=bg_c); body.pack(fill="both",expand=True,padx=10,pady=8)
        top_r=tk.Frame(body,bg=bg_c); top_r.pack(fill="x")
        tk.Label(top_r,text=p["emoji"],font=("Segoe UI Emoji",16),bg=bg_c).pack(side="left")
        tk.Label(top_r,text=f"  {name}",font=("Consolas",8,"bold"),fg=ac_c,bg=bg_c).pack(side="left")
        tk.Label(body,text=p["desc"],font=("Consolas",7),fg=dim_c,bg=bg_c,justify="left").pack(anchor="w",pady=(4,6))
        pal=tk.Frame(body,bg=bg_c); pal.pack(anchor="w")
        pt=p.get("theme",{})
        for fc in [ac_c,bg_c,pt.get("text",txt_c),pt.get("success","#22c55e")]:
            try: tk.Frame(pal,bg=fc,height=5,width=20).pack(side="left",padx=1)
            except: pass
        if active: tk.Label(body,text=self.s("theme_active"),font=("Consolas",7,"bold"),fg=ac_c,bg=bg_c).pack(anchor="e",pady=(4,0))
        def apply(e=None,n=name,pd=p,w=win): w.destroy(); self.apply_theme(dict(pd["theme"]),n)
        for widget in [card,inner,body,top_r,pal]:
            widget.bind("<Button-1>",apply)
        for child in body.winfo_children(): child.bind("<Button-1>",apply)
        for child in top_r.winfo_children(): child.bind("<Button-1>",apply)

    # ═══════════════════════════════════════════════════════
    #  НАСТРОЙКИ
    # ═══════════════════════════════════════════════════════
    def _open_settings(self):
        T=self.T
        win=tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.geometry("520x620")
        win.configure(bg=T["bg"]); win.grab_set()
        x=self.root.winfo_x()+(self.root.winfo_width()-520)//2
        y=self.root.winfo_y()+(self.root.winfo_height()-620)//2
        win.geometry(f"520x620+{x}+{y}")

        # Titlebar
        tb=tk.Frame(win,bg=T["bg2"],height=38); tb.pack(fill="x"); tb.pack_propagate(False)
        tk.Frame(win,bg=T["accent"],height=2).pack(fill="x")
        tk.Label(tb,text=self.s("settings_hdr"),font=("Consolas",11,"bold"),fg=T["accent"],bg=T["bg2"]).pack(side="left",padx=16,pady=10)
        tk.Label(tb,text=self.s("settings_hint"),font=("Consolas",8),fg=T["dim"],bg=T["bg2"]).pack(side="left",padx=6)
        tk.Button(tb,text="✕",command=win.destroy,bg=T["bg2"],fg=T["dim"],relief="flat",
            font=("Consolas",12),cursor="hand2",bd=0,highlightthickness=0,padx=14,
            activebackground=T["danger"],activeforeground="#fff").pack(side="right",fill="y")

        body=tk.Frame(win,bg=T["bg"]); body.pack(fill="both",expand=True)

        def section(title):
            f=tk.Frame(body,bg=T["bg"]); f.pack(fill="x",padx=20,pady=(16,6))
            tk.Label(f,text=title,font=("Consolas",8,"bold"),fg=T["accent"],bg=T["bg"]).pack(side="left")
            tk.Frame(f,bg=T["border"],height=1).pack(side="left",fill="x",expand=True,padx=(10,0))

        def toggle_row(label,desc,get_v,set_v):
            row=tk.Frame(body,bg=T["bg2"]); row.pack(fill="x",padx=20,pady=3)
            lf=tk.Frame(row,bg=T["bg2"]); lf.pack(side="left",fill="both",expand=True,padx=14,pady=10)
            tk.Label(lf,text=label,font=("Consolas",10,"bold"),fg=T["text"],bg=T["bg2"],anchor="w").pack(anchor="w")
            if desc: tk.Label(lf,text=desc,font=("Consolas",8),fg=T["dim"],bg=T["bg2"],anchor="w").pack(anchor="w",pady=(2,0))
            rf=tk.Frame(row,bg=T["bg2"]); rf.pack(side="right",padx=14)

            def refresh():
                v=get_v(); bc=T["accent"] if v else T["bg3"]
                fg2=_fg(bc); btn.config(text="ON" if v else "OFF",bg=bc,fg=fg2,activebackground=bc,activeforeground=fg2)

            def click(): set_v(not get_v()); refresh()

            btn=tk.Button(rf,text="",command=click,relief="flat",font=("Consolas",9,"bold"),
                padx=14,pady=5,cursor="hand2",bd=0,highlightthickness=0,width=4)
            btn.pack(); refresh()

        # ── ИНТЕРФЕЙС ─────────────────────────
        section(self.s("s_section_ui"))

        # Язык
        lr=tk.Frame(body,bg=T["bg2"]); lr.pack(fill="x",padx=20,pady=3)
        lf=tk.Frame(lr,bg=T["bg2"]); lf.pack(side="left",fill="both",expand=True,padx=14,pady=10)
        tk.Label(lf,text=self.s("s_lang"),font=("Consolas",10,"bold"),fg=T["text"],bg=T["bg2"],anchor="w").pack(anchor="w")
        rf=tk.Frame(lr,bg=T["bg2"]); rf.pack(side="right",padx=14)
        for lng,lbl in [("ru","RU"),("en","EN")]:
            active=(self.lang==lng)
            def al(l=lng):
                if self.lang==l: return
                self.lang=l; self.cfg["language"]=l; save_config(self.cfg); win.destroy(); self._rebuild()
            tk.Button(rf,text=lbl,command=al,
                bg=T["accent"] if active else T["bg3"],
                fg=_fg(T["accent"]) if active else T["dim"],
                relief="flat",font=("Consolas",9,"bold"),padx=14,pady=5,cursor="hand2",
                bd=0,highlightthickness=0).pack(side="left",padx=2)

        # Скин/Оформление
        sr=tk.Frame(body,bg=T["bg2"]); sr.pack(fill="x",padx=20,pady=3)
        sleft=tk.Frame(sr,bg=T["bg2"]); sleft.pack(side="left",fill="both",expand=True,padx=14,pady=10)
        tk.Label(sleft,text=self.s("s_skin"),font=("Consolas",10,"bold"),fg=T["text"],bg=T["bg2"],anchor="w").pack(anchor="w")
        tk.Label(sleft,text=self.s("s_skin_desc"),font=("Consolas",8),fg=T["dim"],bg=T["bg2"],anchor="w").pack(anchor="w",pady=(2,0))
        sright=tk.Frame(sr,bg=T["bg2"]); sright.pack(side="right",padx=14)
        skin_labels={"dashboard":self.s("skin_dashboard"),"macos":self.s("skin_macos"),"darktech":self.s("skin_darktech")}
        for sid,slabel in skin_labels.items():
            active=(self.cfg.get("skin","dashboard")==sid)
            def set_skin(s=sid):
                self.cfg["skin"]=s; save_config(self.cfg); self.skin=s; win.destroy(); self._rebuild()
            tk.Button(sright,text=slabel,command=set_skin,
                bg=T["accent"] if active else T["bg3"],
                fg=_fg(T["accent"]) if active else T["dim"],
                relief="flat",font=("Consolas",8,"bold"),padx=10,pady=5,cursor="hand2",
                bd=0,highlightthickness=0).pack(side="left",padx=2)

        toggle_row(self.s("s_compact"),self.s("s_compact_desc"),
            lambda:self.cfg.get("compact_mode",False),
            lambda v:(self.cfg.update({"compact_mode":v}),save_config(self.cfg),self._render_bat_list()))

        # ── ПОВЕДЕНИЕ ─────────────────────────
        section(self.s("s_section_behavior"))
        toggle_row(self.s("s_tray_close"),self.s("s_tray_desc"),
            lambda:self.cfg.get("tray_on_close",True),
            lambda v:(self.cfg.update({"tray_on_close":v}),save_config(self.cfg)))

        # ── ОСНОВНЫЕ ──────────────────────────
        section(self.s("s_section_general"))
        toggle_row(self.s("s_autosel"),self.s("s_autosel_desc"),
            lambda:self.cfg.get("remember_script",True),
            lambda v:(self.cfg.update({"remember_script":v}),save_config(self.cfg)))
        toggle_row(self.s("s_show_pid"),self.s("s_show_pid_desc"),
            lambda:self.cfg.get("show_pid",False),
            lambda v:(self.cfg.update({"show_pid":v}),save_config(self.cfg),self._render_bat_list(),self._refresh_det()))

        # Close button
        tk.Frame(win,bg=T["border"],height=1).pack(fill="x",side="bottom")
        tk.Button(win,text=self.s("s_close"),command=win.destroy,
            bg=T["accent"],fg=_fg(T["accent"]),relief="flat",font=("Consolas",10,"bold"),
            padx=32,pady=8,cursor="hand2",activebackground=_dim(T["accent"]),
            bd=0,highlightthickness=0).pack(pady=14,side="bottom")

    # ═══════════════════════════════════════════════════════
    #  ТРЕЙ
    # ═══════════════════════════════════════════════════════
    def _setup_tray(self):
        if not HAS_TRAY: self.root.iconify(); return
        try:
            ac=self.T["accent"]
            try: r,g,b=int(ac[1:3],16),int(ac[3:5],16),int(ac[5:7],16)
            except: r,g,b=79,142,247
            img=Image.new("RGBA",(64,64),(0,0,0,0))
            d=ImageDraw.Draw(img); d.ellipse([4,4,60,60],fill=(r,g,b,255))
            menu=pystray.Menu(
                pystray.MenuItem(self.s("tray_show"),self._tray_show,default=True),
                pystray.MenuItem(self.s("tray_stop"),lambda:threading.Thread(target=self.pm.stop,daemon=True).start()),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem(self.s("tray_quit"),self._tray_quit))
            self._tray=pystray.Icon("zapret",img,"Zapret Launcher",menu)
            threading.Thread(target=self._tray.run,daemon=True).start()
        except: self.root.iconify()

    def _tray_show(self):
        self.root.after(0,self.root.deiconify)
        if self._tray: self._tray.stop(); self._tray=None

    def _tray_quit(self):
        if self._tray: self._tray.stop()
        threading.Thread(target=self.pm.stop,daemon=True).start()
        self.root.after(600,self.root.destroy)

    def _on_close(self):
        if self.cfg.get("tray_on_close",True) and HAS_TRAY:
            self.root.withdraw(); self._setup_tray()
        else:
            threading.Thread(target=self.pm.stop,daemon=True).start()
            self.root.after(700,self.root.destroy)

    # ═══════════════════════════════════════════════════════
    #  TICK
    # ═══════════════════════════════════════════════════════
    def _tick(self):
        try:
            while True:
                kind,payload=self._q.get_nowait()
                if kind=="status": self.status_var.set(payload)
                elif kind=="refresh":
                    self._render_bat_list(); self._refresh_det()
                    self._update_action_buttons()
                    # Обновляем большую кнопку
                    try:
                        running=self.pm.is_running()
                        self._run_title.config(text=self.s("btn_stop") if running else self.s("btn_run"))
                        self._run_ico.config(text="🔓" if running else "🔒")
                        ac=self.T["accent"] if not running else self.T["success"]
                        self._run_card.config(bg=ac)
                        for c in self._run_card.winfo_children(): self._recolor_frame(c,ac)
                    except: pass
        except queue.Empty: pass

        running=self.pm.is_running()
        if running:
            info=BAT_INFO.get(self.pm.active)
            name=info[0] if info else self.pm.active
            txt=f"● {name}"
            if self.cfg.get("show_pid") and self.pm.pid(): txt+=f"  PID {self.pm.pid()}"
            try: self.indicator.config(text=txt,fg=self.T["success"])
            except: pass
            # dot в darktech
            try: self._dt_dot.config(bg=self.T["success"])
            except: pass
        else:
            try: self.indicator.config(text=self.s("indicator_off"),fg=self.T["dim"])
            except: pass
            try: self._dt_dot.config(bg=self.T["dim"])
            except: pass

        self.root.after(1500,self._tick)

    def _recolor_frame(self,widget,color):
        try: widget.config(bg=color)
        except: pass
        for c in widget.winfo_children():
            try: c.config(bg=color)
            except: pass

    def run(self):
        self.root.mainloop()


# ═══════════════════════════════════════════════════════════════
#  ТОЧКА ВХОДА
# ═══════════════════════════════════════════════════════════════

if __name__=="__main__":
    try: ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except: pass
    if not is_admin(): relaunch_as_admin()
    app=App(); app.run()
