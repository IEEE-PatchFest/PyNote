import os
import json
import importlib.util
import shutil
import inspect

class PluginManager:
    def __init__(self, app, plugin_dir="plugins"):
        self.app = app
        self.plugin_dir = plugin_dir
        self.plugins = {}  

        if not os.path.exists(self.plugin_dir):
            os.makedirs(self.plugin_dir)

    def discover_plugins(self):
        """Finds all valid plugins in the plugin directory."""
        discovered = []
        if not os.path.exists(self.plugin_dir):
            return discovered

        for item in os.listdir(self.plugin_dir):
            path = os.path.join(self.plugin_dir, item)
            if os.path.isdir(path):
                manifest_path = os.path.join(path, "manifest.json")
                if os.path.isfile(manifest_path):
                    try:
                        with open(manifest_path, "r") as f:
                            manifest = json.load(f)
                        if self._validate_manifest(manifest):
                            discovered.append((path, manifest))
                    except Exception as e:
                        print(f"Error loading manifest for {item}: {e}")
        return discovered

    def _validate_manifest(self, manifest):
        required = ["name", "version", "entry_point", "class_name"]
        return all(key in manifest for key in required)

    def load_plugin(self, path, manifest):
        """Loads and activates a plugin."""
        name = manifest["name"]
        if name in self.plugins:
            return  # Already loaded

        entry_point = manifest["entry_point"]
        module_path = os.path.join(path, entry_point)
        
        if not os.path.exists(module_path):
            raise FileNotFoundError(f"Entry point {entry_point} not found in {path}")

        try:
            spec = importlib.util.spec_from_file_location(f"plugins.{name}", module_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            cls_name = manifest["class_name"]
            if not hasattr(module, cls_name):
                raise AttributeError(f"Class {cls_name} not found in {entry_point}")

            plugin_cls = getattr(module, cls_name)
            plugin_instance = plugin_cls(self.app)
            
            if hasattr(plugin_instance, "activate"):
                plugin_instance.activate()
            
            self.plugins[name] = plugin_instance
            print(f"Loaded plugin: {name}")
            return True

        except Exception as e:
            print(f"Failed to load plugin {name}: {e}")
            return False

    def unload_plugin(self, name):
        """Deactivates and unloads a plugin."""
        if name in self.plugins:
            plugin = self.plugins[name]
            if hasattr(plugin, "deactivate"):
                try:
                    plugin.deactivate()
                except Exception as e:
                    print(f"Error deactivating plugin {name}: {e}")
            del self.plugins[name]
            return True
        return False

    def delete_plugin(self, name):
        """Uninstalls (deletes) a plugin."""
        self.unload_plugin(name)  # Ensure unloaded first
        # Find path
        # We don't store the path cleanly in a map, but we can reconstruct or search
        # Simpler: we iterate discover_plugins to find the path matching the name
        # Or store path in self.plugins metadata?
        # Let's Scan.
        discovered = self.discover_plugins()
        target_path = None
        for path, manifest in discovered:
            if manifest['name'] == name:
                target_path = path
                break
        
        if target_path and os.path.exists(target_path):
            try:
                shutil.rmtree(target_path)
                return True
            except Exception as e:
                print(f"Error deleting plugin directory: {e}")
                return False
        return False

    def parse_manifest(self, manifest_file_path):
        """Reads a manifest file and returns list of plugin info."""
        try:
            with open(manifest_file_path, 'r') as f:
                data = json.load(f)
            plugins = data if isinstance(data, list) else [data]
            # Resolve relative paths relative to the manifest file
            base_dir = os.path.dirname(manifest_file_path)
            for p in plugins:
                if 'source_path' in p and not os.path.isabs(p['source_path']):
                    p['source_path'] = os.path.abspath(os.path.join(base_dir, p['source_path']))
            return plugins
        except Exception as e:
            print(f"Error parsing manifest: {e}")
            return []

    def install_plugin_entry(self, plugin_info):
        """Installs a single plugin from its info dict."""
        try:
            if not all(k in plugin_info for k in ["name", "source_path"]):
                return (False, "Invalid manifest entry")

            source = plugin_info["source_path"]
            dest_name = plugin_info["name"].replace(" ", "_").lower()
            dest_path = os.path.join(self.plugin_dir, dest_name)

            if os.path.exists(dest_path):
                 shutil.rmtree(dest_path)
            
            if os.path.isdir(source):
                shutil.copytree(source, dest_path)
                return (True, f"Installed {plugin_info['name']}")
            elif os.path.isfile(source) and source.endswith('.zip'):
                # Placeholder for zip support
                return (False, "Zip installation not yet supported")
            else:
                return (False, f"Source not found: {source}")

        except Exception as e:
            return (False, f"Error installing {plugin_info.get('name', 'unknown')}: {e}")

    def install_plugin_from_manifest(self, manifest_file_path):
        """
        Installs plugins based on a repository manifest file.
        The file should contain a list of plugin definitions.
        For this implementation, we assume the manifest points to local paths or we just
        simulate valid plugins for the 'Browse' functionality.
        """
        try:
            with open(manifest_file_path, 'r') as f:
                data = json.load(f)
            
            results = []
        
            plugins_to_install = data if isinstance(data, list) else [data]

            for plugin_info in plugins_to_install:
                # Validation
                if not all(k in plugin_info for k in ["name", "source_path"]):
                    results.append((False, "Invalid manifest entry"))
                    continue

                source = plugin_info["source_path"]
                dest_name = plugin_info["name"].replace(" ", "_").lower()
                dest_path = os.path.join(self.plugin_dir, dest_name)

                if os.path.exists(dest_path):
                     
                     shutil.rmtree(dest_path)
                

                if os.path.isdir(source):
                    shutil.copytree(source, dest_path)
                    results.append((True, f"Installed {plugin_info['name']}"))
                else:

                    results.append((False, f"Source not found: {source}"))
            
            return results

        except Exception as e:
            return [(False, f"Error processing manifest: {e}")]
