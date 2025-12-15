# src/pynote/main.py
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pynote.utils import check_spelling, get_suggestions, add_to_dictionary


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
        self.spellcheck_enabled = True
    
    def _run_spellcheck(self, event=None):
        if not self.spellcheck_enabled:
            self.text.tag_remove("misspelled", "1.0", tk.END)
            return

        self.text.tag_remove("misspelled", "1.0", tk.END)
        content = self.text.get("1.0", tk.END)
        misspelled = check_spelling(content)

        for word in misspelled:
            start = "1.0"
            while True:
                pos = self.text.search(word, start, tk.END)
                if not pos:
                    break
                end = f"{pos}+{len(word)}c"
                self.text.tag_add("misspelled", pos, end)
                start = end

        self.text.tag_raise("misspelled")




    def _create_widgets(self):
        # Text widget with scrollbar
        self.text = tk.Text(self, wrap='word', undo=True)
        self.vsb = ttk.Scrollbar(self, orient='vertical', command=self.text.yview)
        self.text.configure(yscrollcommand=self.vsb.set)
        self.vsb.pack(side='right', fill='y')
        self.text.pack(side='left', fill='both', expand=True)
        self.text.tag_configure(
            "misspelled",
            underline=True,
            foreground="red",
            background="#ffe6e6"
        )

        self.text.bind("<KeyRelease>", self._run_spellcheck)
        self.text.bind("<Button-3>", self._spellcheck_menu)




        # status bar
        self.status = tk.StringVar()
        self.status.set('Ln 1, Col 0')
        status_bar = ttk.Label(self, textvariable=self.status, anchor='w')
        status_bar.pack(side='bottom', fill='x')

        # update cursor position
        self.text.bind('<KeyRelease>', self._update_status)
        self.text.bind('<ButtonRelease>', self._update_status)

    def _spellcheck_menu(self, event):
        index = self.text.index(f"@{event.x},{event.y}")
        word_start = self.text.search(r"\m\w+", index, backwards=True, regexp=True)
        word_end = self.text.search(r"\M", index, regexp=True)

        word = self.text.get(word_start, word_end)

        menu = tk.Menu(self, tearoff=0)

        for suggestion in list(get_suggestions(word))[:5]:
            menu.add_command(
                label=suggestion,
                command=lambda s=suggestion: self._replace_word(word_start, word_end, s)
            )

        menu.add_separator()
        menu.add_command(
            label="Add to dictionary",
            command=lambda: add_to_dictionary(word)
        )

        menu.tk_popup(event.x_root, event.y_root)


    def _replace_word(self, start, end, new_word):
        self.text.delete(start, end)
        self.text.insert(start, new_word)
    
    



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
        self.config(menu=menu)

        viewmenu = tk.Menu(menu, tearoff=0)
        viewmenu.add_checkbutton(
            label="Enable Spellcheck",
            command=self.toggle_spellcheck,
            onvalue=True,
            offvalue=False
        )
        menu.add_cascade(label="View", menu=viewmenu)

    def toggle_spellcheck(self):
        self.spellcheck_enabled = not self.spellcheck_enabled
        self._run_spellcheck()




    def _bind_shortcuts(self):
        self.bind('<Control-s>', lambda e: self.save_file())
        self.bind('<Control-o>', lambda e: self.open_file())
        self.bind('<Control-n>', lambda e: self.new_file())
        self.bind('<Control-z>', lambda e: self.text.event_generate('<<Undo>>'))
        self.bind('<Control-y>', lambda e: self.text.event_generate('<<Redo>>'))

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
                self.title(f"{APP_TITLE} - {path}")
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

