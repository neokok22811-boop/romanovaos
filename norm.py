import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog, simpledialog
import random
from datetime import datetime
import os
import hashlib
import shutil


# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────

def md5(s: str) -> str:
    return hashlib.md5(s.encode()).hexdigest()


USERS = {
    "admin":      md5("admin"),
    "user":       md5("123"),
    "romanovaiv": md5("password"),
}

WALLPAPER_COLORS = ["#1a1a2e", "#16213e", "#0f3460"]
ACCENT   = "#e94560"
ACCENT2  = "#0f3460"
WHITE    = "#ffffff"
GRAY1    = "#e0e0e0"
TEXT_DIM = "#aaaacc"

DOCUMENTS_FOLDER = os.path.join(os.path.expanduser("~"), "RomanovaIV_Documents")
if not os.path.exists(DOCUMENTS_FOLDER):
    os.makedirs(DOCUMENTS_FOLDER)

LOG_FILE = os.path.join(DOCUMENTS_FOLDER, "system_log.txt")


def add_log(message):
    try:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {message}\n")
    except:
        pass


def draw_rounded_rect(canvas, x1, y1, x2, y2, r=12, **kwargs):
    pts = [
        x1+r, y1,  x2-r, y1,
        x2,   y1,  x2,   y1+r,
        x2,   y2-r, x2,  y2,
        x2-r, y2,  x1+r, y2,
        x1,   y2,  x1,   y2-r,
        x1,   y1+r, x1,  y1,
        x1+r, y1,
    ]
    return canvas.create_polygon(pts, smooth=True, **kwargs)


# ─────────────────────────────────────────────
#  BASE APP
# ─────────────────────────────────────────────

class BaseApp:
    def __init__(self, parent, on_close_callback=None, on_focus_callback=None):
        self.parent = parent
        self.on_close_callback = on_close_callback
        self.on_focus_callback = on_focus_callback
        self.paused = False
        self.closed = False
        self.win = None

    def set_paused(self, paused):
        self.paused = paused
        if self.win and self.win.winfo_exists():
            self.win.attributes("-alpha", 0.5 if paused else 1.0)

    def focus_window(self):
        if not self.closed and self.win and self.win.winfo_exists():
            try:
                self.win.lift()
                self.win.focus_force()
            except:
                pass

    def _on_focus(self, event=None):
        if not self.closed and self.on_focus_callback:
            self.on_focus_callback(self)

    def _on_close(self):
        if not self.closed:
            self.closed = True
            if self.on_close_callback:
                self.on_close_callback(self)
            if self.win and self.win.winfo_exists():
                self.win.destroy()

    def force_close(self):
        if not self.closed:
            self.closed = True
            if self.win and self.win.winfo_exists():
                self.win.destroy()


# ─────────────────────────────────────────────
#  LOGIN WINDOW
# ─────────────────────────────────────────────

class LoginWindow:
    def __init__(self, parent, on_success):
        self.parent = parent
        self.on_success = on_success
        self.win = tk.Toplevel(parent)
        self.win.title("RomanovaIV OS — Вход")
        self.win.geometry("440x520")
        self.win.configure(bg="#0d0d1a")
        self.win.resizable(False, False)
        self._center(440, 520)
        self.win.grab_set()
        self.win.protocol("WM_DELETE_WINDOW", self._on_close)
        self._build()

    def _center(self, w, h):
        self.win.update_idletasks()
        sw = self.win.winfo_screenwidth()
        sh = self.win.winfo_screenheight()
        self.win.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    def _build(self):
        c = tk.Canvas(self.win, width=440, height=520, bg="#0d0d1a", highlightthickness=0)
        c.place(x=0, y=0)
        c.create_oval(-60, -60, 160, 160, fill="#1a1a3e", outline="")
        c.create_oval(300, 360, 540, 580, fill="#1a1a3e", outline="")
        draw_rounded_rect(c, 40, 60, 400, 460, r=20, fill="#161630", outline="#3a3a5c", width=1)
        c.create_text(220, 120, text="🖥", font=("Segoe UI Emoji", 36))
        c.create_text(220, 165, text="RomanovaIV OS", font=("Segoe UI", 18, "bold"), fill=WHITE)
        c.create_text(220, 190, text="Авторизация", font=("Segoe UI", 10), fill=TEXT_DIM)
        c.create_line(80, 210, 360, 210, fill="#3a3a5c")

        frame = tk.Frame(self.win, bg="#161630")
        frame.place(x=70, y=225)

        def styled_label(text):
            tk.Label(frame, text=text, bg="#161630", fg=TEXT_DIM, font=("Segoe UI", 9)).pack(anchor="w", pady=(10, 2))

        def styled_entry(show=None):
            e = tk.Entry(frame, width=26, font=("Segoe UI", 11),
                         bg="#0d0d1a", fg=WHITE, insertbackground=WHITE, relief="flat", bd=0)
            if show:
                e.config(show=show)
            tk.Frame(frame, bg="#4a4a6a", height=1).pack(fill="x")
            e.pack(ipady=6)
            tk.Frame(frame, bg="#4a4a6a", height=1).pack(fill="x")
            return e

        styled_label("Пользователь")
        self.user_entry = styled_entry()
        self.user_entry.insert(0, "romanovaiv")
        styled_label("Пароль")
        self.pass_entry = styled_entry(show="*")
        self.pass_entry.insert(0, "password")

        self.error_lbl = tk.Label(frame, text="", bg="#161630", fg=ACCENT, font=("Segoe UI", 9))
        self.error_lbl.pack(pady=(8, 0))

        login_btn = tk.Canvas(self.win, width=300, height=44, bg="#0d0d1a", highlightthickness=0, cursor="hand2")
        login_btn.place(x=70, y=390)
        draw_rounded_rect(login_btn, 0, 0, 300, 44, r=10, fill=ACCENT, outline="")
        login_btn.create_text(150, 22, text="ВОЙТИ", font=("Segoe UI", 11, "bold"), fill=WHITE)
        login_btn.bind("<Button-1>", lambda e: self._check())

        tk.Label(self.win, text="romanovaiv / password", bg="#0d0d1a",
                 fg="#555577", font=("Segoe UI", 8)).place(x=155, y=470)

        self.user_entry.bind("<Return>", lambda e: self._check())
        self.pass_entry.bind("<Return>", lambda e: self._check())
        self.user_entry.focus_set()

    def _check(self):
        u = self.user_entry.get().strip()
        p = self.pass_entry.get()
        if u in USERS and USERS[u] == md5(p):
            add_log(f"Login: {u}")
            self.win.destroy()
            self.on_success(u)
        else:
            self.error_lbl.config(text="Неверный логин или пароль")
            self.pass_entry.delete(0, "end")
            self.pass_entry.focus_set()

    def _on_close(self):
        if messagebox.askyesno("Выход", "Выйти?", parent=self.win):
            self.parent.quit()
            self.parent.destroy()


