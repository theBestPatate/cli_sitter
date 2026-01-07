"""
REPL (Read-Eval-Print Loop) module.

This module implements the interactive shell for the CLI-Sitter application.
It uses the shlex library with specific punctuation configuration to ensure
proper tokenization of pipes, enabling ~~robust~~ state-machine based autocompletion.
"""

import readline
import shlex
from enum import Enum, auto
from typing import List, Optional
from rich.console import Console

from ..core.explorer import ASTExplorer
from ..commands.cmd_protocol import Command_Proc


class CompletionState(Enum):
    """Represents the active context for autocompletion."""

    COMMAND = auto()
    ARGUMENT = auto()


class PathCompleter:
    """Helper class to generate path suggestions based on the AST structure."""

    def __init__(self, explorer: ASTExplorer):
        self.explorer = explorer

    def suggest(self, partial_path: str, include_virtual: bool = False) -> List[str]:
        """Generates valid path completions."""
        # 1. Parse Directory Context
        if "/" in partial_path:
            dir_path, base_prefix = partial_path.rsplit("/", 1)
            search_path = dir_path
        else:
            dir_path = ""
            base_prefix = partial_path
            search_path = ""

        # 2. Resolve AST Node
        target_node = (
            self.explorer.resolve_path(search_path)
            if search_path
            else self.explorer.node
        )

        if not target_node:
            return []

        # 3. Gather Candidates
        mapping = self.explorer.index.get(target_node, {})
        candidates = list(mapping.keys()) + [".."]

        if include_virtual:
            candidates.append("code.png")

        # 4. Filter and Format
        matches = [c for c in candidates if c.startswith(base_prefix)]
        results = []

        prefix_str = (dir_path + "/") if dir_path else ""

        for m in matches:
            full_completion = prefix_str + m

            # Determine if we should append a slash
            is_dir = False
            if m == "..":
                is_dir = True
            elif m == "code.png":
                is_dir = False
            else:
                child = mapping.get(m)
                if child and child in self.explorer.index:
                    is_dir = True

            if is_dir:
                full_completion += "/"

            results.append(full_completion)

        return results


