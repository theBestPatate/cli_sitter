"""
Tree command module.

This module implements the 'tree' command, which visualizes the AST structure
recursively up to a specified depth. It supports composed paths (e.g., 'tree src/main'),
depth limiting, and regex highlighting.
"""

import re
from typing import Sequence, Optional
from rich.console import Console
from rich.tree import Tree
from tree_sitter import Node

from ..core.explorer import ASTExplorer
from ..utils import node_icon


class TreeCommand:
    """
    Displays the AST structure as a recursive tree.

    Supports:
    - Path navigation: 'tree path/to/node'
    - Depth limiting: '-L <int>'
    - Highlighting matches: '--grep <pattern>' (usually via pipe)
    """

    name = "tree"
    help = "Recursive tree view (usage: tree [path] [-L depth])"

    def __call__(
        self,
        explorer: ASTExplorer,
        args: Sequence[str],
        console: Console,
    ) -> None:
        """
        Executes the tree command.

        Args:
            explorer: The AST explorer instance.
            args: Command line arguments.
            console: The rich console for output.
        """
        # Defaults
        depth = 2
        grep_pattern: Optional[str] = None
        ignore_case = False
        target_path: Optional[str] = None

        # Robust Argument Parsing
        # We need to distinguish positional args (path) from flag values
        skip_next = False

        for i, arg in enumerate(args):
            if skip_next:
                skip_next = False
                continue

            if arg == "-L":
                if i + 1 < len(args):
                    try:
                        depth = int(args[i + 1])
                        skip_next = True
                    except ValueError:
                        console.print(
                            f"[red]Invalid integer for -L: {args[i + 1]}[/red]"
                        )
                        return
                else:
                    console.print("[red]Missing value for -L[/red]")
                    return

            elif arg == "--grep":
                if i + 1 < len(args):
                    grep_pattern = args[i + 1]
                    skip_next = True

            elif arg in ("-i", "--ignore-case"):
                ignore_case = True

            elif not arg.startswith("-") and target_path is None:
                # First non-flag argument is treated as the path
                target_path = arg

        # Resolve Target Node
        if target_path:
            target_node = explorer.resolve_path(target_path)
            if not target_node:
                console.print(f"[red]Path not found: {target_path}[/red]")
                return
        else:
            target_node = explorer.node

        # Build Tree
        root_label = f"{node_icon(target_node.type)} {target_node.type}"
        root_tree = Tree(root_label)

        self._build_tree(explorer, target_node, root_tree, depth)

        # Apply Highlighting (Post-processing)
        if grep_pattern:
            self._highlight_matches(root_tree, grep_pattern, ignore_case)

        console.print(root_tree)

    def _build_tree(
        self, explorer: ASTExplorer, node: Node, tree_branch: Tree, depth: int
    ) -> None:
        """
        Recursively populates the Rich Tree branch with AST nodes.

        Args:
            explorer: The AST Explorer containing the index.
            node: The current AST node to process.
            tree_branch: The Rich Tree object to attach children to.
            depth: The remaining recursion depth.
        """
        if depth <= 0:
            return

        mapping = explorer.index.get(node, {})

        # Sort keys to ensure deterministic visual output
        for name in sorted(mapping.keys()):
            child_node = mapping[name]
            label = f"{node_icon(child_node.type)} {name}"

            # Create a new branch for this child
            child_branch = tree_branch.add(label)

            # Recurse
            self._build_tree(explorer, child_node, child_branch, depth - 1)

        # Always add the virtual source code file at the leaf of this level
        tree_branch.add("# code.png", style="dim")

    def _highlight_matches(
        self, tree_node: Tree, pattern: str, ignore_case: bool
    ) -> None:
        """
        Recursively highlights nodes in the Rich Tree that match the regex.

        Args:
            tree_node: The current Rich Tree node.
            pattern: The regex pattern to match.
            ignore_case: Whether to use case-insensitive matching.
        """
        flags = re.IGNORECASE if ignore_case else 0
        label_str = str(tree_node.label)

        try:
            if re.search(pattern, label_str, flags):
                tree_node.label = f"[red bold]{label_str}[/red bold]"
        except re.error:
            pass

        for child in tree_node.children:
            self._highlight_matches(child, pattern, ignore_case)
