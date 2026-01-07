"""
Feh command module.

This module implements the 'feh' command (named after the popular image viewer),
which acts as a file viewer for the virtual 'code.png' file present in every AST node.
"""

from typing import Sequence
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

# Rich depends on Pygments; we need to catch lexer errors
from pygments.util import ClassNotFound

from ..core.explorer import ASTExplorer
from ..utils import map_to_pygments


class FehCommand:
    """
    Displays the source code corresponding to the current (or specified) AST node.

    This command enforces the filesystem metaphor by requiring the argument
    'code.png'. It supports paths relative to the current node.

    Examples:
        - feh code.png
        - feh child_node/code.png
        - feh ../sibling/code.png
    """

    name = "feh"
    help = "Display source code for a node (usage: feh [path/]code.png)"

    def __call__(
        self,
        explorer: ASTExplorer,
        args: Sequence[str],
        console: Console,
    ) -> None:
        """
        Executes the feh command.

        Args:
            explorer: The AST explorer instance.
            args: Command line arguments (expects a path ending in 'code.png').
            console: The rich console for output.
        """
        if not args:
            console.print("[yellow]Usage: feh [path/]code.png[/yellow]")
            return

        arg_path = args[0]

        # Enforce the virtual filename metaphor
        if not arg_path.endswith("code.png"):
            console.print("[yellow]Error: Target must be a 'code.png' file.[/yellow]")
            return

        # Resolve the AST node containing this virtual file
        if arg_path == "code.png":
            # Current node
            target_node = explorer.node
        else:
            # We use rsplit to safely handle the last separator
            dir_path, _ = arg_path.rsplit("/", 1)

            target_node = explorer.resolve_path(dir_path)
            if not target_node:
                console.print(f"[red]Path not found: {dir_path}[/red]")
                return

        # Extract source bytes for the target node
        start = target_node.start_byte
        end = target_node.end_byte

        # Decode safely
        code_text = explorer.source[start:end].decode("utf-8", errors="replace")

        # Determine lexer based on explorer's language
        lexer_name = map_to_pygments(explorer.language)

        try:
            syntax = Syntax(
                code_text,
                lexer_name,
                theme="monokai",
                word_wrap=True,
                line_numbers=True,
                indent_guides=True,
            )
        except ClassNotFound:
            # Fallback if the language isn't supported by Pygments
            syntax = Syntax(
                code_text,
                "text",
                theme="monokai",
                word_wrap=True,
                line_numbers=True,
            )
            lexer_name = "text (fallback)"

        console.print(
            Panel(
                syntax,
                title=f"{arg_path} ({lexer_name})",
                border_style="blue",
            )
        )
