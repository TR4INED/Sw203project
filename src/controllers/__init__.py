"""Controllers: every module here that defines register(app) is registered automatically."""
import importlib
import pkgutil


def register_controllers(app):
    for module_info in pkgutil.iter_modules(__path__):
        module = importlib.import_module(f"{__name__}.{module_info.name}")
        register = getattr(module, "register", None)
        if callable(register):
            register(app)
    app.config["NAV"].sort()
