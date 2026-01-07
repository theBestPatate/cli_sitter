"""
Core module for AST navigation and state management.

This module provides the ASTExplorer class, which acts as the primary interface
for traversing the syntax tree, managing cursor history, and resolving paths.
"""

from typing import Optional
from tree_sitter import Node
from tree_sitter_language_pack import get_parser
from .state import CursorState
from .indexing import index_nodes, NodeIndex


class ASTExplorer:
    """
    Manages the traversal and state of the Abstract Syntax Tree (AST).

    This class wraps the tree-sitter tree and provides a shell-like navigation
    interface, allowing movement between nodes using paths, history tracking,
    and indexed lookups of child nodes.

    Attributes:
        source (bytes): The original source code as bytes.
        language (str): The target programming language identifier.
        tree (Tree): The parsed tree-sitter Tree object.
        state (CursorState): The current cursor position and history stack.
        index (NodeIndex): A pre-computed index mapping nodes to their named children.
    """

    def __init__(self, source: bytes, language: str) -> None:
        """
        Initializes the explorer with source code and a specific language parser.

        Args:
            source: The source code to parse, in bytes.
            language: The string identifier for the language (e.g., 'python', 'rust').

        Raises:
            ValueError: If the language parser cannot be loaded.
        """
        self.source: bytes = source
        self.language: str = language

        try:
            parser = get_parser(language)
        except Exception as e:
            raise ValueError(f"Could not load parser for language '{language}': {e}")

        self.tree = parser.parse(source)
        self.state = CursorState(self.tree.root_node)
        self.index: NodeIndex = index_nodes(self.tree.root_node)

    @property
    def node(self) -> Node:
        """
        Returns the AST node currently selected by the cursor.

        Returns:
            The current tree_sitter.Node.
        """
        return self.state.node

    def reset_to(self, node: Node) -> None:
        """
        Moves the cursor to a specific node and saves the previous position.

        Args:
            node: The target AST node to navigate to.
        """
        self.state.snapshot()
        self.state.node = node

    def back(self) -> None:
        """
        Navigates back to the previous node in the history stack.
        """
        self.state.back()

    def resolve_path(self, path: str) -> Optional[Node]:
        """
        Resolves a filesystem-like path relative to the current node.

        Supports:
            - 'child/grandchild': Relative navigation.
            - '..': Parent navigation.
            - '~' or '/': Absolute navigation to Root.
            - '~/path' or '/path': Absolute paths.

        Args:
            path: A string path (e.g., 'body/0/expression' or '~/src').

        Returns:
            The target Node if the path is valid, otherwise None.
        """
        if not path:
            return self.node

        # 1. Handle exact Root aliases
        if path == "~" or path == "/":
            return self.tree.root_node

        parts = path.split("/")
        current = self.node

        # 2. Handle Absolute Paths (starting with ~ or /)
        # If path starts with "~/" or "/", we start from Root.
        # Note: path.split("/") for "~/foo" -> ['~', 'foo']
        #       path.split("/") for "/foo" -> ['', 'foo']
        if parts[0] == "~" or parts[0] == "":
            current = self.tree.root_node
            parts = parts[1:]  # Consume the root marker

        # 3. Traverse
        for part in parts:
            # Handle empty parts from double slashes or trailing slashes
            if not part or part == ".":
                continue

            if part == ".." and current.parent:
                current = current.parent
                continue

            mapping = self.index.get(current, {})
            if part in mapping:
                current = mapping[part]
            else:
                return None

        return current