# ─────────────────────────────────────────────
#  CALCULATOR
# ─────────────────────────────────────────────

class Calculator(BaseApp):
    def __init__(self, parent, on_close_callback=None, on_focus_callback=None):
        super().__init__(parent, on_close_callback, on_focus_callback)
        self.win = tk.Toplevel(parent)
        self.win.title("Калькулятор")
        self.win.geometry("320x500")
        self.win.configure(bg="#1a1a2e")
        self.win.resizable(False, False)
        self.expr = ""
        self._build()
        self.win.protocol("WM_DELETE_WINDOW", self._on_close)
        self.win.bind("<FocusIn>", self._on_focus)

    def _build(self):
        disp_frame = tk.Frame(self.win, bg="#0d0d1a", pady=16, padx=16)
        disp_frame.pack(fill="x")
        self.expr_lbl = tk.Label(disp_frame, text="", anchor="e", font=("Consolas", 11),
                                  bg="#0d0d1a", fg=TEXT_DIM, height=1)
        self.expr_lbl.pack(fill="x")
        self.disp = tk.Label(disp_frame, text="0", anchor="e", font=("Consolas", 30, "bold"),
                              bg="#0d0d1a", fg=WHITE)
        self.disp.pack(fill="x")

        layout = [
            ["C",  "CE", "%", "÷"],
            ["7",  "8",  "9", "×"],
            ["4",  "5",  "6", "−"],
            ["1",  "2",  "3", "+"],
            ["±",  "0",  ".", "="],
        ]
        bf = tk.Frame(self.win, bg="#1a1a2e", padx=8, pady=8)
        bf.pack(fill="both", expand=True)

        for r, row in enumerate(layout):
            for col, txt in enumerate(row):
                is_op  = txt in ("÷", "×", "−", "+", "=")
                is_clr = txt in ("C", "CE")
                bg = ACCENT if txt == "=" else "#3d1520" if is_op else "#250d12" if is_clr else "#1e1e35"
                fg = WHITE  if txt == "=" else ACCENT    if is_op or is_clr          else GRAY1
                cv = tk.Canvas(bf, width=66, height=66, bg="#1a1a2e",
                               highlightthickness=0, cursor="hand2")
                cv.grid(row=r, column=col, padx=4, pady=4)
                rid = draw_rounded_rect(cv, 2, 2, 64, 64, r=12, fill=bg, outline="#2a2a4a")
                cv.create_text(33, 33, text=txt, font=("Segoe UI", 16, "bold"), fill=fg)
                cv.bind("<Button-1>", lambda e, v=txt: self._click(v))

    def _click(self, v):
        if self.paused:
            return
        mp = {"÷": "/", "×": "*", "−": "-", "+": "+"}
        if v == "=":
            try:
                res = eval(self.expr)
                res = int(res) if isinstance(res, float) and res.is_integer() else round(res, 10)
                self.expr_lbl.config(text=self.expr + " =")
                self.expr = str(res)
                self.disp.config(text=self.expr)
            except:
                self.disp.config(text="Ошибка")
                self.expr = ""
        elif v == "C":
            self.expr = ""
            self.disp.config(text="0")
            self.expr_lbl.config(text="")
        elif v == "CE":
            self.expr = self.expr[:-1]
            self.disp.config(text=self.expr or "0")
        elif v == "±":
            self.expr = self.expr[1:] if self.expr.startswith("-") else ("-" + self.expr if self.expr else "")
            self.disp.config(text=self.expr or "0")
        elif v == "%":
            try:
                self.expr = str(eval(self.expr) / 100)
                self.disp.config(text=self.expr)
            except:
                pass
        else:
            self.expr += mp.get(v, v)
            self.disp.config(text=self.expr)
            self.expr_lbl.config(text="")


# ─────────────────────────────────────────────
#  NOTEPAD
# ─────────────────────────────────────────────

