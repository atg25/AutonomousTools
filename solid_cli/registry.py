import importlib
import inspect
import pkgutil
from typing import Dict

from .command import Command

try:
    from importlib.metadata import entry_points
except Exception:
    from importlib_metadata import entry_points


def discover_commands() -> Dict[str, Command]:
    """Discover commands provided by this package and by entry points.

    Returns a mapping of command name -> Command instance.
    """
    commands = {}

    # Discover internal commands under solid_cli.commands
    try:
        pkg = importlib.import_module("solid_cli.commands")
        for finder, name, ispkg in pkgutil.iter_modules(pkg.__path__):
            module_name = f"{pkg.__name__}.{name}"
            module = importlib.import_module(module_name)
            for member in vars(module).values():
                if inspect.isclass(member) and issubclass(member, Command) and member is not Command:
                    inst = member()
                    commands[inst.name] = inst
    except Exception:
        pass

    # Discover external commands via entry points (group: solid_cli.commands)
    try:
        eps = entry_points(group="solid_cli.commands")
    except TypeError:
        # Fallback for older importlib.metadata behaviour
        all_eps = entry_points()
        eps = all_eps.get("solid_cli.commands", [])

    for ep in eps:
        try:
            loaded = ep.load()
            if inspect.isclass(loaded) and issubclass(loaded, Command):
                inst = loaded()
            elif callable(loaded):
                inst = loaded()
            else:
                continue
            commands[inst.name] = inst
        except Exception:
            continue

    return commands
