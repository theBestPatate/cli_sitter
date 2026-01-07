import argparse
import sys
from pathlib import Path

from cli_sitter.core.explorer import ASTExplorer
from cli_sitter.repl.rich_repl import REPL
from cli_sitter.commands import load_commands
from cli_sitter.utils import detect_language, configure_icons


def main() -> None:
    parser = argparse.ArgumentParser(description="CLI Sitter - AST Explorer")
    parser.add_argument("file", type=Path, help="Source file to parse")
    parser.add_argument(
        "--lang",
        type=str,
        help="Force a specific language (e.g., python, rust, go)",
        default=None,
    )
    parser.add_argument(
        "--no-nerd-fonts",
        action="store_true",
        help="Use ASCII characters instead of Nerd Fonts icons",
    )

    args = parser.parse_args()

    if not args.file.exists():
        print(f"Error: File '{args.file}' not found.")
        sys.exit(1)

    # Configure visuals before loading the UI
    use_nerd_fonts = not args.no_nerd_fonts
    configure_icons(use_nerd_fonts)

    source = args.file.read_bytes()

    # Detect language from extension if not provided
    language = args.lang if args.lang else detect_language(args.file.suffix)

    print(f"Loading {args.file.name} as language: {language}")
    if use_nerd_fonts:
        print("UI: Nerd Fonts enabled (use --no-nerd-fonts to disable)")

    try:
        explorer = ASTExplorer(source, language)
    except Exception as e:
        print(f"Initialization Error: {e}")
        sys.exit(1)

    commands = load_commands()
    REPL(explorer, commands).run()


if __name__ == "__main__":
    main()
