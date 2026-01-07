"""
WhoAmI command module.

This module implements the 'whoami' command, which provides detailed metadata
about the current node under the cursor (type, position, structure).
"""

from typing import Sequence
from rich.console import Console
from rich.table import Table
from rich import box

from ..core.explorer import ASTExplorer


class WhoAmICommand:
    """
    Displays metadata about the current AST node.

    Information includes:
    - Node type
    - Named status (is_named)
    - Child count (optimized)
    - Byte range (start -> end)
    - Line/Column position (start -> end)
    """

    name = "whoami"
    help = "Display metadata about the current AST node"

    def __call__(
        self,
        explorer: ASTExplorer,
        args: Sequence[str],
        console: Console,
    ) -> None:
        """
        Executes the whoami command.

        Args:
            explorer: The AST explorer instance.
            args: Command line arguments (unused).
            console: The rich console for output.
        """
        node = explorer.node

        table = Table(show_header=False, box=box.SIMPLE)

        table.add_column("Property", style="bold cyan")
        table.add_column("Value")

        table.add_row("Type", node.type)
        table.add_row("Named", str(node.is_named))

        table.add_row("Children", str(node.child_count))

        table.add_row("Bytes", f"{node.start_byte} → {node.end_byte}")
        table.add_row(
            "Position",
            f"{node.start_point} → {node.end_point}",
        )

        console.print(table)
