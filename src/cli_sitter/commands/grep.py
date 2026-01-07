"""
Grep command module.

This module implements the standalone 'grep' command. In this architecture,
grep is designed to be used via pipes (e.g., 'ls | grep foo'). When invoked
directly, it validates the pattern and instructs the user on proper usage.
"""

import re
from typing import Sequence
from rich.console import Console
from rich.text import Text

from ..core.explorer import ASTExplorer


class GrepCommand:
    """
    Hey, you're in the docstring of the grep command. Essentially,I cheated when implementing the commands so the grep command here actually does 2 things:

    1. Validating the regex provided by the user.
    2. Informing the user that grep must be combined with other commands (ls, tree).

    But you probably don't care about these details and you want to know what features of grep are available.
    -i/-ignore_case
    -e for regex
    there you go!
    """

    name = "grep"
    help = "Filter output using a regex (must be used with a pipe: ls | grep ...)"

    def __call__(
        self,
        explorer: ASTExplorer,
        args: Sequence[str],
        console: Console,
    ) -> None:
        """
        Validates the regex arguments and prints a usage warning.

        Args:
            explorer: The AST explorer instance (unused here).
            args: Command line arguments.
            console: The rich console for output.
        """
        if not args:
            console.print("[red]Usage: grep [-i] <pattern>[/red]")
            return

        ignore_case = "-i" in args or "--ignore-case" in args

        # Robust argument parsing: exclude flags to find the pattern
        pattern_parts = [a for a in args if a not in ("-i", "--ignore-case")]

        if not pattern_parts:
            console.print("[red]Missing grep pattern[/red]")
            return

        # Join parts to handle spaces if the shell didn't quote them
        pattern = " ".join(pattern_parts)
        flags = re.IGNORECASE if ignore_case else 0

        # Validate the regex syntax
        try:
            re.compile(pattern, flags)
        except re.error as exc:
            console.print(f"[red]Invalid regex: {exc}[/red]")
            return

        console.print(
            Text(
                "grep here is a filter command and must be used with a pipe (e.g. 'ls | grep pattern')",
                style="dim",
            )
        )