class Notepad(BaseApp):
    def __init__(self, parent, on_close_callback=None, on_focus_callback=None):
        super().__init__(parent, on_close_callback, on_focus_callback)
        self.win = tk.Toplevel(parent)
        self.win.title("Блокнот")
        self.win.geometry("680x520")
        self.win.configure(bg="#1a1a2e")
        self.file = None
        self.ta = None
        self._build()
        self.win.protocol("WM_DELETE_WINDOW", self._on_close)
        self.win.bind("<FocusIn>", self._on_focus)

    def set_paused(self, paused):
        super().set_paused(paused)
        if self.ta and self.ta.winfo_exists():
            self.ta.config(state="disabled" if paused else "normal")

    def _build(self):
        mb = tk.Menu(self.win, bg="#0d0d1a", fg=WHITE, activebackground=ACCENT, activeforeground=WHITE)
        self.win.config(menu=mb)
        fm = tk.Menu(mb, tearoff=0, bg="#161630", fg=WHITE, activebackground=ACCENT, activeforeground=WHITE)
        mb.add_cascade(label="Файл", menu=fm)
        fm.add_command(label="Новый",          command=self._new)
        fm.add_command(label="Открыть…",       command=self._open)
        fm.add_command(label="Сохранить",      command=self._save)
        fm.add_command(label="Сохранить как…", command=self._save_as)
        fm.add_separator()
        fm.add_command(label="Закрыть",        command=self._on_close)
        em = tk.Menu(mb, tearoff=0, bg="#161630", fg=WHITE, activebackground=ACCENT, activeforeground=WHITE)
        mb.add_cascade(label="Правка", menu=em)
        em.add_command(label="Копировать", command=lambda: self.ta.event_generate("<<Copy>>"))
        em.add_command(label="Вырезать",   command=lambda: self.ta.event_generate("<<Cut>>"))
        em.add_command(label="Вставить",   command=lambda: self.ta.event_generate("<<Paste>>"))

        self.ta = scrolledtext.ScrolledText(
            self.win, wrap="word", font=("Consolas", 12),
            bg="#0d0d1a", fg=WHITE, insertbackground=WHITE,
            selectbackground=ACCENT, relief="flat", padx=12, pady=12)
        self.ta.pack(fill="both", expand=True)

        self.status = tk.Label(self.win, text="Готово", bg="#161630", fg=TEXT_DIM,
                                font=("Segoe UI", 8), anchor="w", padx=8)
        self.status.pack(fill="x")
        self.ta.bind("<Key>", self._update_status)

    def _update_status(self, _=None):
        content = self.ta.get("1.0", "end-1c")
        self.status.config(text=f"Строк: {content.count(chr(10))+1}  Символов: {len(content)}")

    def _new(self):
        self.ta.delete("1.0", "end"); self.file = None; self.win.title("Блокнот")

    def _open(self):
        p = filedialog.askopenfilename(initialdir=DOCUMENTS_FOLDER,
                                        filetypes=[("Текст", "*.txt"), ("Все", "*.*")])
        if p:
            try:
                content = open(p, encoding="utf-8").read()
                self.ta.delete("1.0", "end"); self.ta.insert("1.0", content)
                self.file = p; self.win.title(f"Блокнот — {os.path.basename(p)}")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def _save(self):
        self._write(self.file) if self.file else self._save_as()

    def _save_as(self):
        p = filedialog.asksaveasfilename(initialdir=DOCUMENTS_FOLDER,
                                          defaultextension=".txt",
                                          filetypes=[("Текст", "*.txt"), ("Все", "*.*")])
        if p:
            self.file = p; self._write(p)
            self.win.title(f"Блокнот — {os.path.basename(p)}")

    def _write(self, path):
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.ta.get("1.0", "end-1c"))
            self.status.config(text="Сохранено")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))


# ─────────────────────────────────────────────
#  FILE MANAGER
# ─────────────────────────────────────────────

