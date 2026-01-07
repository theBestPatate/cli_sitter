"""
Indexing module for AST traversal and lookup.

This module provides functionality to map the raw Tree-sitter AST into a
navigable structure where every child node has a deterministic, unique name
based on its type and sibling order.
"""

from collections import defaultdict
from typing import Dict
from tree_sitter import Node

NodeIndex = Dict[Node, Dict[str, Node]]


def index_nodes(root: Node) -> NodeIndex:
    """
    Builds a navigation index for the entire AST subtree starting at root.

    This function traverses the tree (Iterative DFS) and assigns a unique,
    deterministic name to every child node based on its type and occurrence order.

    Example naming:
        - "function_definition_0"
        - "assignment_1"
        - "if_statement_0"

    Args:
        root: The root tree_sitter.Node to begin indexing from.

    Returns:
        A dictionary (NodeIndex) where keys are parent nodes and values are
        dictionaries mapping generated names to child nodes.
    """
    index: NodeIndex = {}

    stack: list[Node] = [root]

    while stack:
        node = stack.pop()

        counter: dict[str, int] = defaultdict(int)
        mapping: dict[str, Node] = {}

        # tree-sitter nodes are hashable, so they work as dict keys
        for child_node in node.children:
            node_type = child_node.type

            # Create unique name: type_0, type_1, etc.
            name = f"{node_type}_{counter[node_type]}"
            counter[node_type] += 1

            mapping[name] = child_node

            stack.append(child_node)

        index[node] = mapping

    return index
