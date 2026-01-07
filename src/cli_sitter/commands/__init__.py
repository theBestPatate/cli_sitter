from typing import Dict
from .cmd_protocol import Command_Proc
from .help import HelpCommand
from .man import ManCommand
from .whoami import WhoAmICommand
from .stat import StatCommand
from .grep import GrepCommand
from .back import BackCommand
from .pwd import PwdCommand
from .cd import CdCommand
from .ls import LsCommand
from .tree import TreeCommand
from .feh import FehCommand


def load_commands() -> Dict[str, Command_Proc]:
    registry: Dict[str, Command_Proc] = {}

    # Navigation
    registry["cd"] = CdCommand()
    registry["pwd"] = PwdCommand()
    registry["back"] = BackCommand()

    # Visualization
    registry["ls"] = LsCommand()
    registry["tree"] = TreeCommand()
    registry["feh"] = FehCommand()
    registry["whoami"] = WhoAmICommand()
    registry["stat"] = StatCommand()

    # System
    registry["grep"] = GrepCommand()
    registry["help"] = HelpCommand(registry)
    registry["man"] = ManCommand(registry)

    return registry
