# src/pynote/main.py
import tkinter as tk
from tkinter import filedialog, messagebox, ttk, simpledialog
from .plugin_manager import PluginManager
import os

APP_TITLE = "PyNote"


class PyNoteApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry('800x600')
        self._filepath = None
        self._create_widgets()
        self.plugin_manager = PluginManager(self)
        self._create_menu()
        self._bind_shortcuts()
        self._load_initial_plugins()

    def _load_initial_plugins(self):
        # Auto-discover and load plugins at start
        discovered = self.plugin_manager.discover_plugins()
        for path, manifest in discovered:
            self.plugin_manager.load_plugin(path, manifest)

    def _create_widgets(self):
        # Text widget with scrollbar
        self.text = tk.Text(self, wrap='word', undo=True)
        self.vsb = ttk.Scrollbar(self, orient='vertical', command=self.text.yview)
        self.text.configure(yscrollcommand=self.vsb.set)
        self.vsb.pack(side='right', fill='y')
        self.text.pack(side='left', fill='both', expand=True)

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

        # Plugins Menu
        self.plugins_menu = tk.Menu(menu, tearoff=0)
        self.plugins_menu.add_command(label='Manage Plugins', command=self.manage_plugins)
        self.plugins_menu.add_command(label='Install from Manifest', command=self.install_plugin_dialog)
        self.plugins_menu.add_separator()
        menu.add_cascade(label='Plugins', menu=self.plugins_menu)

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

    # Plugin Support Methods
    def add_plugin_menu(self, menu_name, command_label, command_func):
        # Finds or creates a submenu in Plugins menu
        # For simplicity, we just add directly to Plugins menu or a dedicated section
        # But let's check if the user asked for a specific "menu_name"
        # If menu_name is 'Plugins', we add to self.plugins_menu
        # Otherwise we could add a new top level menu or ignore.
        
        # Implementation: Add to 'Plugins' menu with a prefix or separator
        # Or better: Add a specific section for loaded plugins
        self.plugins_menu.add_command(label=f"{menu_name}: {command_label}", command=command_func)

    def remove_plugin_menu(self, menu_name):
        # Removing menu items by label is tricky in Tkinter without tracking index
        # We will iterate and find the label
        last = self.plugins_menu.index('end')
        if last is None: return
        for i in range(last + 1):
            try:
                if self.plugins_menu.entrycget(i, 'label').startswith(menu_name):
                    self.plugins_menu.delete(i)
                    return
            except:
                continue

    def manage_plugins(self):
        # Simple dialog to list plugins
        win = tk.Toplevel(self)
        win.title("Manage Plugins")
        win.geometry("400x300")

        listbox = tk.Listbox(win)
        listbox.pack(fill='both', expand=True, padx=5, pady=5)

        # Populate list
        for name, plugin in self.plugin_manager.plugins.items():
            listbox.insert(tk.END, name)

        btn_frame = tk.Frame(win)
        btn_frame.pack(fill='x', padx=5, pady=5)

        def uninstall_selected():
            sel = listbox.curselection()
            if sel:
                name = listbox.get(sel[0])
                if messagebox.askyesno("Confirm", f"Are you sure you want to uninstall {name}?"):
                    if self.plugin_manager.delete_plugin(name):
                        messagebox.showinfo("Success", f"Uninstalled {name}")
                        listbox.delete(sel[0])
                    else:
                        messagebox.showerror("Error", f"Failed to uninstall {name}")

        tk.Button(btn_frame, text="Uninstall Plugin", command=uninstall_selected).pack(side='left')

    def install_plugin_dialog(self):
        path = filedialog.askopenfilename(
            title="Select Plugin Manifest",
            filetypes=[('JSON Files', '*.json'), ('All Files', '*.*')]
        )
        if path:
            plugins = self.plugin_manager.parse_manifest(path)
            if not plugins:
                messagebox.showerror("Error", "No valid plugins found in manifest")
                return

            # Browse Dialog
            win = tk.Toplevel(self)
            win.title("Browse Plugins")
            win.geometry("500x400")

            # Instructions
            lbl = tk.Label(win, text=f"Found {len(plugins)} plugins:", font=("Arial", 12, "bold"))
            lbl.pack(pady=5)

            # Scrollable Frame for checkboxes
            canvas = tk.Canvas(win)
            scrollbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas)

            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )

            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            plugin_vars = []  # List of (plugin_info, BooleanVar)

            for p in plugins:
                var = tk.BooleanVar(value=True) # Default selected
                f = tk.Frame(scrollable_frame, bd=1, relief="solid", padx=5, pady=5)
                f.pack(fill="x", padx=5, pady=2)
                
                chk = tk.Checkbutton(f, text=p.get("name", "Unknown"), variable=var, font=("Arial", 10, "bold"))
                chk.pack(anchor="w")
                
                desc = tk.Label(f, text=p.get("description", "No description"), wraplength=400, justify="left")
                desc.pack(anchor="w", padx=20)
                
                plugin_vars.append((p, var))

            btn_frame = tk.Frame(win)
            btn_frame.pack(side="bottom", fill="x", pady=10)

            def do_install():
                selected = [p for p, v in plugin_vars if v.get()]
                if not selected:
                    messagebox.showwarning("No Selection", "Please select at least one plugin.")
                    return
                
                results = []
                for p in selected:
                    res = self.plugin_manager.install_plugin_entry(p)
                    results.append(res)
                
                win.destroy()
                
                msg = "\n".join([f"{'Success' if r[0] else 'Failed'}: {r[1]}" for r in results])
                messagebox.showinfo("Installation Results", msg)
                
                if any(r[0] for r in results):
                    self._load_initial_plugins()

            tk.Button(btn_frame, text="Install Selected", command=do_install, bg="#4CAF50", fg="white").pack()


if __name__ == '__main__':
    app = PyNoteApp()
    app.mainloop()