class REPL:
    """Interactive shell for navigating and inspecting the AST."""

    def __init__(
        self,
        explorer: ASTExplorer,
        commands: dict[str, Command_Proc],
    ) -> None:
        self.explorer = explorer
        self.commands = commands
        self.console = Console()
        self.path_completer = PathCompleter(explorer)
        self.last_command: Optional[str] = None
        self._init_readline()

    def _init_readline(self) -> None:
        """
        Configures readline.
        We include '|' in delimiters so readline treats the pipe as a word boundary,
        ensuring 'ls|grep' is tokenized as [ls, |, grep] by readline before completion.
        """
        readline.set_completer_delims(" \t\n|")
        readline.set_completer(self._complete)
        readline.parse_and_bind("tab: complete")

    def _tokenize_with_pipes(self, raw: str) -> List[str]:
        """
        Robustly tokenizes input treating '|' as a separator using shlex punctuation.

        Args:
            raw: The raw input string.

        Returns:
            A list of tokens, e.g., 'ls|grep' -> ['ls', '|', 'grep'].
        """
        try:
            lexer = shlex.shlex(raw, posix=True, punctuation_chars="|")
            lexer.whitespace_split = True
            return list(lexer)
        except ValueError:
            # Propagate error (e.g. unclosed quote) for state machine fallback
            raise

    def _determine_state(self, full_line: str) -> CompletionState:
        """
        Determines the current completion state using robust tokenization.
        """
        try:
            tokens = self._tokenize_with_pipes(full_line)
        except ValueError:
            # Fallback for invalid syntax (e.g. open quotes)
            return CompletionState.ARGUMENT

        if not tokens:
            return CompletionState.COMMAND

        # 1. Pipe Logic: If the last token is a pipe, we are starting a new command.
        if tokens[-1] == "|":
            return CompletionState.COMMAND

        # 2. Pipe Context: Isolate tokens after the last pipe
        if "|" in tokens:
            # Find the last pipe index
            # (rindex logic via reversal)
            last_pipe_idx = len(tokens) - 1 - tokens[::-1].index("|")
            active_tokens = tokens[last_pipe_idx + 1 :]
        else:
            active_tokens = tokens

        if not active_tokens:
            return CompletionState.COMMAND

        # 3. State Determination
        # If we have exactly one token in the active segment:
        if len(active_tokens) == 1:
            # Check for trailing whitespace in the raw line.
            # If space exists after the word, we are done with the command -> ARGUMENT.
            if full_line and full_line[-1].isspace():
                return CompletionState.ARGUMENT
            else:
                # Cursor is touching the word -> COMMAND
                return CompletionState.COMMAND

        # If > 1 token, we are definitely in ARGUMENT mode
        return CompletionState.ARGUMENT

    def _complete(self, text: str, state: int) -> Optional[str]:
        """Main autocomplete entry point."""
        full_line = readline.get_line_buffer()
        current_state = self._determine_state(full_line)

        match current_state:
            case CompletionState.COMMAND:
                return self._suggest_commands(text, state)

            case CompletionState.ARGUMENT:
                # We need the active command name to filter args.
                try:
                    tokens = self._tokenize_with_pipes(full_line)

                    if "|" in tokens:
                        last_pipe_idx = len(tokens) - 1 - tokens[::-1].index("|")
                        active_tokens = tokens[last_pipe_idx + 1 :]
                    else:
                        active_tokens = tokens

                    cmd_name = active_tokens[0] if active_tokens else ""
                    return self._suggest_paths(cmd_name, text, state)
                except ValueError:
                    return None

        return None

    def _suggest_commands(self, text: str, state: int) -> Optional[str]:
        """State Action: Filter available commands."""
        options = [c + " " for c in self.commands if c.startswith(text)]
        return options[state] if state < len(options) else None

    def _suggest_paths(self, cmd_name: str, text: str, state: int) -> Optional[str]:
        """State Action: Filter paths based on the active command."""
        include_virtual = cmd_name == "feh"

        if cmd_name in ("cd", "ls", "tree", "feh"):
            options = self.path_completer.suggest(text, include_virtual=include_virtual)
            return options[state] if state < len(options) else None

        return None

    def _dispatch(self, raw: str) -> None:
        """Parses and executes command string."""
        try:
            tokens = self._tokenize_with_pipes(raw)
        except ValueError as e:
            self.console.print(f"[red]Syntax error: {e}[/red]")
            return

        if not tokens:
            return

        cmd_tokens = tokens
        grep_args: List[str] = []

        # Handle Pipe Logic
        if "|" in tokens:
            try:
                pipe_idx = tokens.index("|")

                left_side = tokens[:pipe_idx]
                right_side = tokens[pipe_idx + 1 :]

                cmd_tokens = left_side

                # Validation: We only support piping to 'grep'
                if right_side and right_side[0] == "grep":
                    pattern_found = False
                    for t in right_side[1:]:
                        if t in ("-i", "--ignore-case"):
                            grep_args.append("--ignore-case")
                        elif not t.startswith("-") and not pattern_found:
                            grep_args.extend(["--grep", t])
                            pattern_found = True
                else:
                    self.console.print(
                        "[yellow]Only piping to 'grep' is supported.[/yellow]"
                    )
                    return
            except ValueError:
                self.console.print("[red]Pipe parsing error[/red]")
                return

        if not cmd_tokens:
            return

        cmd_name = cmd_tokens[0]
        args = cmd_tokens[1:]

        # Inject the grep args (if any)
        args.extend(grep_args)

        if cmd_name in ("q", "quit", "exit"):
            raise EOFError

        cmd = self.commands.get(cmd_name)
        if not cmd:
            self.console.print(f"[red]Unknown command: {cmd_name}[/red]")
            return

        try:
            cmd(self.explorer, args, self.console)
        except Exception as e:
            self.console.print(f"[red]Error executing '{cmd_name}': {e}[/red]")

    def run(self) -> None:
        """Starts the main REPL loop."""
        self.console.print("[bold green]CLI Sitter Ready[/bold green]")
        while True:
            try:
                raw = input("> ").strip()
            except (EOFError, KeyboardInterrupt):
                self.console.print("\nGoodbye!")
                break

            if not raw:
                continue

            if raw == "!!" and self.last_command:
                raw = self.last_command
                self.console.print(f"[dim]{raw}[/dim]")

            self.last_command = raw
            self._dispatch(raw)