class FileManager(BaseApp):
    def __init__(self, parent, on_close_callback=None, on_focus_callback=None, get_open_apps=None):
        super().__init__(parent, on_close_callback, on_focus_callback)
        self.win = tk.Toplevel(parent)
        self.win.title("Файловый менеджер")
        self.win.geometry("860x520")
        self.win.configure(bg="#1a1a2e")
        self.current_path = DOCUMENTS_FOLDER
        self.get_open_apps = get_open_apps
        self._build()
        self._refresh()
        self.win.protocol("WM_DELETE_WINDOW", self._on_close)
        self.win.bind("<FocusIn>", self._on_focus)

    def _build(self):
        hdr = tk.Frame(self.win, bg="#161630", pady=8, padx=8)
        hdr.pack(fill="x")
        tk.Label(hdr, text="📁", font=("Segoe UI", 14), bg="#161630").pack(side="left", padx=5)
        self.path_lbl = tk.Label(hdr, text=self.current_path, font=("Segoe UI", 9),
                                  bg="#161630", fg=TEXT_DIM)
        self.path_lbl.pack(side="left", padx=5, fill="x", expand=True)

        bf = tk.Frame(self.win, bg="#1a1a2e", pady=6)
        bf.pack(fill="x", padx=10)
        for txt, cmd, color in [
            ("📄 Новый файл",   self._create_file,   "#27ae60"),
            ("📁 Новая папка",  self._create_folder, "#2980b9"),
            ("🗑 Удалить",      self._delete_item,   "#c0392b"),
            ("📝 Открыть",      self._open_item,     "#f39c12"),
            ("🔄 Обновить",     self._refresh,       "#7f8c8d"),
        ]:
            tk.Button(bf, text=txt, command=cmd, bg=color, fg=WHITE,
                      relief="flat", padx=10, pady=3, cursor="hand2").pack(side="left", padx=4)

        lf = tk.Frame(self.win, bg="#1a1a2e")
        lf.pack(fill="both", expand=True, padx=10, pady=8)

        style = ttk.Style()
        style.configure("FM.Treeview", background="#0d0d1a", foreground=WHITE,
                        fieldbackground="#0d0d1a", rowheight=28, font=("Segoe UI", 10))
        style.configure("FM.Treeview.Heading", background="#161630", foreground=TEXT_DIM,
                        font=("Segoe UI", 9, "bold"))
        style.map("FM.Treeview", background=[("selected", ACCENT2)])

        self.tree = ttk.Treeview(lf, columns=("Имя", "Размер", "Изменён"),
                                  show="headings", style="FM.Treeview")
        self.tree.heading("Имя",     text="Имя");       self.tree.column("Имя",     width=380)
        self.tree.heading("Размер",  text="Размер");    self.tree.column("Размер",  width=120)
        self.tree.heading("Изменён", text="Изменён");   self.tree.column("Изменён", width=180)
        sb = ttk.Scrollbar(lf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", lambda e: self._open_item())

    def _refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        if self.current_path != DOCUMENTS_FOLDER:
            self.tree.insert("", "end", values=("🔝 .. (Наверх)", "", ""))
        try:
            items = os.listdir(self.current_path)
            folders = sorted([x for x in items if os.path.isdir(os.path.join(self.current_path, x))])
            files   = sorted([x for x in items if os.path.isfile(os.path.join(self.current_path, x))])
            for name in folders:
                fp = os.path.join(self.current_path, name)
                mt = datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%d.%m.%Y %H:%M")
                self.tree.insert("", "end", values=(f"📁 {name}", "Папка", mt))
            for name in files:
                fp   = os.path.join(self.current_path, name)
                size = os.path.getsize(fp)
                sz   = f"{size} B" if size < 1024 else f"{size/1024:.1f} KB" if size < 1048576 else f"{size/1048576:.1f} MB"
                mt   = datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%d.%m.%Y %H:%M")
                icon = "📄" if name.endswith(".txt") else "📄"
                self.tree.insert("", "end", values=(f"{icon} {name}", sz, mt))
        except Exception as e:
            add_log(f"Ошибка чтения папки: {e}")

    def _create_file(self):
        name = simpledialog.askstring("Создать файл", "Имя файла:", parent=self.win)
        if name:
            if not name.endswith(".txt"):
                name += ".txt"
            try:
                open(os.path.join(self.current_path, name), "w").close()
                self._refresh()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def _create_folder(self):
        name = simpledialog.askstring("Создать папку", "Имя папки:", parent=self.win)
        if name:
            try:
                os.makedirs(os.path.join(self.current_path, name))
                self._refresh()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def _delete_item(self):
        sel = self.tree.selection()
        if not sel:
            return messagebox.showwarning("Внимание", "Выберите элемент", parent=self.win)
        name = self.tree.item(sel[0])["values"][0]
        for pfx in ("📁 ", "📄 ", "🔝 "):
            name = name.replace(pfx, "")
        if name == ".. (Наверх)":
            return
        fp = os.path.join(self.current_path, name)
        if messagebox.askyesno("Удаление", f"Удалить {name}?", parent=self.win):
            try:
                shutil.rmtree(fp) if os.path.isdir(fp) else os.remove(fp)
                self._refresh()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def _open_item(self):
        sel = self.tree.selection()
        if not sel:
            return
        name = self.tree.item(sel[0])["values"][0]
        for pfx in ("📁 ", "📄 ", "🔝 "):
            name = name.replace(pfx, "")
        if name == ".. (Наверх)":
            self.current_path = os.path.dirname(self.current_path)
            self.path_lbl.config(text=self.current_path)
            self._refresh()
            return
        fp = os.path.join(self.current_path, name)
        if os.path.isdir(fp):
            self.current_path = fp
            self.path_lbl.config(text=fp)
            self._refresh()
        else:
            self._edit_text(fp, name)

    def _edit_text(self, fp, name):
        try:
            content = open(fp, encoding="utf-8", errors="replace").read()
            ew = tk.Toplevel(self.win); ew.title(f"Редактор — {name}"); ew.geometry("700x480")
            ew.configure(bg="#1a1a2e")
            ta = scrolledtext.ScrolledText(ew, wrap="word", font=("Consolas", 11),
                                           bg="#0d0d1a", fg=WHITE, insertbackground=WHITE)
            ta.pack(fill="both", expand=True, padx=8, pady=8)
            ta.insert("1.0", content)
            bf = tk.Frame(ew, bg="#1a1a2e", pady=6); bf.pack(fill="x")
            def save():
                try:
                    open(fp, "w", encoding="utf-8").write(ta.get("1.0", "end-1c"))
                    messagebox.showinfo("Успех", "Сохранено!", parent=ew); ew.destroy()
                except Exception as e:
                    messagebox.showerror("Ошибка", str(e))
            tk.Button(bf, text="💾 Сохранить", command=save, bg="#27ae60", fg=WHITE, padx=16, pady=4, cursor="hand2").pack(side="left", padx=8)
            tk.Button(bf, text="❌ Отмена", command=ew.destroy, bg="#c0392b", fg=WHITE, padx=16, pady=4, cursor="hand2").pack(side="left")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))


# ─────────────────────────────────────────────
#  PROCESS MODEL
# ─────────────────────────────────────────────

class Process:
    def __init__(self, pid, name, status="running"):
        self.pid        = pid
        self.name       = name
        self.status     = status
        self.cpu        = random.randint(0, 60)
        self.memory     = random.randint(10, 512)
        self.start_time = datetime.now().strftime("%H:%M:%S")

    def tick(self):
        if self.status == "running":
            self.cpu = max(0, min(100, self.cpu + random.randint(-8, 8)))
        else:
            self.cpu = 0


# ─────────────────────────────────────────────
#  TASK MANAGER
# ─────────────────────────────────────────────

