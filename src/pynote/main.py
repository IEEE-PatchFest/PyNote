# src/pynote/main.py
import markdown
from tkinter import PanedWindow

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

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
        self.paned = PanedWindow(self, orient="horizontal")
        self.paned.pack(fill="both", expand=True)

        self.text = tk.Text(self.paned, wrap="word", undo=True)
        self.text.pack(fill="both", expand=True)

        self.preview = tk.Text(self.paned, wrap="word", state="disabled", bg="#f4f4f4")
        self.preview.pack(fill="both", expand=True)

        self.paned.add(self.text)
        self.preview_visible = False

        self.status = tk.StringVar()
        self.status.set("Ln 1, Col 0")
        status_bar = ttk.Label(self, textvariable=self.status, anchor="w")
        status_bar.pack(side="bottom", fill="x")

        self.text.bind("<KeyRelease>", self._update_status)

    def toggle_markdown_preview(self):
        if not self.preview_visible:
            self.paned.add(self.preview)
            self.preview_visible = True
            self._update_markdown_preview()
            self.text.bind("<KeyRelease>", self._update_markdown_preview)
        else:
            self.paned.forget(self.preview)
            self.preview_visible = False
            self.text.unbind("<KeyRelease>")
            self.text.bind("<KeyRelease>", self._update_status)


    def _update_markdown_preview(self, event=None):
        if not self.preview_visible:
            return

        md_text = self.text.get("1.0", tk.END)
        html = markdown.markdown(md_text)

        self.preview.config(state="normal")
        self.preview.delete("1.0", tk.END)
        self.preview.insert("1.0", html)
        self.preview.config(state="disabled")


    
    def _show_saved_indicator(self):
        current = self.status.get()

        if "Saved" not in current:
            self.status.set(f"{current} | Saved")

       
        self.after(2000, self._remove_saved_indicator)


        # status bar
        self.status = tk.StringVar()
        self.status.set('Ln 1, Col 0')
        status_bar = ttk.Label(self, textvariable=self.status, anchor='w')
        status_bar.pack(side='bottom', fill='x')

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
        filemenu.add_separator()
        filemenu.add_command(label='Exit', command=self.quit)
        menu.add_cascade(label='File', menu=filemenu)
        viewmenu = tk.Menu(menu, tearoff=0)
        viewmenu.add_command(label="Toggle Markdown Preview", command=self.toggle_markdown_preview)
        menu.add_cascade(label="View", menu=viewmenu)

        self.config(menu=menu)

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
                self._show_saved_indicator()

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
                self._show_saved_indicator()

                
            except Exception as e:
                messagebox.showerror('Error', f'Failed to save file: {str(e)}')

    def _update_status(self, event=None):
        idx = self.text.index(tk.INSERT).split('.')
        base = f'Ln {idx[0]}, Col {idx[1]}'

        if "Saved" in self.status.get():
            self.status.set(base + " | Saved")
        else:
            self.status.set(base)

    def _show_saved_indicator(self):
        current = self.status.get()
        if "Saved" not in current:
            self.status.set(f"{current} | Saved")
        self.after(2000, self._remove_saved_indicator)


    def _remove_saved_indicator(self):
        self.status.set(self.status.get().replace(" | Savved", ""))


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

