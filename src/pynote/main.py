# src/pynote/main.py
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

APP_TITLE = "PyNote"


# Rope Data Structure

class RopeNode:
    def __init__(self, left=None, right=None, data=""):
        self.left = left
        self.right = right
        self.data = data
        self.weight = len(data) if data else 0
        if left:
            self.weight = left.length()

    def length(self):
        if self.data:
            return len(self.data)
        return (self.left.length() if self.left else 0) + \
               (self.right.length() if self.right else 0)


class Rope:
    def __init__(self, text=""):
        self.root = RopeNode(data=text)

    def insert(self, idx, text):
        left, right = self.split(self.root, idx)
        self.root = RopeNode(
            RopeNode(left=left, data=""),
            RopeNode(data=text),
        )
        self.root = RopeNode(self.root, right)

    def delete(self, start, end):
        left, mid = self.split(self.root, start)
        _, right = self.split(mid, end - start)
        self.root = RopeNode(left, right)

    def split(self, node, idx):
        if not node:
            return None, None
        if node.data:
            return (
                RopeNode(data=node.data[:idx]),
                RopeNode(data=node.data[idx:])
            )
        if idx < node.left.length():
            l, r = self.split(node.left, idx)
            return l, RopeNode(r, node.right)
        else:
            l, r = self.split(node.right, idx - node.left.length())
            return RopeNode(node.left, l), r

    def to_string(self):
        def inorder(n):
            if not n:
                return ""
            if n.data:
                return n.data
            return inorder(n.left) + inorder(n.right)

        return inorder(self.root)


# =======================
# Application
# =======================
class PyNoteApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry('800x600')

        self._filepath = None
        self.rope = Rope()   # 🔹 Rope-backed model

        self._create_widgets()
        self._create_menu()
        self._bind_shortcuts()

    def _create_widgets(self):
        self.text = tk.Text(self, wrap='word', undo=False)
        self.vsb = ttk.Scrollbar(self, orient='vertical', command=self.text.yview)
        self.text.configure(yscrollcommand=self.vsb.set)
        self.vsb.pack(side='right', fill='y')
        self.text.pack(side='left', fill='both', expand=True)

        self.status = tk.StringVar(value='Ln 1, Col 0')
        ttk.Label(self, textvariable=self.status, anchor='w').pack(side='bottom', fill='x')

        self.text.bind('<Key>', self._on_key)
        self.text.bind('<ButtonRelease>', self._update_status)

    # =======================
    # Rope ↔ UI Sync
    # =======================
    def _on_key(self, event):
        index = self.text.index(tk.INSERT)
        offset = self._index_to_offset(index)

        if event.keysym == "BackSpace" and offset > 0:
            self.rope.delete(offset - 1, offset)
        elif event.char:
            self.rope.insert(offset, event.char)
        else:
            return

        self._refresh_view()
        return "break"

    def _refresh_view(self):
        self.text.delete('1.0', tk.END)
        self.text.insert('1.0', self.rope.to_string())
        self._update_status()

    def _index_to_offset(self, index):
        line, col = map(int, index.split('.'))
        lines = self.text.get('1.0', tk.END).splitlines(True)
        return sum(len(lines[i]) for i in range(line - 1)) + col

    # =======================
    # Menu & File Ops
    # =======================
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

    def _bind_shortcuts(self):
        self.bind('<Control-s>', lambda e: self.save_file())
        self.bind('<Control-o>', lambda e: self.open_file())
        self.bind('<Control-n>', lambda e: self.new_file())

    def new_file(self):
        self.text.delete('1.0', tk.END)
        self.rope = Rope()
        self._filepath = None
        self.title(APP_TITLE)

    def open_file(self):
        path = filedialog.askopenfilename()
        if path:
            with open(path, 'r', encoding='utf-8') as f:
                data = f.read()
            self.rope = Rope(data)
            self._refresh_view()
            self._filepath = path
            self.title(f"{APP_TITLE} - {path}")

    def save_file(self):
        if not self._filepath:
            self.save_as()
            return
        with open(self._filepath, 'w', encoding='utf-8') as f:
            f.write(self.rope.to_string())
        messagebox.showinfo('Saved', 'File saved successfully')

    def save_as(self):
        path = filedialog.asksaveasfilename(defaultextension='.txt')
        if path:
            self._filepath = path
            self.save_file()

    def _update_status(self, event=None):
        idx = self.text.index(tk.INSERT).split('.')
        self.status.set(f'Ln {idx[0]}, Col {idx[1]}')


if __name__ == '__main__':
    app = PyNoteApp()
    app.mainloop()

