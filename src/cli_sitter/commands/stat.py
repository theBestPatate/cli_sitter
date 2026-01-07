"""
Stat command module.

This module implements the 'stat' command, which calculates structural metrics
(depth and subtree size) for the current AST node.
"""

from typing import Sequence
from rich.console import Console
from rich.panel import Panel

from ..core.explorer import ASTExplorer


class StatCommand:
    """
    Displays structural statistics for the current AST subtree.

    Metrics:
    - Depth: Distance from the root node to the current node.
    - Descendants: Total number of nodes contained within this subtree (excluding self).
    """

    name = "stat"
    help = "Display structural statistics for the current AST subtree"

    def __call__(
        self,
        explorer: ASTExplorer,
        args: Sequence[str],
        console: Console,
    ) -> None:
        """
        Executes the stat command.

        Args:
            explorer: The AST explorer instance.
            args: Command line arguments (unused).
            console: The rich console for output.
        """
        # 1. Calculate Depth (Iterative)
        depth = 0
        parent = explorer.node.parent
        while parent:
            depth += 1
            parent = parent.parent

        # 2. Calculate Descendants (Iterative DFS)
        descendant_count = 0
        stack = [explorer.node]

        while stack:
            current = stack.pop()

            # Add children to stack
            for child in current.children:
                descendant_count += 1
                stack.append(child)

        # 3. Output
        panel = Panel(
            f"Depth: {depth}\nDescendants: {descendant_count}",
            title="AST Statistics",
            border_style="green",
        )
        console.print(panel)
