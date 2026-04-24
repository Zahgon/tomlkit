import os
import re
from typing import TYPE_CHECKING
from tomlkit.api import loads
from tomlkit.toml_document import TOMLDocument
if TYPE_CHECKING:
    from _typeshed import StrPath as _StrPath
else:
    from typing import Union
    _StrPath = Union[str, os.PathLike]

class TOMLFile:
    """
    Represents a TOML file.

    :param path: path to the TOML file
    """

    def __init__(self, path: _StrPath) -> None:
        self._path = path
        self._linesep: str = os.linesep

    def read(self) -> TOMLDocument:
        """Read the file content as a :class:`tomlkit.toml_document.TOMLDocument`."""
        pass

    def write(self, data: TOMLDocument) -> None:
        """Write the TOMLDocument to the file."""
        pass