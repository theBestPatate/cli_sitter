"""
State management module for the AST cursor.

This module defines the CursorState class, which tracks the current position
within the Abstract Syntax Tree and maintains a history stack for navigation.
"""

from dataclasses import dataclass, field
from tree_sitter import Node


@dataclass(slots=True)
class CursorState:
    """
    Maintains the cursor position and navigation history within the AST.

    Attributes:
        node: The current AST node being visited.
        history: A stack of previously visited nodes, used for the 'back' command.
    """

    node: Node
    history: list[Node] = field(default_factory=list)

    def snapshot(self) -> None:
        """
        Pushes the current node onto the history stack.

        This should be called immediately before changing 'self.node' to allow
        for backtracking later.
        """
        self.history.append(self.node)

    def back(self) -> Node:
        """
        Reverts the cursor to the previous node in the history stack.

        If the history is empty, the cursor remains at the current node.

        Returns:
            The new current node (after popping), or the existing node if
            history was empty.
        """
        if not self.history:
            return self.node
        else:
            self.node = self.history.pop()
            return self.node
