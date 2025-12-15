class DarkModePlugin:
    def __init__(self, app):
        self.app = app

    def activate(self):
        self.app.add_plugin_menu("Dark Mode", "Toggle", self.toggle_theme)

    def toggle_theme(self):
        bg = self.app.text.cget('bg')
        if bg == 'white':
            self.app.text.config(bg='black', fg='white', insertbackground='white')
        else:
            self.app.text.config(bg='white', fg='black', insertbackground='black')
