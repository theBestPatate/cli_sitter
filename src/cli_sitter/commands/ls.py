"""
List command module.

This module implements the 'ls' command, which lists the children of the current
AST node (or a specified target path). It supports filtering via piped grep arguments.
"""

import re
from typing import Sequence, Optional, Pattern
from rich.console import Console
from rich.text import Text

from ..core.explorer import ASTExplorer
from ..utils import node_icon


class LsCommand:
    """
    Lists child nodes and the virtual source file.

    Behaves like a standard shell 'ls':
    - 'ls': Lists current node children.
    - 'ls path/to/node': Lists children of the target node.
    - Supports '--grep pattern' (usually injected via pipe).
    """

    name = "ls"
    help = "List children nodes (usage: ls [path]). Supports piping to grep."

    def __call__(
        self,
        explorer: ASTExplorer,
        args: Sequence[str],
        console: Console,
    ) -> None:
        """
        Executes the ls command.

        Args:
            explorer: The AST explorer instance.
            args: Command line arguments.
            console: The rich console for output.
        """
        # 1. Parse Arguments (Target Path vs Grep Flags)
        target_path: str = ""
        grep_pattern: Optional[str] = None
        ignore_case: bool = False

        # Simple manual parsing to separate positional args from flags
        clean_args = []
        skip_next = False

        for i, arg in enumerate(args):
            if skip_next:
                skip_next = False
                continue

            if arg == "--grep":
                if i + 1 < len(args):
                    grep_pattern = args[i + 1]
                    skip_next = True
                else:
                    console.print(
                        "[yellow]Warning: --grep flag missing pattern, ignoring.[/yellow]"
                    )
            elif arg in ("-i", "--ignore-case"):
                ignore_case = True
            else:
                clean_args.append(arg)

        # The first non-flag argument is the target path
        if clean_args:
            target_path = clean_args[0]

        # 2. Resolve Target Node
        if target_path:
            node = explorer.resolve_path(target_path)
            if not node:
                console.print(f"[red]Path not found: {target_path}[/red]")
                return
        else:
            node = explorer.node

        # 3. Compile Regex (Optimization)
        matcher: Optional[Pattern] = None
        if grep_pattern:
            flags = re.IGNORECASE if ignore_case else 0
            try:
                matcher = re.compile(grep_pattern, flags)
            except re.error as e:
                console.print(f"[red]Invalid grep pattern: {e}[/red]")
                return

        # 4. List and Filter Children
        mapping = explorer.index.get(node, {})

        # Sort for deterministic output
        for name in sorted(mapping.keys()):
            child = mapping[name]
            line = f"{node_icon(child.type)} {name}"

            if matcher and not matcher.search(line):
                continue

            # Highlight matches if a filter is active
            style = "green" if matcher else ""
            console.print(Text(line, style=style))

        # 5. Handle Virtual Code File
        code_entry = "# code.png"
        if not matcher or matcher.search(code_entry):
            console.print(Text(code_entry, style="dim"))