class TaskManager(BaseApp):
    HIDDEN = {"System", "Explorer", "ServiceHost", "DriverManager"}

    def __init__(self, parent, processes, next_pid_ref,
                 on_process_action=None, on_close_callback=None, on_focus_callback=None):
        super().__init__(parent, on_close_callback, on_focus_callback)
        self.win = tk.Toplevel(parent)
        self.win.title("Диспетчер задач")
        self.win.geometry("850x540")
        self.win.configure(bg="#1a1a2e")
        self.all_processes     = processes
        self.next_pid          = next_pid_ref
        self.on_process_action = on_process_action
        self._auto_id          = None
        self.cpu_history       = [0] * 60
        self._build()
        self.win.protocol("WM_DELETE_WINDOW", self._on_close)
        self.win.bind("<FocusIn>", self._on_focus)
        self._schedule()

    def _visible(self):
        return [p for p in self.all_processes if p.name not in self.HIDDEN]

    def _on_close(self):
        if self._auto_id:
            try: self.win.after_cancel(self._auto_id)
            except: pass
        self.closed = True
        if self.on_close_callback:
            self.on_close_callback(self)
        if self.win and self.win.winfo_exists():
            self.win.destroy()

    def _schedule(self):
        if self.closed:
            return
        self._refresh()
        self._auto_id = self.win.after(1500, self._schedule)

    def _build(self):
        hdr = tk.Frame(self.win, bg="#161630", pady=10)
        hdr.pack(fill="x")
        tk.Label(hdr, text="📊  Диспетчер задач", font=("Segoe UI", 14, "bold"),
                 bg="#161630", fg=WHITE).pack(side="left", padx=16)
        self.stats_lbl = tk.Label(hdr, text="", bg="#161630", fg=TEXT_DIM, font=("Segoe UI", 9))
        self.stats_lbl.pack(side="right", padx=16)

        gf = tk.Frame(self.win, bg="#0d0d1a", padx=12, pady=6)
        gf.pack(fill="x")
        tk.Label(gf, text="Загрузка CPU", font=("Segoe UI", 8), bg="#0d0d1a", fg=TEXT_DIM).pack(anchor="w")
        self.cpu_canvas = tk.Canvas(gf, height=70, bg="#0d0d1a", highlightthickness=0)
        self.cpu_canvas.pack(fill="x", pady=(2, 0))

        style = ttk.Style()
        style.theme_use("default")
        style.configure("TM.Treeview", background="#0d0d1a", foreground=WHITE,
                        fieldbackground="#0d0d1a", rowheight=26, font=("Consolas", 10))
        style.configure("TM.Treeview.Heading", background="#161630", foreground=TEXT_DIM,
                        font=("Segoe UI", 9, "bold"))
        style.map("TM.Treeview", background=[("selected", ACCENT2)])

        tf = tk.Frame(self.win, bg="#1a1a2e")
        tf.pack(fill="both", expand=True, padx=12, pady=6)
        cols = [("PID",60),("Имя",200),("Статус",110),("CPU %",70),("RAM МБ",80),("Запуск",100)]
        self.tree = ttk.Treeview(tf, columns=[c[0] for c in cols], show="headings", style="TM.Treeview")
        for col, w in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")
        self.tree.column("Имя", anchor="w")
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        bf = tk.Frame(self.win, bg="#1a1a2e", pady=8)
        bf.pack(fill="x")
        for txt, cmd, color in [
            ("⏸ Приостановить", self._pause,  "#f39c12"),
            ("▶ Возобновить",   self._resume, "#27ae60"),
            ("⏹ Завершить",     self._stop,   "#c0392b"),
        ]:
            tk.Button(bf, text=txt, command=cmd, bg=color, fg=WHITE,
                      relief="flat", padx=14, pady=5, cursor="hand2").pack(side="left", padx=5)
        self.status_lbl = tk.Label(bf, text="", bg="#1a1a2e", fg=TEXT_DIM, font=("Segoe UI", 9))
        self.status_lbl.pack(side="right", padx=12)

    def _draw_graph(self):
        c = self.cpu_canvas
        if not c.winfo_exists():
            return
        c.delete("all")
        W = c.winfo_width() or 800
        H = 70
        c.create_rectangle(0, 0, W, H, fill="#0d0d1a", outline="")
        for y in range(0, H, 17):
            c.create_line(0, y, W, y, fill="#1e1e30")
        pts = self.cpu_history[-(W):] if len(self.cpu_history) > W else self.cpu_history
        if len(pts) < 2:
            return
        dx = (W - 10) / max(len(pts) - 1, 1)
        coords = []
        for i, v in enumerate(pts):
            coords += [5 + int(i * dx), int(H - v * H / 100)]
        fill_pts = [5, H] + coords + [W, H]
        c.create_polygon(fill_pts, fill="#3d1520", outline="")
        c.create_line(coords, fill=ACCENT, width=2, smooth=True)
        c.create_text(W - 5, 4, text=f"{pts[-1]}%", anchor="ne",
                      font=("Segoe UI", 9, "bold"), fill=ACCENT)

    def _refresh(self):
        if self.closed or not self.tree.winfo_exists():
            return
        for p in self.all_processes:
            p.tick()
        vis = self._visible()
        avg = int(sum(p.cpu for p in vis) / max(len(vis), 1)) if vis else 0
        self.cpu_history.append(avg)
        if len(self.cpu_history) > 200:
            self.cpu_history = self.cpu_history[-200:]
        self._draw_graph()

        running = sum(1 for p in vis if p.status == "running")
        self.stats_lbl.config(text=f"Всего: {len(vis)}  |  Активных: {running}")

        sel_pid = None
        sel = self.tree.selection()
        if sel:
            try: sel_pid = self.tree.item(sel[0])["values"][0]
            except: pass
        for row in self.tree.get_children():
            self.tree.delete(row)
        for p in vis:
            status_txt = "▶ Активен" if p.status == "running" else "⏸ Приост."
            tag = ("paused",) if p.status == "paused" else ()
            self.tree.insert("", "end", tags=tag,
                             values=(p.pid, p.name, status_txt, f"{p.cpu}%", p.memory, p.start_time))
        self.tree.tag_configure("paused", foreground="#f39c12")
        if sel_pid:
            for row in self.tree.get_children():
                if self.tree.item(row)["values"][0] == sel_pid:
                    self.tree.selection_set(row)
                    break
        self.status_lbl.config(text=f"CPU avg: {avg}%  |  {datetime.now().strftime('%H:%M:%S')}")

    def _selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Выберите процесс", parent=self.win)
            return None
        pid = self.tree.item(sel[0])["values"][0]
        for p in self.all_processes:
            if p.pid == pid and p.name not in self.HIDDEN:
                return p
        return None

    def _pause(self):
        p = self._selected()
        if p and p.status == "running":
            p.status = "paused"
            if self.on_process_action: self.on_process_action("pause", p.pid)
            self._refresh()

    def _resume(self):
        p = self._selected()
        if p and p.status == "paused":
            p.status = "running"
            if self.on_process_action: self.on_process_action("resume", p.pid)
            self._refresh()

    def _stop(self):
        p = self._selected()
        if p and messagebox.askyesno("Завершение", f"Завершить «{p.name}»?", parent=self.win):
            if self.on_process_action: self.on_process_action("stop", p.pid)
            self._refresh()


