"""
Utility functions for UI, AST visualization, and Language mapping.

This module handles:
1. Icon mapping (Nerd Fonts vs ASCII).
2. Language detection (Extension -> Tree-sitter name).
3. Syntax highlighting mapping (Tree-sitter -> Pygments).
"""

# Global flag for icon preference
_USE_NERD_FONTS = True


def configure_icons(enable: bool) -> None:
    """
    Configures the global icon set preference.

    Args:
        enable: If True, uses Nerd Fonts. If False, uses ASCII fallback.
    """
    global _USE_NERD_FONTS
    _USE_NERD_FONTS = enable


def node_icon(node_type: str) -> str:
    """
    Returns a visual icon for the given node type.

    Args:
        node_type: The raw node type string from tree-sitter.

    Returns:
        A single character string (glyph or ASCII).
    """
    # Normalize once for performance
    t = node_type.lower()

    if _USE_NERD_FONTS:
        return _get_nerd_icon(t)
    return _get_ascii_icon(t)


def _get_ascii_icon(normalized_type: str) -> str:
    """Returns a single-char ASCII representation."""
    match normalized_type:
        case t if "function" in t or "def" in t or "method" in t:
            return "f"
        case t if "class" in t or "struct" in t:
            return "C"
        case t if "import" in t or "module" in t:
            return "I"

        # Flow Control
        case t if t.startswith("if") or "condition" in t:
            return "?"
        case t if "try" in t or "except" in t or "catch" in t:
            return "!"
        case t if "return" in t:
            return "->"

        # Data
        case t if "string" in t:
            return "str"
        case t if "number" in t or "integer" in t or "float" in t:
            return "num"

        # Default
        case _:
            return "+"


def _get_nerd_icon(normalized_type: str) -> str:
    """Returns a Nerd Font glyph based on node semantics."""
    match normalized_type:
        # --- Control Flow ---
        case t if t.startswith("if") or "condition" in t:
            return ""
        case t if "for" in t or "while" in t or "loop" in t:
            return ""
        case t if "return" in t:
            return ""
        case t if "try" in t:
            return "󰙨"
        case t if "except" in t or "raise" in t or "catch" in t:
            return "󰨮"

        # --- Structure ---
        case t if "class" in t or "struct" in t:
            return ""
        case t if "function" in t or "method" in t or "def" in t:
            return "󰡱"
        case t if "lambda" in t:
            return "󰘧"
        case t if "import" in t or "use" in t or "include" in t:
            return "󰋺"
        case t if "module" in t:
            return "󰆧"

        # --- Data Types ---
        case t if "string" in t:
            return ""
        case t if "number" in t or "integer" in t or "float" in t:
            return ""
        case t if "identifier" in t or "variable" in t:
            return ""
        case t if "comment" in t:
            return "󰆈"

        # --- Default ---
        case _:
            return ""  # Generic box/block


def detect_language(suffix: str) -> str:
    """
    Maps file extension to tree-sitter language name.

    Args:
        suffix: The file extension (e.g., '.py').

    Returns:
        The tree-sitter language identifier (default: 'python').
    """
    mapping = {
        ".py": "python",
        ".rs": "rust",
        ".go": "go",
        ".c": "c",
        ".cpp": "cpp",
        ".cc": "cpp",
        ".h": "cpp",
        ".hpp": "cpp",
        ".js": "javascript",
        ".jsx": "javascript",
        ".ts": "typescript",
        ".tsx": "tsx",
        ".java": "java",
        ".rb": "ruby",
        ".sh": "bash",
        ".json": "json",
        ".toml": "toml",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".md": "markdown",
        ".lua": "lua",
        ".cs": "c_sharp",
    }
    return mapping.get(suffix.lower(), "python")


def map_to_pygments(ts_lang: str) -> str:
    """
    Maps tree-sitter language identifier to pygments lexer alias.

    Args:
        ts_lang: The language string from tree-sitter.

    Returns:
        The compatible Pygments lexer name.
    There's some chances this won't work correctly. In that case... deal with it.
    """
    overrides = {
        "c_sharp": "csharp",
        "cpp": "cpp",
        "javascript": "js",
        "typescript": "ts",
        "bash": "bash",
    }
    return overrides.get(ts_lang, ts_lang)
