from __future__ import annotations
import datetime
import re
import string
from typing import Any
from tomlkit._compat import decode
from tomlkit._utils import RFC_3339_LOOSE
from tomlkit._utils import _escaped
from tomlkit._utils import parse_rfc3339
from tomlkit.container import Container
from tomlkit.exceptions import EmptyKeyError
from tomlkit.exceptions import EmptyTableNameError
from tomlkit.exceptions import InternalParserError
from tomlkit.exceptions import InvalidCharInStringError
from tomlkit.exceptions import InvalidControlChar
from tomlkit.exceptions import InvalidDateError
from tomlkit.exceptions import InvalidDateTimeError
from tomlkit.exceptions import InvalidNumberError
from tomlkit.exceptions import InvalidTimeError
from tomlkit.exceptions import InvalidUnicodeValueError
from tomlkit.exceptions import ParseError
from tomlkit.exceptions import UnexpectedCharError
from tomlkit.exceptions import UnexpectedEofError
from tomlkit.items import AoT
from tomlkit.items import Array
from tomlkit.items import Bool
from tomlkit.items import BoolType
from tomlkit.items import Comment
from tomlkit.items import Date
from tomlkit.items import DateTime
from tomlkit.items import Float
from tomlkit.items import InlineTable
from tomlkit.items import Integer
from tomlkit.items import Item
from tomlkit.items import Key
from tomlkit.items import KeyType
from tomlkit.items import Null
from tomlkit.items import SingleKey
from tomlkit.items import String
from tomlkit.items import StringType
from tomlkit.items import Table
from tomlkit.items import Time
from tomlkit.items import Trivia
from tomlkit.items import Whitespace
from tomlkit.source import Source
from tomlkit.source import _StateHandler
from tomlkit.toml_char import TOMLChar
from tomlkit.toml_document import TOMLDocument
CTRL_I = 9
CTRL_J = 10
CTRL_M = 13
CTRL_CHAR_LIMIT = 31
CHR_DEL = 127

class Parser:
    """
    Parser for TOML documents.
    """

    def __init__(self, string: str | bytes) -> None:
        self._src = Source(decode(string))
        self._aot_stack: list[Key] = []

    @property
    def _state(self) -> _StateHandler:
        return self._src.state

    @property
    def _idx(self) -> int:
        pass

    @property
    def _current(self) -> TOMLChar:
        pass

    @property
    def _marker(self) -> int:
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

    def parse(self) -> TOMLDocument:
        pass

    def _merge_ws(self, item: Item, container: Container) -> bool:
        """
        Merges the given Item with the last one currently in the given Container if
        both are whitespace items.

        Returns True if the items were merged.
        """
        pass

    def _is_child(self, parent: Key, child: Key) -> bool:
        """
        Returns whether a key is strictly a child of another key.
        AoT siblings are not considered children of one another.
        """
        pass

    def _parse_item(self) -> tuple[Key | None, Item] | None:
        """
        Attempts to parse the next item and returns it, along with its key
        if the item is value-like.
        """
        pass

    def _parse_comment_trail(self, parse_trail: bool=True) -> tuple[str, str, str]:
        """
        Returns (comment_ws, comment, trail)
        If there is no comment, comment_ws and comment will
        simply be empty.
        """
        pass

    def _parse_key_value(self, parse_comment: bool=False) -> tuple[Key, Item]:
        pass

    def _parse_key(self) -> Key:
        """
        Parses a Key at the current position;
        WS before the key must be exhausted first at the callsite.
        """
        pass

    def _parse_quoted_key(self) -> Key:
        """
        Parses a key enclosed in either single or double quotes.
        """
        pass

    def _parse_bare_key(self) -> Key:
        """
        Parses a bare key.
        """
        pass

    def _parse_value(self) -> Item:
        """
        Attempts to parse a value at the current position.
        """
        pass

    def _parse_true(self) -> Bool:
        pass

    def _parse_false(self) -> Bool:
        pass

    def _parse_bool(self, style: BoolType) -> Bool:
        pass

    def _parse_array(self) -> Array:
        pass

    def _parse_inline_table(self) -> InlineTable:
        pass

    def _parse_number(self, raw: str, trivia: Trivia) -> Item | None:
        pass

    def _parse_literal_string(self) -> String:
        pass

    def _parse_basic_string(self) -> String:
        pass

    def _parse_escaped_char(self, multiline: bool) -> str:
        pass

    def _parse_string(self, delim: StringType) -> String:
        pass

    def _parse_table(self, parent_name: Key | None=None, parent: Table | None=None) -> tuple[Key, Table | AoT]:
        """
        Parses a table element.
        """
        pass

    def _peek_table(self) -> tuple[bool, Key]:
        """
        Peeks ahead non-intrusively by cloning then restoring the
        initial state of the parser.

        Returns the name of the table about to be parsed,
        as well as whether it is part of an AoT.
        """
        pass

    def _parse_aot(self, first: Table, name_first: Key) -> AoT:
        """
        Parses all siblings of the provided table first and bundles them into
        an AoT.
        """
        pass

    def _peek(self, n: int) -> str:
        """
        Peeks ahead n characters.

        n is the max number of characters that will be peeked.
        """
        pass

    def _peek_unicode(self, is_long: bool) -> tuple[str | None, str | None]:
        """
        Peeks ahead non-intrusively by cloning then restoring the
        initial state of the parser.

        Returns the unicode value is it's a valid one else None.
        """
        pass

    def _peek_hex(self) -> tuple[str | None, str | None]:
        pass