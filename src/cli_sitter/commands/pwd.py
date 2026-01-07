"""
Print Working Directory command module.

This module implements the 'pwd' command, which displays the breadcrumb trail
of AST node types from the root to the current cursor position.
"""

from typing import Sequence
from rich.console import Console
from ..core.explorer import ASTExplorer


class PwdCommand:
    """
    Displays the path from the root to the current node.

    Note: This displays the hierarchy of node types (e.g., /module/class_definition).
    """

    name = "pwd"
    help = "Print the path from root to current node"

    def __call__(
        self,
        explorer: ASTExplorer,
        args: Sequence[str],
        console: Console,
    ) -> None:
        """
        Executes the pwd command.

        Args:
            explorer: The AST explorer instance.
            args: Command line arguments (unused).
            console: The rich console for output.
        """
        parts = []
        node = explorer.node

        # Traverse up to the root
        while node:
            parts.append(node.type)
            node = node.parent

        # Reverse to get Root -> Node order
        path_str = "/" + "/".join(reversed(parts))
        console.print(path_str)