# ─────────────────────────────────────────────
#  TASKBAR BUTTON
# ─────────────────────────────────────────────

class TaskbarAppButton(tk.Frame):
    def __init__(self, parent, name, on_click):
        super().__init__(parent, bg="#404060", padx=10, pady=3, cursor="hand2")
        self.lbl = tk.Label(self, text=name, bg="#404060", fg=WHITE, font=("Segoe UI", 9))
        self.lbl.pack()
        for w in (self, self.lbl):
            w.bind("<Button-1>", lambda e: on_click())

    def set_active(self, active):
        color = ACCENT if active else "#404060"
        self.config(bg=color); self.lbl.config(bg=color)


# ─────────────────────────────────────────────
#  SHUTDOWN DIALOG
# ─────────────────────────────────────────────

class ShutdownDialog:
    def __init__(self, parent, on_shutdown):
        self.win = tk.Toplevel(parent)
        self.win.title("Завершение работы")
        self.win.geometry("380x260")
        self.win.configure(bg="#1a1a2e")
        self.win.resizable(False, False)
        self.win.attributes("-topmost", True)
        self.win.grab_set()
        sw = self.win.winfo_screenwidth(); sh = self.win.winfo_screenheight()
        self.win.geometry(f"380x260+{(sw-380)//2}+{(sh-260)//2}")

        c = tk.Canvas(self.win, width=380, height=260, bg="#1a1a2e", highlightthickness=0)
        c.place(x=0, y=0)
        draw_rounded_rect(c, 15, 15, 365, 245, r=14, fill="#161630", outline="#3a3a5c")
        c.create_text(190, 65,  text="⏻",                        font=("Segoe UI", 34),      fill=ACCENT)
        c.create_text(190, 110, text="Завершение работы",         font=("Segoe UI", 14, "bold"), fill=WHITE)
        c.create_text(190, 138, text="Выключить компьютер?",      font=("Segoe UI", 10),      fill=TEXT_DIM)

        ok = tk.Canvas(self.win, width=110, height=38, bg="#1a1a2e", highlightthickness=0, cursor="hand2")
        ok.place(x=60, y=185)
        draw_rounded_rect(ok, 0, 0, 110, 38, r=8, fill=ACCENT, outline="")
        ok.create_text(55, 19, text="Выключить", font=("Segoe UI", 10, "bold"), fill=WHITE)
        ok.bind("<Button-1>", lambda e: [self.win.destroy(), on_shutdown()])

        cn = tk.Canvas(self.win, width=110, height=38, bg="#1a1a2e", highlightthickness=0, cursor="hand2")
        cn.place(x=210, y=185)
        draw_rounded_rect(cn, 0, 0, 110, 38, r=8, fill="#555577", outline="")
        cn.create_text(55, 19, text="Отмена", font=("Segoe UI", 10, "bold"), fill=WHITE)
        cn.bind("<Button-1>", lambda e: self.win.destroy())


# ─────────────────────────────────────────────
#  MINI OS
# ─────────────────────────────────────────────

