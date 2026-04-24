from __future__ import annotations
from copy import copy
from typing import Any
from tomlkit.exceptions import ParseError
from tomlkit.exceptions import UnexpectedCharError
from tomlkit.toml_char import TOMLChar

class _State:

    def __init__(self, source: Source, save_marker: bool | None=False, restore: bool | None=False) -> None:
        self._source = source
        self._save_marker = save_marker
        self.restore = restore

    def __enter__(self) -> _State:
        self._chars = copy(self._source._chars)
        self._idx = self._source._idx
        self._current = self._source._current
        self._marker = self._source._marker
        return self

    def __exit__(self, exception_type: type[BaseException] | None, exception_val: BaseException | None, trace: Any) -> None:
        if self.restore or exception_type:
            self._source._chars = self._chars
            self._source._idx = self._idx
            self._source._current = self._current
            if self._save_marker:
                self._source._marker = self._marker

class _StateHandler:
    """
    State preserver for the Parser.
    """

    def __init__(self, source: Source) -> None:
        self._source = source
        self._states: list[_State] = []

    def __call__(self, save_marker: bool | None=False, restore: bool | None=False) -> _State:
        return _State(self._source, save_marker, restore)

    def __enter__(self) -> _State:
        state = self()
        self._states.append(state)
        return state.__enter__()

    def __exit__(self, exception_type: type[BaseException] | None, exception_val: BaseException | None, trace: Any) -> None:
        state = self._states.pop()
        state.__exit__(exception_type, exception_val, trace)

class Source(str):
    EOF = TOMLChar('\x00')

    def __init__(self, _: str) -> None:
        pass

    def reset(self) -> None:
        pass

    @property
    def state(self) -> _StateHandler:
        pass

    @property
    def idx(self) -> int:
        pass

    @property
    def current(self) -> TOMLChar:
        pass

    @property
    def marker(self) -> int:
        pass

    def extract(self) -> str:
        """
        Extracts the value between marker and index
        """
        pass

    def inc(self, exception: type[ParseError] | None=None) -> bool:
        """
        Increments the parser if the end of the input has not been reached.
        Returns whether or not it was able to advance.
        """
        pass

    def inc_n(self, n: int, exception: type[ParseError] | None=None) -> bool:
        """
        Increments the parser by n characters
        if the end of the input has not been reached.
        """
        pass

    def consume(self, chars: str, min: int=0, max: int=-1) -> None:
        """
        Consume chars until min/max is satisfied is valid.
        """
        pass

    def end(self) -> bool:
        """
        Returns True if the parser has reached the end of the input.
        """
        pass

    def mark(self) -> None:
        """
        Sets the marker to the index's current position
        """
        pass

    def parse_error(self, exception: type[ParseError]=ParseError, *args: Any, **kwargs: Any) -> ParseError:
        """
        Creates a generic "parse error" at the current position.
        """
        pass

    def _to_linecol(self) -> tuple[int, int]:
        pass