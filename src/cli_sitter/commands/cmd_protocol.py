from typing import Protocol, Sequence
from rich.console import Console
from ..core.explorer import ASTExplorer


class Command_Proc(Protocol):
    """
    A CLI command executed against the explorer state.
    """

    name: str
    help: str

    def __call__(
        self,
        explorer: "ASTExplorer",
        args: Sequence[str],
        console: Console,
    ) -> None: ...
