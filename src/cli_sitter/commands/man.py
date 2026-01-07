"""
Manual command module.

This module implements the 'man' command, which displays detailed documentation
for other commands by reflecting on their Python docstrings.
"""

import inspect
from typing import Mapping, Sequence
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from ..core.explorer import ASTExplorer
from .cmd_protocol import Command_Proc


class ManCommand:
    """
    Displays the manual page for a specific command.

    It retrieves the command from the registry and displays its full Python
    docstring. If no docstring is present, it falls back to the short help summary.
    """

    name = "man"
    help = "Display the manual page for a command (usage: man <command>)"

    def __init__(self, registry: Mapping[str, Command_Proc]) -> None:
        """
        Initialize the man command with access to the command registry.

        Args:
            registry: A dictionary mapping command names to Command_Proc instances.
                      This allows 'man' to look up metadata for other commands.
        """
        self._registry = registry

    def __call__(
        self,
        explorer: ASTExplorer,
        args: Sequence[str],
        console: Console,
    ) -> None:
        """
        Executes the man command.

        Args:
            explorer: The AST explorer instance (unused).
            args: Command line arguments (expected: [command_name]).
            console: The rich console for output.
        """
        if not args:
            console.print("[red]Usage: man <command>[/red]")
            return

        cmd_name = args[0]
        cmd = self._registry.get(cmd_name)

        if not cmd:
            console.print(f"[red]No manual entry for '{cmd_name}'[/red]")
            return

        # Prefer the full docstring, cleaned of indentation.
        # Fallback to the short help summary if no docstring exists.
        man_content = inspect.getdoc(cmd) or cmd.help

        console.print(
            Panel(
                Text(man_content),
                title=f"man {cmd.name}",
                border_style="blue",
            )
        )
