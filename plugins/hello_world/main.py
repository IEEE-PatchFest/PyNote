from tkinter import messagebox

class HelloWorldPlugin:
    def __init__(self, app):
        self.app = app

    def activate(self):
        # We assume app has a method to add menu items or we access the menu directly
        # For this example, we'll try to access the menu if possible, or use a helper
        if hasattr(self.app, 'add_plugin_menu'):
            self.app.add_plugin_menu("Hello World", self.say_hello)
        else:
            print("App does not support adding plugin menus")

    def say_hello(self):
        messagebox.showinfo("Hello World Plugin", "Hello from the plugin system!")

    def deactivate(self):
        if hasattr(self.app, 'remove_plugin_menu'):
            self.app.remove_plugin_menu("Hello World")
