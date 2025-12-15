# src/pynote/main.py
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pynote.ui import FindReplaceDialog


APP_TITLE = "PyNote"


class PyNoteApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry('800x600')
        self._filepath = None
        self._create_widgets()
        self._create_menu()
        self._bind_shortcuts()

    def _create_widgets(self):
        # Text widget with scrollbar
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        self.tabs = {}  # tab_id -> tab data

        self._new_tab()
    
    def open_find_replace(self):
        tab = self._current_tab()
        FindReplaceDialog(self, tab["text"])



        # status bar
        self.status = tk.StringVar()
        self.status.set('Ln 1, Col 0')
        status_bar = ttk.Label(self, textvariable=self.status, anchor='w')
        status_bar.pack(side='bottom', fill='x')

        # update cursor position
        
        

    def _new_tab(self, content="", filepath=None):
        frame = tk.Frame(self.notebook)

        text = tk.Text(frame, wrap="word", undo=True)
        vsb = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=vsb.set)

        vsb.pack(side="right", fill="y")
        text.pack(side="left", fill="both", expand=True)

        if content:
            text.insert("1.0", content)

        tab_title = filepath if filepath else "Untitled"
        self.notebook.add(frame, text=tab_title)

        self.tabs[frame] = {
            "text": text,
            "filepath": filepath,
            "modified": False
        }

        text.bind("<<Modified>>", lambda e, f=frame: self._mark_modified(f))
        text.bind('<KeyRelease>', self._update_status)
        text.bind('<ButtonRelease>', self._update_status)


        self.notebook.select(frame)

    def _mark_modified(self, frame):
        tab = self.tabs[frame]
        if not tab["modified"]:
            tab["modified"] = True
            idx = self.notebook.index(frame)
            title = self.notebook.tab(idx, "text")
            if not title.endswith("*"):
                self.notebook.tab(idx, text=title + "*")
        tab["text"].edit_modified(False)

    def open_file(self):
        path = filedialog.askopenfilename(
            filetypes=[('Text Files', '*.txt;*.md;*.py'), ('All Files', '*.*')]
        )
        if not path:
            return

        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            self._new_tab(content, path)
        except Exception as e:
            messagebox.showerror('Error', f'Failed to open file: {str(e)}')


    def _current_tab(self):
        frame = self.notebook.nametowidget(self.notebook.select())
        return self.tabs[frame]

    
    def _create_menu(self):
        menu = tk.Menu(self)
        filemenu = tk.Menu(menu, tearoff=0)
        filemenu.add_command(label='New', command=self.new_file)
        filemenu.add_command(label='Open', command=self.open_file)
        filemenu.add_command(label='Save', command=self.save_file)
        filemenu.add_command(label='Save As', command=self.save_as)
        filemenu.add_separator()
        filemenu.add_command(label='Exit', command=self.quit)
        menu.add_cascade(label='File', menu=filemenu)
        filemenu.add_command(label="Close Tab", command=self.close_tab)
        editmenu = tk.Menu(menu, tearoff=0)
        editmenu.add_command(label="Find & Replace", command=self.open_find_replace)
        menu.add_cascade(label="Edit", menu=editmenu)

        self.config(menu=menu)

    def _bind_shortcuts(self):
        self.bind('<Control-s>', lambda e: self.save_file())
        self.bind('<Control-o>', lambda e: self.open_file())
        self.bind('<Control-n>', lambda e: self.new_file())
        self.bind('<Control-z>', lambda e: self.text.event_generate('<<Undo>>'))
        self.bind('<Control-y>', lambda e: self.text.event_generate('<<Redo>>'))
        self.bind('<Control-f>', lambda e: self.open_find_replace())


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
        tab = self._current_tab()

        if tab["filepath"] is None:
            self.save_as()
            return

        with open(tab["filepath"], "w", encoding="utf-8") as f:
            f.write(tab["text"].get("1.0", tk.END))

        tab["modified"] = False
        idx = self.notebook.index(self.notebook.select())
        self.notebook.tab(idx, text=tab["filepath"])


    def save_as(self):
        tab = self._current_tab()

        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[('Text Files', '*.txt;*.md;*.py'), ('All Files', '*.*')]
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(tab["text"].get("1.0", tk.END))

            tab["filepath"] = path
            tab["modified"] = False
            idx = self.notebook.index(self.notebook.select())
            self.notebook.tab(idx, text=path)

    def close_tab(self):
        frame = self.notebook.nametowidget(self.notebook.select())
        tab = self.tabs[frame]

        if tab["modified"]:
            resp = messagebox.askyesnocancel(
                "Unsaved changes",
                "This tab has unsaved changes. Save before closing?"
            )
            if resp is None:
                return
            if resp:
                self.save_file()

        self.notebook.forget(frame)
        del self.tabs[frame]


    def _update_status(self, event=None):
        tab = self._current_tab()
        text = tab["text"]

        idx = text.index(tk.INSERT).split('.')
        line = idx[0]
        col = idx[1]
        self.status.set(f'Ln {line}, Col {col}')


    def _confirm_discard(self):
        tab = self._current_tab()

        if tab["modified"]:
            resp = messagebox.askyesnocancel(
                'Unsaved changes',
                'This tab has unsaved changes. Save before continuing?'
            )
            if resp is None:
                return False
            if resp:
                self.save_file()

        return True



if __name__ == '__main__':
    app = PyNoteApp()
    app.mainloop()

