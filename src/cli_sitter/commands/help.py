"""
Help command module.

This module implements the 'help' command, which lists all registered commands
available in the CLI-Sitter environment along with their short descriptions.
"""

from typing import Mapping, Sequence
from rich.console import Console
from rich.table import Table
from rich import box

from ..core.explorer import ASTExplorer
from .cmd_protocol import Command_Proc


class HelpCommand:
    """
    Displays a table of available commands and their summaries.
    """

    name = "help"
    help = "List available commands"

    def __init__(self, registry: Mapping[str, Command_Proc]) -> None:
        """
        Initializes the help command.

        Args:
            registry: A dictionary mapping command names to Command_Proc instances.
                      Used to introspect available commands and their help text.
        """
        self._registry = registry

    def __call__(
        self,
        explorer: ASTExplorer,
        args: Sequence[str],
        console: Console,
    ) -> None:
        """
        Executes the help command.

        Args:
            explorer: The AST explorer instance (unused).
            args: Command line arguments (unused).
            console: The rich console for output.
        """
        table = Table(
            title="Available Commands",
            show_header=True,
            box=box.SIMPLE,
            header_style="bold cyan",
        )
        table.add_column("Command", style="bold green")
        table.add_column("Description")

        for name in sorted(self._registry):
            cmd = self._registry[name]
            table.add_row(name, cmd.help)

        console.print(table)