class MiniOS:
    def __init__(self, root, username):
        self.root      = root
        self.username  = username
        self.root.title(f"RomanovaIV OS — {username}")
        self.root.geometry("1200x700")
        self.root.minsize(900, 600)

        self.processes    = []
        self.next_pid     = [1]
        self.open_apps    = {}   # app_obj -> {pid, name, button}
        self.active_app   = None
        self._start_menu_win = None

        self._init_processes()
        self._build_desktop()
        self._build_taskbar()
        self._start_clock()
        self._start_cpu()
        self.root.protocol("WM_DELETE_WINDOW", self._show_shutdown_dialog)
        add_log(f"OS started. User: {username}")

    # ── Processes ─────────────────────────────

    def _init_processes(self):
        for name in ["System", "Explorer", "ServiceHost", "DriverManager"]:
            self.processes.append(Process(self.next_pid[0], name))
            self.next_pid[0] += 1

    def _register_app(self, app, name):
        pid = self.next_pid[0]
        self.processes.append(Process(pid, name))
        self.next_pid[0] += 1

        btn = TaskbarAppButton(self.tb_apps_frame, name,
                               on_click=lambda a=app: self._focus_app(a))
        btn.pack(side="left", padx=2, pady=6)
        self.open_apps[app] = {"pid": pid, "name": name, "button": btn}

    def _unregister_app(self, app):
        if app not in self.open_apps:
            return
        data = self.open_apps.pop(app)
        for p in self.processes[:]:
            if p.pid == data["pid"]:
                self.processes.remove(p)
                break
        try: data["button"].destroy()
        except: pass
        if self.active_app is app:
            self.active_app = None

    def _focus_app(self, app):
        if app not in self.open_apps or app.closed:
            return
        app.focus_window()
        self.active_app = app
        for a, d in self.open_apps.items():
            d["button"].set_active(a is app)

    def _on_process_action(self, action, pid):
        for app, data in list(self.open_apps.items()):
            if data["pid"] == pid and not app.closed:
                if   action == "pause":  app.set_paused(True)
                elif action == "resume": app.set_paused(False)
                elif action == "stop":   self._close_app(app)
                break

    def _close_app(self, app):
        self._unregister_app(app)
        app.force_close()

    # ── Desktop ───────────────────────────────

    def _build_desktop(self):
        self.desktop = tk.Canvas(self.root, bg=WALLPAPER_COLORS[0], highlightthickness=0)
        self.desktop.pack(fill="both", expand=True)
        self.desktop.bind("<Configure>", self._on_desktop_configure)

        # Часы по центру
        self.desktop_clock = self.desktop.create_text(
            0, 0, text="", font=("Segoe UI", 48, "bold"), fill="#404060", anchor="center")
        self.desktop_date = self.desktop.create_text(
            0, 0, text="", font=("Segoe UI", 14), fill="#3a3a5c", anchor="center")

        # Иконки рисуем прямо на Canvas
        self._create_canvas_icons()

        self.root.update_idletasks()
        self._draw_wallpaper()

    def _create_canvas_icons(self):
        """Рисует иконки прямо на Canvas — никаких виджетов, никакого чужеродного фона."""
        self._icon_data = []  # (bg_id, em_id, lb_id, cmd)

        icons = [
            ("📊", "Диспетчер\nзадач",  self._open_task_manager),
            ("📝", "Блокнот",            self._open_notepad),
            ("🧮", "Калькулятор",        self._open_calculator),
            ("📁", "Файлы",              self._open_file_manager),
        ]

        X0, Y0   = 24, 20    # верхний левый угол первой иконки
        ROW_H    = 108        # шаг по вертикали

        for i, (em, lbl, cmd) in enumerate(icons):
            cx = X0 + 40          # центр X иконки
            cy = Y0 + i * ROW_H + 40   # центр Y

            bg_id = self.desktop.create_rectangle(
                cx - 36, cy - 38, cx + 36, cy + 38,
                fill="", outline="", tags="icons")
            em_id = self.desktop.create_text(
                cx, cy - 6, text=em,
                font=("Segoe UI Emoji", 26), fill=WHITE,
                anchor="center", tags="icons")
            lb_id = self.desktop.create_text(
                cx, cy + 28, text=lbl,
                font=("Segoe UI", 8, "bold"), fill=WHITE,
                anchor="center", width=80, justify="center", tags="icons")

            self._icon_data.append((bg_id, em_id, lb_id, cmd))

        self.desktop.tag_bind("icons", "<Double-Button-1>", self._icon_dblclick)
        self.desktop.tag_bind("icons", "<Enter>",           self._icon_enter)
        self.desktop.tag_bind("icons", "<Leave>",           self._icon_leave)

    def _find_icon_entry(self, item_id):
        for entry in self._icon_data:
            if item_id in entry[:3]:
                return entry
        return None

    def _icon_enter(self, event):
        item  = self.desktop.find_withtag("current")
        if not item: return
        entry = self._find_icon_entry(item[0])
        if entry:
            self.desktop.itemconfig(entry[0], fill="#404060", outline="#7a7aaa")
            self.desktop.config(cursor="hand2")

    def _icon_leave(self, event):
        item  = self.desktop.find_withtag("current")
        if not item: return
        entry = self._find_icon_entry(item[0])
        if entry:
            self.desktop.itemconfig(entry[0], fill="", outline="")
        self.desktop.config(cursor="")

    def _icon_dblclick(self, event):
        item  = self.desktop.find_withtag("current")
        if not item: return
        entry = self._find_icon_entry(item[0])
        if entry:
            entry[3]()   # команда

    def _on_desktop_configure(self, event):
        self._draw_wallpaper(event)

    def _draw_wallpaper(self, event=None):
        w = self.desktop.winfo_width()
        h = self.desktop.winfo_height()
        if w < 2 or h < 2:
            return
        self.desktop.delete("wallpaper")
        steps = 12
        for i in range(steps):
            r = int(0x1a + (0x0f - 0x1a) * i / steps)
            g = int(0x1a + (0x3a - 0x1a) * i / steps)
            b = int(0x2e + (0x60 - 0x2e) * i / steps)
            color = f"#{r:02x}{g:02x}{b:02x}"
            y0 = int(h * i / steps)
            y1 = int(h * (i + 1) / steps) + 1
            self.desktop.create_rectangle(0, y0, w, y1, fill=color, outline="", tags="wallpaper")

        # Иконки и часы — поверх обоев
        self.desktop.tag_raise("icons")
        self.desktop.tag_raise(self.desktop_clock)
        self.desktop.tag_raise(self.desktop_date)

        try:
            self.desktop.coords(self.desktop_clock, w // 2, h // 2 - 10)
            self.desktop.coords(self.desktop_date,  w // 2, h // 2 + 44)
        except:
            pass

    # ── Taskbar ───────────────────────────────

    def _build_taskbar(self):
        tb = tk.Frame(self.root, bg="#0d0d1a", height=52)
        tb.pack(side="bottom", fill="x")
        tb.pack_propagate(False)
        self.taskbar = tb

        tk.Button(tb, text="▶ Пуск", command=self._toggle_start,
                  bg=ACCENT, fg=WHITE, font=("Segoe UI", 10, "bold"),
                  padx=15, pady=8, relief="flat", cursor="hand2").pack(side="left", padx=(8,4), pady=8)

        tk.Frame(tb, width=1, bg="#404060", height=30).pack(side="left", pady=10)

        self.tb_apps_frame = tk.Frame(tb, bg="#0d0d1a")
        self.tb_apps_frame.pack(side="left", fill="x", expand=True, padx=4)

        right = tk.Frame(tb, bg="#0d0d1a")
        right.pack(side="right", padx=10)

        self.cpu_badge = tk.Label(right, text="CPU 0%", bg="#161630", fg=TEXT_DIM,
                                   font=("Consolas", 9), padx=8, pady=4)
        self.cpu_badge.pack(side="right", padx=6)

        self.tb_time = tk.Label(right, text="", bg="#0d0d1a", fg=WHITE,
                                 font=("Segoe UI", 11, "bold"))
        self.tb_time.pack(side="right", padx=4)
        self.tb_date = tk.Label(right, text="", bg="#0d0d1a", fg=TEXT_DIM,
                                 font=("Segoe UI", 8))
        self.tb_date.pack(side="right", padx=(0, 2))

        pw = tk.Label(right, text="⏻", bg="#0d0d1a", fg=GRAY1,
                      font=("Segoe UI", 16), cursor="hand2")
        pw.pack(side="right", padx=6)
        pw.bind("<Button-1>", lambda e: self._show_shutdown_dialog())

    # ── Start menu ────────────────────────────

    def _toggle_start(self):
        if self._start_menu_win and self._start_menu_win.winfo_exists():
            self._start_menu_win.destroy()
            self._start_menu_win = None
        else:
            self._show_start()

    def _show_start(self):
        rx = self.root.winfo_x();  ry = self.root.winfo_y()
        rh = self.root.winfo_height()
        sm = tk.Toplevel(self.root)
        sm.overrideredirect(True)
        sm.geometry(f"270x390+{rx+8}+{ry+rh-52-390}")
        sm.configure(bg="#0d0d1a")
        sm.attributes("-topmost", True)
        self._start_menu_win = sm

        c = tk.Canvas(sm, width=270, height=390, bg="#0d0d1a", highlightthickness=0)
        c.place(x=0, y=0)
        draw_rounded_rect(c, 0, 0, 270, 390, r=12, fill="#161630", outline="#404060")
        draw_rounded_rect(c, 0, 0, 270, 76,  r=12, fill=ACCENT2,   outline="")
        c.create_text(18, 40, text=f"👤  {self.username}",
                      font=("Segoe UI", 12, "bold"), fill=WHITE, anchor="w")

        frm = tk.Frame(sm, bg="#161630")
        frm.place(x=0, y=80, width=270, height=270)

        def item(emoji, label, cmd):
            def do():
                self._toggle_start(); cmd()
            tk.Button(frm, text=f"  {emoji}  {label}", command=do,
                      bg="#161630", fg=WHITE, activebackground="#1e1e35",
                      relief="flat", anchor="w", font=("Segoe UI", 10),
                      padx=8, pady=7, cursor="hand2").pack(fill="x", padx=8)

        item("📊", "Диспетчер задач",  self._open_task_manager)
        item("📝", "Блокнот",          self._open_notepad)
        item("🧮", "Калькулятор",      self._open_calculator)
        item("📁", "Файловый менеджер",self._open_file_manager)

        tk.Button(sm, text="⏻  Завершение работы",
                  command=lambda: [self._toggle_start(), self._show_shutdown_dialog()],
                  bg="#c0392b", fg=WHITE, font=("Segoe UI", 10, "bold"),
                  relief="flat", pady=8, cursor="hand2").place(x=10, y=355, width=250)

        sm.bind("<FocusOut>", lambda e: self._close_start())
        sm.focus_set()

    def _close_start(self):
        try:
            if self._start_menu_win and self._start_menu_win.winfo_exists():
                self._start_menu_win.destroy()
                self._start_menu_win = None
        except:
            pass

    # ── Clock / CPU ───────────────────────────

    def _start_clock(self):
        self._tick_clock()

    def _tick_clock(self):
        now = datetime.now()
        ts  = now.strftime("%H:%M")
        ds  = now.strftime("%d.%m.%Y")
        self.tb_time.config(text=ts)
        self.tb_date.config(text=ds)
        try:
            self.desktop.itemconfig(self.desktop_clock, text=ts)
            self.desktop.itemconfig(self.desktop_date,  text=ds)
        except:
            pass
        self.root.after(10000, self._tick_clock)

    def _start_cpu(self):
        self._tick_cpu()

    def _tick_cpu(self):
        for p in self.processes:
            p.tick()
        avg = int(sum(p.cpu for p in self.processes) / max(len(self.processes), 1))
        color = ACCENT if avg > 70 else ("#f39c12" if avg > 40 else TEXT_DIM)
        self.cpu_badge.config(text=f"CPU {avg}%", fg=color)
        self.root.after(1500, self._tick_cpu)

    # ── App launchers ─────────────────────────

    def _open_task_manager(self):
        app = TaskManager(self.root, self.processes, self.next_pid,
                          self._on_process_action,
                          lambda a: self._unregister_app(a),
                          lambda a: self._focus_app(a))
        self._register_app(app, "Диспетчер задач")

    def _open_notepad(self):
        app = Notepad(self.root,
                      lambda a: self._unregister_app(a),
                      lambda a: self._focus_app(a))
        self._register_app(app, "Блокнот")

    def _open_calculator(self):
        app = Calculator(self.root,
                         lambda a: self._unregister_app(a),
                         lambda a: self._focus_app(a))
        self._register_app(app, "Калькулятор")

    def _open_file_manager(self):
        app = FileManager(self.root,
                          lambda a: self._unregister_app(a),
                          lambda a: self._focus_app(a),
                          self._get_open_apps_list)
        self._register_app(app, "Файловый менеджер")

    def _get_open_apps_list(self):
        result = []
        for app, data in self.open_apps.items():
            if not app.closed:
                status = next((p.status for p in self.processes if p.pid == data["pid"]), "running")
                result.append((data["name"], data["pid"], status))
        return result

    # ── Shutdown ──────────────────────────────

    def _show_shutdown_dialog(self):
        ShutdownDialog(self.root, self._exit)

    def _exit(self):
        add_log("Shutdown")
        self.root.quit()
        self.root.destroy()


# ─────────────────────────────────────────────
#  BOOT
# ─────────────────────────────────────────────

def _boot():
    root = tk.Tk()
    root.withdraw()

    def on_login(username):
        root.destroy()
        main_root = tk.Tk()
        MiniOS(main_root, username)
        main_root.mainloop()

    LoginWindow(root, on_login)
    root.mainloop()


if __name__ == "__main__":
    _boot()
