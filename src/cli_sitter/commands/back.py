"""
Back command module.

This module implements the 'back' command, which pops the history stack
to return the user to their previous location. Just for convenience,it's not a real shell command, unfortunately.
"""

from typing import Sequence
from rich.console import Console
from ..core.explorer import ASTExplorer


class BackCommand:
    """
    Navigates to the previous node in the history stack.

    This undoes the last 'cd' or 'reset_to' operation.
    """

    name = "back"
    help = "Return to the previous node in history"

    def __call__(
        self,
        explorer: ASTExplorer,
        args: Sequence[str],
        console: Console,
    ) -> None:
        """
        Executes the back command.

        Args:
            explorer: The AST explorer instance.
            args: Command line arguments (unused).
            console: The rich console for output.
        """
        explorer.back()
