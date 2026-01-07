"""
Change Directory command module.

This module implements the 'cd' command, allowing navigation through the AST
using the filesystem metaphor (e.g., 'cd ..', 'cd child_node', 'cd ~').
"""

from typing import Sequence
from rich.console import Console
from ..core.explorer import ASTExplorer


class CdCommand:
    """
    Changes the current cursor position in the AST.

    Navigation relies on the index keys (e.g., 'function_definition_0').
    Providing no arguments resets the cursor to the root node.
    """

    name = "cd"
    help = "Change current node (usage: cd <path> | cd .. | cd ~)"

    def __call__(
        self,
        explorer: ASTExplorer,
        args: Sequence[str],
        console: Console,
    ) -> None:
        """
        Executes the cd command.

        Args:
            explorer: The AST explorer instance.
            args: Command line arguments (expects 0 or 1 argument).
            console: The rich console for output.
        """
        path = args[0] if args else ""

        # 'cd' without arguments defaults to the root node (like cd ~)
        if not path:
            explorer.reset_to(explorer.tree.root_node)
            return

        target = explorer.resolve_path(path)

        if target:
            explorer.reset_to(target)
        else:
            console.print(f"[red]Path not found: {path}[/red]")
