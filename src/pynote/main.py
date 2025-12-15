# src/pynote/main.py
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import tempfile
import platform

APP_TITLE = "PyNote"


class PyNoteApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry('800x600')

        # one entry per tab: {"text": Text, "path": str | None}
        self._tabs = []

        self._create_widgets()
        self._create_menu()
        self._bind_shortcuts()


    def _create_widgets(self):
        self.create_toolbar()

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(side='top', fill='both', expand=True)
        self.notebook.bind("<<NotebookTabChanged>>", self._update_status)

        self.status = tk.StringVar()
        self.status.set('Ln 1, Col 0')
        status_bar = ttk.Label(self, textvariable=self.status, anchor='w')
        status_bar.pack(side='bottom', fill='x')

        self._new_tab()


    def _create_menu(self):
        menu = tk.Menu(self)
        filemenu = tk.Menu(menu, tearoff=0)
        filemenu.add_command(label='New', command=self.new_file)
        filemenu.add_command(label='Open', command=self.open_file)
        filemenu.add_command(label='Save', command=self.save_file)
        filemenu.add_command(label='Save As', command=self.save_as)
        filemenu.add_command(label='Print', command=self.print_file)
        filemenu.add_separator()
        filemenu.add_command(label='Close Tab', command=self._close_current_tab)
        filemenu.add_command(label='Exit', command=self.quit)
        menu.add_cascade(label='File', menu=filemenu)
        self.config(menu=menu)
    
    def create_toolbar(parent):
        toolbar = tk.Frame(parent, bg="#2b2b2b", height=40)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        button_style = {
            "bg": "#404040",
            "fg": "#ffffff",
            "font": ("Arial", 10),
            "padx": 10,
            "pady": 5,
            "relief": tk.FLAT,
            "cursor": "hand2",
            "bd": 1,
            "activebackground": "#505050",
            "activeforeground": "#ffffff"
        }

        new_btn = tk.Button(toolbar, text="New", command=lambda: print("New file"), **button_style)
        new_btn.pack(side=tk.LEFT, padx=2)

        open_btn = tk.Button(toolbar, text="Open", command=lambda: print("Open file"), **button_style)
        open_btn.pack(side=tk.LEFT, padx=2)

        save_btn = tk.Button(toolbar, text="Save", command=lambda: print("Save file"), **button_style)
        save_btn.pack(side=tk.LEFT, padx=2)
        
        return toolbar
    
    def print_file(self):
        tab, _ = self._current_tab()
        text_widget = tab["text"]

        content = text_widget.get("1.0", tk.END)

        import os
        import tempfile
        import platform

        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode="w", encoding="utf-8") as tmp:
            tmp.write(content)
            tmp_path = tmp.name

        system = platform.system()

        try:
            if system == "Windows":
                os.startfile(tmp_path, "print")
            elif system == "Darwin":  # macOS
                os.system(f"lp '{tmp_path}'")
            else: 
                os.system(f"lp '{tmp_path}'")
        except Exception as e:
            messagebox.showerror("Print error", f"Failed to print: {e}")


    def _new_tab(self, content="", path=None):
        frame = ttk.Frame(self.notebook)
        frame.pack(fill="both", expand=True)

        text = tk.Text(frame, wrap='word', undo=True)
        vsb = ttk.Scrollbar(frame, orient='vertical', command=text.yview)
        text.configure(yscrollcommand=vsb.set)

        vsb.pack(side='right', fill='y')
        text.pack(side='left', fill='both', expand=True)

        text.insert("1.0", content)
        text.edit_modified(False)
        text.bind("<KeyRelease>", self._update_status)
        text.bind("<ButtonRelease-1>", self._update_status)

        idx = len(self._tabs)
        tab_name = (path if path else "Untitled").split("/")[-1]
        self.notebook.add(frame, text=tab_name)

        self._tabs.append({"text": text, "path": path})
        self.notebook.select(idx)
        self._update_window_title()

    def _current_tab(self):
        idx = self.notebook.index(self.notebook.select())
        return self._tabs[idx], idx

    def _close_current_tab(self):
        tab, idx = self._current_tab()
        if not self._confirm_discard_tab(tab):
            return
        self.notebook.forget(idx)
        del self._tabs[idx]
        if not self._tabs:
            self._new_tab()
        
    def _confirm_discard_tab(self, tab):
        text = tab["text"]
        if not text.edit_modified():
            return True
        resp = messagebox.askyesnocancel(
            'Unsaved changes',
            'You have unsaved changes in this tab. Save before closing?'
        )
        if resp is None:
            return False        
        if resp:                
            self.save_file()
        return True             

    def _confirm_discard(self):
        tab, _ = self._current_tab()
        return self._confirm_discard_tab(tab)



    def _bind_shortcuts(self):
        self.bind("<Control-s>", lambda e: self.save_file())
        self.bind("<Control-o>", lambda e: self.open_file())
        self.bind("<Control-n>", lambda e: self.new_file())
        self.bind("<Control-Shift-S>", lambda e: self.save_as())
        self.bind("<Control-w>", lambda e: self._close_current_tab())
        self.bind("<Control-p>", lambda e: self.print_file())


    def new_file(self):
        self._new_tab()

    def open_file(self):
        tab, idx = self._current_tab()
        if not self._confirm_discard_tab(tab):
            return

        path = filedialog.askopenfilename(
            filetypes=[('Text Files', '*.txt;*.md;*.py'), ('All Files', '*.*')]
        )
        if not path:
            return

        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = f.read()
            tab["text"].delete('1.0', tk.END)
            tab["text"].insert('1.0', data)
            tab["text"].edit_modified(False)
            tab["path"] = path
            self.notebook.tab(idx, text=path.split("/")[-1])
            self._update_window_title()
        except Exception as e:
            messagebox.showerror('Error', f'Failed to open file: {str(e)}')

    def save_file(self):
        tab, idx = self._current_tab()
        path = tab["path"]
        if not path:
            return self.save_as()

        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(tab["text"].get('1.0', tk.END))
            tab["text"].edit_modified(False)
            messagebox.showinfo('Saved', 'File saved successfully')
        except Exception as e:
            messagebox.showerror('Error', f'Failed to save file: {str(e)}')

    def save_as(self):
        tab, idx = self._current_tab()
        path = filedialog.asksaveasfilename(
            defaultextension='.txt',
            filetypes=[('Text Files', '*.txt;*.md;*.py'), ('All Files', '*.*')]
        )
        if not path:
            return

        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(tab["text"].get('1.0', tk.END))
            tab["path"] = path
            tab["text"].edit_modified(False)
            self.notebook.tab(idx, text=path.split("/")[-1])
            self._update_window_title()
            messagebox.showinfo('Saved', 'File saved successfully')
        except Exception as e:
            messagebox.showerror('Error', f'Failed to save file: {str(e)}')


    def _update_status(self, event=None):
        tab, _ = self._current_tab()
        text = tab["text"]
        idx = text.index(tk.INSERT).split('.')
        line, col = idx[0], idx[1]
        self.status.set(f'Ln {line}, Col {col}')

    def _update_window_title(self):
        tab, _ = self._current_tab()
        name = tab["path"] if tab["path"] else "Untitled"
        self.title(f"{APP_TITLE} - {name}")

    def _confirm_discard(self):
        # kept for compatibility; forward to current tab
        tab, _ = self._current_tab()
        return self._confirm_discard_tab(tab)

    def _confirm_discard_tab(self, tab):
        text = tab["text"]
        if not text.edit_modified():
            return True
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

