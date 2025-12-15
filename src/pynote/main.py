# src/pynote/main.py
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
import os
from . import themes

APP_TITLE = "PyNote"


class PyNoteApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry('800x600')
        self._filepath = None
        self._settings = self._load_settings()
        self._create_widgets()
        self._create_menu()
        self._bind_shortcuts()
        # apply saved theme
        self._apply_theme(self._settings.get('theme', 'light'))

    def _create_widgets(self):
        # Simple toolbar with small consistent icons (easy for beginners)
        self.toolbar = ttk.Frame(self)
        self.toolbar.pack(side='top', fill='x', padx=6, pady=6)

        def _ppm_solid(w, h, r, g, b):
            header = f"P3\n{w} {h}\n255\n"
            pixel = f"{r} {g} {b} "
            rows = (pixel * w + "\n") * h
            return header + rows

        # store icons on the instance so they are not garbage-collected
        self._icons = {}
        try:
            self._icons['new'] = tk.PhotoImage(data=_ppm_solid(16, 16, 48, 120, 48))
            self._icons['open'] = tk.PhotoImage(data=_ppm_solid(16, 16, 48, 48, 120))
            self._icons['save'] = tk.PhotoImage(data=_ppm_solid(16, 16, 160, 110, 48))
        except Exception:
            # if icon creation fails, fall back to no-image buttons
            self._icons['new'] = None
            self._icons['open'] = None
            self._icons['save'] = None

        if self._icons['new']:
            new_btn = ttk.Button(self.toolbar, image=self._icons['new'], text=' New', compound='left', command=self.new_file)
            open_btn = ttk.Button(self.toolbar, image=self._icons['open'], text=' Open', compound='left', command=self.open_file)
            save_btn = ttk.Button(self.toolbar, image=self._icons['save'], text=' Save', compound='left', command=self.save_file)
        else:
            new_btn = ttk.Button(self.toolbar, text='New', command=self.new_file)
            open_btn = ttk.Button(self.toolbar, text='Open', command=self.open_file)
            save_btn = ttk.Button(self.toolbar, text='Save', command=self.save_file)

        new_btn.pack(side='left', padx=(0, 6))
        open_btn.pack(side='left', padx=(0, 6))
        save_btn.pack(side='left')

        # theme toggle
        self._theme_btn = ttk.Button(self.toolbar, text='Toggle Theme', command=self._toggle_theme)
        self._theme_btn.pack(side='right')

        # Text widget with scrollbar
        self.text = tk.Text(self, wrap='word', undo=True)
        self.vsb = ttk.Scrollbar(self, orient='vertical', command=self.text.yview)
        self.text.configure(yscrollcommand=self.vsb.set)
        self.vsb.pack(side='right', fill='y')
        self.text.pack(side='left', fill='both', expand=True)

        # status bar
        self.status = tk.StringVar()
        self.status.set('Ln 1, Col 0')
        self.status_bar = ttk.Label(self, textvariable=self.status, anchor='w')
        self.status_bar.pack(side='bottom', fill='x')

        # update cursor position
        self.text.bind('<KeyRelease>', self._update_status)
        self.text.bind('<ButtonRelease>', self._update_status)

    def _create_menu(self):
        menu = tk.Menu(self)
        filemenu = tk.Menu(menu, tearoff=0)
        filemenu.add_command(label='New', command=self.new_file)
        filemenu.add_command(label='Open', command=self.open_file)
        filemenu.add_command(label='Save', command=self.save_file)
        filemenu.add_command(label='Save As', command=self.save_as)
        filemenu.add_command(label='Shortcuts...', command=self.open_shortcuts_dialog)
        filemenu.add_separator()
        filemenu.add_command(label='Exit', command=self.quit)
        menu.add_cascade(label='File', menu=filemenu)
        self.config(menu=menu)

    def _load_settings(self):
        cfg = {}
        path = os.path.join(os.path.dirname(__file__), 'settings.json')
        try:
            if os.path.isfile(path):
                with open(path, 'r', encoding='utf-8') as f:
                    cfg = json.load(f)
        except Exception:
            cfg = {}
        return cfg

    def _save_settings(self):
        path = os.path.join(os.path.dirname(__file__), 'settings.json')
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(self._settings, f)
        except Exception:
            pass

    def _apply_theme(self, name):
        theme = themes.get_theme('dark' if str(name).lower().startswith('d') else 'light')
        # window
        try:
            self.configure(bg=theme['bg'])
        except Exception:
            pass
        # toolbar and status
        try:
            self.toolbar.configure(style='ToolBar.TFrame')
        except Exception:
            pass
        self.status_bar.configure(background=theme.get('status_bg', theme['bg']), foreground=theme.get('status_fg', theme['fg']))
        # text widget
        try:
            txt = getattr(self, 'text', None)
            if txt:
                themes.apply_theme(txt, theme)
        except Exception:
            pass
        # update stored setting
        self._settings['theme'] = 'dark' if str(name).lower().startswith('d') else 'light'
        self._save_settings()

    def _toggle_theme(self):
        cur = self._settings.get('theme', 'light')
        new = 'dark' if cur == 'light' else 'light'
        self._apply_theme(new)

    def _bind_shortcuts(self):
        # load bindings from settings or use defaults
        self._bindings = self._settings.get('bindings', self._default_bindings())
        self._current_bound = {}
        self._apply_bindings()

    def _default_bindings(self):
        return {
            'save': '<Control-s>',
            'save_as': '<Control-Shift-S>',
            'open': '<Control-o>',
            'new': '<Control-n>',
            'undo': '<Control-z>',
            'redo': '<Control-y>',
        }

    def _normalize_seq(self, s):
        if not s:
            return ''
        t = s.strip()
        if t.startswith('<') and t.endswith('>'):
            return t
        t = t.replace('+', '-').replace('CTRL', 'Control').replace('ctrl', 'Control')
        t = t.replace(' ', '')
        parts = t.split('-')
        if len(parts) == 1:
            return f'<{parts[0]}>'
        mods = '-'.join([p.capitalize() for p in parts[:-1]])
        key = parts[-1].lower()
        return f'<{mods}-{key}>'

    def _apply_bindings(self):
        actions = {
            'save': lambda e=None: self.save_file(),
            'save_as': lambda e=None: self.save_as(),
            'open': lambda e=None: self.open_file(),
            'new': lambda e=None: self.new_file(),
            'undo': lambda e=None: self.text.event_generate('<<Undo>>') if hasattr(self, 'text') else None,
            'redo': lambda e=None: self.text.event_generate('<<Redo>>') if hasattr(self, 'text') else None,
        }
        # unbind previous
        for prev in list(self._current_bound.values()):
            if prev:
                try:
                    self.unbind(prev)
                except Exception:
                    pass
        self._current_bound.clear()

        for action, seq in self._bindings.items():
            norm = self._normalize_seq(seq)
            if not norm:
                continue
            handler = actions.get(action)
            if handler:
                try:
                    self.bind(norm, handler)
                    self._current_bound[action] = norm
                except Exception:
                    pass

    def open_shortcuts_dialog(self):
        dlg = tk.Toplevel(self)
        dlg.title('Shortcuts')
        dlg.transient(self)
        entries = {}

        defs = self._default_bindings()
        row = 0
        for action in ['save', 'save_as', 'open', 'new', 'undo', 'redo']:
            tk.Label(dlg, text=action.replace('_', ' ').title()+':').grid(row=row, column=0, sticky='w', padx=6, pady=4)
            val = self._bindings.get(action, defs.get(action, ''))
            e = tk.Entry(dlg)
            e.grid(row=row, column=1, padx=6, pady=4)
            e.insert(0, val)
            entries[action] = e
            row += 1

        def apply_changes():
            for a, ent in entries.items():
                v = ent.get().strip()
                self._bindings[a] = v
            self._settings['bindings'] = self._bindings
            self._save_settings()
            self._apply_bindings()
            dlg.destroy()

        def reset_defaults():
            for a, ent in entries.items():
                ent.delete(0, tk.END)
                ent.insert(0, defs.get(a, ''))

        btn_frame = ttk.Frame(dlg)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=8)
        ttk.Button(btn_frame, text='Apply', command=apply_changes).pack(side='left', padx=6)
        ttk.Button(btn_frame, text='Reset Defaults', command=reset_defaults).pack(side='left', padx=6)
        ttk.Button(btn_frame, text='Cancel', command=dlg.destroy).pack(side='left', padx=6)

    def new_file(self):
        if self._confirm_discard():
            self.text.delete('1.0', tk.END)
            self._filepath = None
            self.title(APP_TITLE)

    def open_file(self):
        if not self._confirm_discard():
            return
        path = filedialog.askopenfilename(
            filetypes=[('Text Files', '*.txt;*.md;*.py'), ('All Files', '*.*')]
        )
        if path:
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = f.read()
                self.text.delete('1.0', tk.END)
                self.text.insert('1.0', data)
                self._filepath = path
                self.title(f"{APP_TITLE} - {path}")
            except Exception as e:
                messagebox.showerror('Error', f'Failed to open file: {str(e)}')

    def save_file(self):
        if self._filepath:
            try:
                with open(self._filepath, 'w', encoding='utf-8') as f:
                    f.write(self.text.get('1.0', tk.END))
                self.text.edit_modified(False)
                messagebox.showinfo('Saved', 'File saved successfully')
            except Exception as e:
                messagebox.showerror('Error', f'Failed to save file: {str(e)}')
        else:
            self.save_as()

    def save_as(self):
        path = filedialog.asksaveasfilename(
            defaultextension='.txt',
            filetypes=[('Text Files', '*.txt;*.md;*.py'), ('All Files', '*.*')]
        )
        if path:
            try:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(self.text.get('1.0', tk.END))
                self._filepath = path
                # show just the filename in the window title
                self.title(f"{APP_TITLE} - {os.path.basename(path)}")
                self.text.edit_modified(False)
                messagebox.showinfo('Saved', 'File saved successfully')
            except Exception as e:
                messagebox.showerror('Error', f'Failed to save file: {str(e)}')

    def _update_status(self, event=None):
        idx = self.text.index(tk.INSERT).split('.')
        line = idx[0]
        col = idx[1]
        self.status.set(f'Ln {line}, Col {col}')

    def _confirm_discard(self):
        if self.text.edit_modified():
            resp = messagebox.askyesnocancel(
                'Unsaved changes',
                'You have unsaved changes. Save before continuing?'
            )
            if resp is None:
                return False
            if resp:
                self.save_file()
        return True


if __name__ == '__main__':
    app = PyNoteApp()
    app.mainloop()

