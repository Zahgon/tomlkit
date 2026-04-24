from __future__ import annotations
import abc
import copy
import dataclasses
import inspect
import re
import string
from collections.abc import Collection
from collections.abc import Iterable
from collections.abc import Iterator
from collections.abc import Sequence
from datetime import date
from datetime import datetime
from datetime import time
from datetime import timedelta
from datetime import tzinfo
from enum import Enum
from typing import TYPE_CHECKING
from typing import Any
from typing import TypeVar
from typing import overload
from tomlkit._compat import PY38
from tomlkit._compat import decode
from tomlkit._types import _CustomDict
from tomlkit._types import _CustomFloat
from tomlkit._types import _CustomInt
from tomlkit._types import _CustomList
from tomlkit._utils import CONTROL_CHARS
from tomlkit._utils import escape_string
from tomlkit.exceptions import ConvertError
from tomlkit.exceptions import InvalidStringError
if TYPE_CHECKING:
    from typing import Protocol
    from tomlkit import container
    from tomlkit.container import OutOfOrderTableProxy

    class Encoder(Protocol):

        def __call__(self, __value: Any, /) -> Item:
            ...
ItemT = TypeVar('ItemT', bound='Item')
CUSTOM_ENCODERS: list[Encoder] = []
AT = TypeVar('AT', bound='AbstractTable')

@overload
def item(value: bool, _parent: Item | None=..., _sort_keys: bool=...) -> Bool:
    ...

@overload
def item(value: int, _parent: Item | None=..., _sort_keys: bool=...) -> Integer:
    ...

@overload
def item(value: float, _parent: Item | None=..., _sort_keys: bool=...) -> Float:
    ...

@overload
def item(value: str, _parent: Item | None=..., _sort_keys: bool=...) -> String:
    ...

@overload
def item(value: datetime, _parent: Item | None=..., _sort_keys: bool=...) -> DateTime:
    ...

@overload
def item(value: date, _parent: Item | None=..., _sort_keys: bool=...) -> Date:
    ...

@overload
def item(value: time, _parent: Item | None=..., _sort_keys: bool=...) -> Time:
    ...

@overload
def item(value: Sequence[dict[str, Any]], _parent: Item | None=..., _sort_keys: bool=...) -> AoT:
    ...

@overload
def item(value: Sequence[Any], _parent: Item | None=..., _sort_keys: bool=...) -> Array:
    ...

@overload
def item(value: dict[str, Any], _parent: Array=..., _sort_keys: bool=...) -> InlineTable:
    ...

@overload
def item(value: dict[str, Any], _parent: Item | None=..., _sort_keys: bool=...) -> Table:
    ...

@overload
def item(value: ItemT, _parent: Item | None=..., _sort_keys: bool=...) -> ItemT:
    ...

@overload
def item(value: object, _parent: Item | None=..., _sort_keys: bool=...) -> Item:
    ...

def item(value: Any, _parent: Item | None=None, _sort_keys: bool=False) -> Item:
    """Create a TOML item from a Python object.

    :Example:

    >>> item(42)
    42
    >>> item([1, 2, 3])
    [1, 2, 3]
    >>> item({'a': 1, 'b': 2})
    a = 1
    b = 2
    """
    pass

class StringType(Enum):
    SLB = '"'
    MLB = '"""'
    SLL = "'"
    MLL = "'''"

    @classmethod
    def select(cls, literal: bool=False, multiline: bool=False) -> StringType:
        pass

    @property
    def escaped_sequences(self) -> Collection[str]:
        pass

    @property
    def invalid_sequences(self) -> Collection[str]:
        pass

    @property
    def unit(self) -> str:
        pass

    def is_basic(self) -> bool:
        pass

    def is_literal(self) -> bool:
        pass

    def is_singleline(self) -> bool:
        pass

    def is_multiline(self) -> bool:
        pass

    def toggle(self) -> StringType:
        pass

class BoolType(Enum):
    TRUE = 'true'
    FALSE = 'false'

    def __bool__(self) -> bool:
        return {BoolType.TRUE: True, BoolType.FALSE: False}[self]

    def __iter__(self) -> Iterator[str]:
        return iter(self.value)

    def __len__(self) -> int:
        return len(self.value)

@dataclasses.dataclass
class Trivia:
    """
    Trivia information (aka metadata).
    """
    indent: str = ''
    comment_ws: str = ''
    comment: str = ''
    trail: str = '\n'

    def copy(self) -> Trivia:
        pass

class KeyType(Enum):
    """
    The type of a Key.

    Keys can be bare (unquoted), or quoted using basic ("), or literal (')
    quotes following the same escaping rules as single-line StringType.
    """
    Bare = ''
    Basic = '"'
    Literal = "'"

class Key(abc.ABC):
    """Base class for a key"""
    sep: str
    _original: str
    _keys: list[SingleKey]
    _dotted: bool
    key: str

    @abc.abstractmethod
    def __hash__(self) -> int:
        pass

    @abc.abstractmethod
    def __eq__(self, __o: object) -> bool:
        pass

    def is_dotted(self) -> bool:
        """If the key is followed by other keys"""
        pass

    def __iter__(self) -> Iterator[SingleKey]:
        return iter(self._keys)

    def concat(self, other: Key) -> DottedKey:
        """Concatenate keys into a dotted key"""
        pass

    def is_multi(self) -> bool:
        """Check if the key contains multiple keys"""
        pass

    def as_string(self) -> str:
        """The TOML representation"""
        pass

    def __str__(self) -> str:
        return self.as_string()

    def __repr__(self) -> str:
        return f'<Key {self.as_string()}>'

class SingleKey(Key):
    """A single key"""

    def __init__(self, k: str, t: KeyType | None=None, sep: str | None=None, original: str | None=None) -> None:
        pass

    @property
    def delimiter(self) -> str:
        """The delimiter: double quote/single quote/none"""
        pass

    def is_bare(self) -> bool:
        """Check if the key is bare"""
        pass

    def __hash__(self) -> int:
        return hash(self.key)

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, Key):
            return isinstance(other, SingleKey) and self.key == other.key
        return bool(self.key == other)

class DottedKey(Key):

    def __init__(self, keys: Iterable[SingleKey], sep: str | None=None, original: str | None=None) -> None:
        pass

    def __hash__(self) -> int:
        return hash(tuple(self._keys))

    def __eq__(self, __o: object) -> bool:
        return isinstance(__o, DottedKey) and self._keys == __o._keys

class Item:
    """
    An item within a TOML document.
    """

    def __init__(self, trivia: Trivia) -> None:
        self._trivia = trivia

    @property
    def trivia(self) -> Trivia:
        """The trivia element associated with this item"""
        pass

    @property
    def discriminant(self) -> int:
        raise NotImplementedError()

    def as_string(self) -> str:
        """The TOML representation"""
        pass

    @property
    def value(self) -> Any:
        return self

    def unwrap(self) -> Any:
        """Returns as pure python object (ppo)"""
        pass

    def comment(self, comment: str) -> Item:
        """Attach a comment to this item"""
        pass

    def indent(self, indent: int) -> Item:
        """Indent this item with given number of spaces"""
        pass

    def is_boolean(self) -> bool:
        pass

    def is_table(self) -> bool:
        pass

    def is_inline_table(self) -> bool:
        pass

    def is_aot(self) -> bool:
        pass

    def _getstate(self, protocol: int=3) -> tuple[object, ...]:
        pass

    def __reduce__(self) -> tuple[type, tuple[object, ...]]:
        return self.__reduce_ex__(2)

    def __reduce_ex__(self, protocol: int) -> tuple[type, tuple[object, ...]]:
        return (self.__class__, self._getstate(protocol))

    def __getitem__(self, key: Key | str | int) -> Any:
        raise TypeError(f'{type(self).__name__} does not support item access')

    def __setitem__(self, key: Key | str | int, value: Any) -> None:
        raise TypeError(f'{type(self).__name__} does not support item assignment')

    def __delitem__(self, key: Key | str | int) -> None:
        raise TypeError(f'{type(self).__name__} does not support item deletion')

class Whitespace(Item):
    """
    A whitespace literal.
    """

    def __init__(self, s: str, fixed: bool=False) -> None:
        self._s = s
        self._fixed = fixed

    @property
    def s(self) -> str:
        pass

    @property
    def value(self) -> str:
        """The wrapped string of the whitespace"""
        return self._s

    @property
    def trivia(self) -> Trivia:
        raise RuntimeError('Called trivia on a Whitespace variant.')

    @property
    def discriminant(self) -> int:
        pass

    def is_fixed(self) -> bool:
        """If the whitespace is fixed, it can't be merged or discarded from the output."""
        pass

    def as_string(self) -> str:
        pass

    def __repr__(self) -> str:
        return f'<{self.__class__.__name__} {self._s!r}>'

    def _getstate(self, protocol: int=3) -> tuple[str, bool]:
        pass

class Comment(Item):
    """
    A comment literal.
    """

    @property
    def discriminant(self) -> int:
        pass

    def as_string(self) -> str:
        pass

    def __str__(self) -> str:
        return f'{self._trivia.indent}{decode(self._trivia.comment)}'

class Integer(Item, _CustomInt):
    """
    An integer literal.
    """

    def __new__(cls, value: int, trivia: Trivia, raw: str) -> Integer:
        return int.__new__(cls, value)

    def __init__(self, value: int, trivia: Trivia, raw: str) -> None:
        pass

    def unwrap(self) -> int:
        pass
    __int__ = unwrap

    def __hash__(self) -> int:
        return hash(self.unwrap())

    @property
    def discriminant(self) -> int:
        pass

    @property
    def value(self) -> int:
        """The wrapped integer value"""
        return self

    def as_string(self) -> str:
        pass

    def _new(self, result: int) -> Integer:
        pass

    def _getstate(self, protocol: int=3) -> tuple[int, Trivia, str]:
        pass

    def __abs__(self) -> Integer:
        return self._new(int.__abs__(self))

    def __add__(self, other: object) -> Integer:
        result = int.__add__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __and__(self, other: object) -> Integer:
        result = int.__and__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __ceil__(self) -> Integer:
        return self._new(int.__ceil__(self))
    __eq__ = int.__eq__

    def __floor__(self) -> Integer:
        return self._new(int.__floor__(self))

    def __floordiv__(self, other: object) -> Integer:
        result = int.__floordiv__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __invert__(self) -> Integer:
        return self._new(int.__invert__(self))
    __le__ = int.__le__

    def __lshift__(self, other: object) -> Integer:
        result = int.__lshift__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)
    __lt__ = int.__lt__

    def __mod__(self, other: object) -> Integer:
        result = int.__mod__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __mul__(self, other: object) -> Integer:
        result = int.__mul__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __neg__(self) -> Integer:
        return self._new(int.__neg__(self))

    def __or__(self, other: object) -> Integer:
        result = int.__or__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __pos__(self) -> Integer:
        return self._new(int.__pos__(self))

    def __pow__(self, other: int, mod: int | None=None) -> Integer:
        result = int.__pow__(self, other) if mod is None else int.__pow__(self, other, mod)
        return self._new(result)

    def __radd__(self, other: object) -> Integer:
        result = int.__radd__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rand__(self, other: object) -> Integer:
        result = int.__rand__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rfloordiv__(self, other: object) -> Integer:
        result = int.__rfloordiv__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rlshift__(self, other: object) -> Integer:
        result = int.__rlshift__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rmod__(self, other: object) -> Integer:
        result = int.__rmod__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rmul__(self, other: object) -> Integer:
        result = int.__rmul__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __ror__(self, other: object) -> Integer:
        result = int.__ror__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __round__(self, ndigits: int=0) -> Integer:
        return self._new(int.__round__(self, ndigits))

    def __rpow__(self, other: int, mod: int | None=None) -> Integer:
        result = int.__rpow__(self, other) if mod is None else int.__rpow__(self, other, mod)
        return self._new(result)

    def __rrshift__(self, other: object) -> Integer:
        result = int.__rrshift__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rshift__(self, other: object) -> Integer:
        result = int.__rshift__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rxor__(self, other: object) -> Integer:
        result = int.__rxor__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __sub__(self, other: object) -> Integer:
        result = int.__sub__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rsub__(self, other: object) -> Integer:
        result = int.__rsub__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __trunc__(self) -> Integer:
        return self._new(int.__trunc__(self))

    def __xor__(self, other: object) -> Integer:
        result = int.__xor__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rtruediv__(self, other: object) -> Float:
        result = int.__rtruediv__(self, other)
        if result is NotImplemented:
            return result
        return Float._new(self, result)

    def __truediv__(self, other: object) -> Float:
        result = int.__truediv__(self, other)
        if result is NotImplemented:
            return result
        return Float._new(self, result)

class Float(Item, _CustomFloat):
    """
    A float literal.
    """

    def __new__(cls, value: float, trivia: Trivia, raw: str) -> Float:
        return float.__new__(cls, value)

    def __init__(self, value: float, trivia: Trivia, raw: str) -> None:
        pass

    def unwrap(self) -> float:
        pass
    __float__ = unwrap

    def __hash__(self) -> int:
        return hash(self.unwrap())

    @property
    def discriminant(self) -> int:
        pass

    @property
    def value(self) -> float:
        """The wrapped float value"""
        return self

    def as_string(self) -> str:
        pass

    def _new(self, result: float) -> Float:
        pass

    def _getstate(self, protocol: int=3) -> tuple[float, Trivia, str]:
        pass

    def __abs__(self) -> Float:
        return self._new(float.__abs__(self))

    def __add__(self, other: object) -> Float:
        result = float.__add__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)
    __eq__ = float.__eq__

    def __floordiv__(self, other: object) -> Float:
        result = float.__floordiv__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)
    __le__ = float.__le__
    __lt__ = float.__lt__

    def __mod__(self, other: object) -> Float:
        result = float.__mod__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __mul__(self, other: object) -> Float:
        result = float.__mul__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __neg__(self) -> Float:
        return self._new(float.__neg__(self))

    def __pos__(self) -> Float:
        return self._new(float.__pos__(self))

    def __pow__(self, other: object, mod: None=None) -> Float:
        result = float.__pow__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __radd__(self, other: object) -> Float:
        result = float.__radd__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rfloordiv__(self, other: object) -> Float:
        result = float.__rfloordiv__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rmod__(self, other: object) -> Float:
        result = float.__rmod__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rmul__(self, other: object) -> Float:
        result = float.__rmul__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __round__(self, ndigits: int=0) -> Float:
        return self._new(float.__round__(self, ndigits))

    def __rpow__(self, other: object, mod: None=None) -> Float:
        result = float.__rpow__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rtruediv__(self, other: object) -> Float:
        result = float.__rtruediv__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __truediv__(self, other: object) -> Float:
        result = float.__truediv__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __sub__(self, other: object) -> Float:
        result = float.__sub__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)

    def __rsub__(self, other: object) -> Float:
        result = float.__rsub__(self, other)
        if result is NotImplemented:
            return result
        return self._new(result)
    __trunc__ = float.__trunc__
    __ceil__ = float.__ceil__
    __floor__ = float.__floor__

class Bool(Item):
    """
    A boolean literal.
    """

    def __init__(self, t: int | BoolType, trivia: Trivia) -> None:
        super().__init__(trivia)
        self._value = bool(t)

    def unwrap(self) -> bool:
        pass

    @property
    def discriminant(self) -> int:
        pass

    @property
    def value(self) -> bool:
        """The wrapped boolean value"""
        return self._value

    def as_string(self) -> str:
        pass

    def _getstate(self, protocol: int=3) -> tuple[bool, Trivia]:
        pass

    def __bool__(self) -> bool:
        return self._value
    __nonzero__ = __bool__

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, bool):
            return NotImplemented
        return other == self._value

    def __hash__(self) -> int:
        return hash(self._value)

    def __repr__(self) -> str:
        return repr(self._value)

class DateTime(Item, datetime):
    """
    A datetime literal.
    """

    def __new__(cls, year: int, month: int, day: int, hour: int, minute: int, second: int, microsecond: int, tzinfo: tzinfo | None, trivia: Trivia | None=None, raw: str | None=None, **kwargs: object) -> DateTime:
        return datetime.__new__(cls, year, month, day, hour, minute, second, microsecond, tzinfo=tzinfo)

    def __init__(self, year: int, month: int, day: int, hour: int, minute: int, second: int, microsecond: int, tzinfo: tzinfo | None, trivia: Trivia | None=None, raw: str | None=None, **kwargs: object) -> None:
        super().__init__(trivia or Trivia())
        self._raw = raw or self.isoformat()

    def unwrap(self) -> datetime:
        pass

    @property
    def discriminant(self) -> int:
        pass

    @property
    def value(self) -> datetime:
        return self

    def as_string(self) -> str:
        pass

    def __add__(self, other: timedelta) -> DateTime:
        if PY38:
            result = datetime(self.year, self.month, self.day, self.hour, self.minute, self.second, self.microsecond, self.tzinfo).__add__(other)
        else:
            result = super().__add__(other)
        return self._new(result)

    @overload
    def __sub__(self, other: timedelta) -> DateTime:
        ...

    @overload
    def __sub__(self, other: datetime) -> timedelta:
        ...

    def __sub__(self, other: timedelta | datetime) -> DateTime | timedelta:
        if PY38:
            result = datetime(self.year, self.month, self.day, self.hour, self.minute, self.second, self.microsecond, self.tzinfo).__sub__(other)
        else:
            result = super().__sub__(other)
        if isinstance(result, datetime):
            result = self._new(result)
        return result

    def replace(self, *args: object, **kwargs: object) -> DateTime:
        pass

    def astimezone(self, tz: tzinfo) -> DateTime:
        pass

    def _new(self, result: datetime) -> DateTime:
        pass

    def _getstate(self, protocol: int=3) -> tuple[int, int, int, int, int, int, int, tzinfo | None, Trivia, str]:
        pass

class Date(Item, date):
    """
    A date literal.
    """

    def __new__(cls, year: int, month: int, day: int, trivia: Trivia | None=None, raw: str='') -> Date:
        return date.__new__(cls, year, month, day)

    def __init__(self, year: int, month: int, day: int, trivia: Trivia | None=None, raw: str='') -> None:
        super().__init__(trivia or Trivia())
        self._raw = raw

    def unwrap(self) -> date:
        pass

    @property
    def discriminant(self) -> int:
        pass

    @property
    def value(self) -> date:
        return self

    def as_string(self) -> str:
        pass

    def __add__(self, other: timedelta) -> Date:
        if PY38:
            result = date(self.year, self.month, self.day).__add__(other)
        else:
            result = super().__add__(other)
        return self._new(result)

    @overload
    def __sub__(self, other: timedelta) -> Date:
        ...

    @overload
    def __sub__(self, other: date) -> timedelta:
        ...

    def __sub__(self, other: timedelta | date) -> Date | timedelta:
        if PY38:
            result = date(self.year, self.month, self.day).__sub__(other)
        else:
            result = super().__sub__(other)
        if isinstance(result, date):
            result = self._new(result)
        return result

    def replace(self, *args: object, **kwargs: object) -> Date:
        pass

    def _new(self, result: date) -> Date:
        pass

    def _getstate(self, protocol: int=3) -> tuple[int, int, int, Trivia, str]:
        pass

class Time(Item, time):
    """
    A time literal.
    """

    def __new__(cls, hour: int, minute: int, second: int, microsecond: int, tzinfo: tzinfo | None, trivia: Trivia | None=None, raw: str='') -> Time:
        return time.__new__(cls, hour, minute, second, microsecond, tzinfo)

    def __init__(self, hour: int, minute: int, second: int, microsecond: int, tzinfo: tzinfo | None, trivia: Trivia | None=None, raw: str='') -> None:
        super().__init__(trivia or Trivia())
        self._raw = raw

    def unwrap(self) -> time:
        pass

    @property
    def discriminant(self) -> int:
        pass

    @property
    def value(self) -> time:
        return self

    def as_string(self) -> str:
        pass

    def replace(self, *args: object, **kwargs: object) -> Time:
        pass

    def _new(self, result: time) -> Time:
        pass

    def _getstate(self, protocol: int=3) -> tuple[int, int, int, int, tzinfo | None, Trivia, str]:
        pass

class _ArrayItemGroup:
    __slots__ = ('comma', 'comment', 'indent', 'value')

    def __init__(self, value: Item | None=None, indent: Whitespace | None=None, comma: Whitespace | None=None, comment: Comment | None=None) -> None:
        self.value = value
        self.indent = indent
        self.comma = comma
        self.comment = comment

    def __iter__(self) -> Iterator[Item]:
        return (x for x in (self.indent, self.value, self.comma, self.comment) if x is not None)

    def __repr__(self) -> str:
        return repr(tuple(self))

    def is_whitespace(self) -> bool:
        pass

    def __bool__(self) -> bool:
        try:
            next(iter(self))
        except StopIteration:
            return False
        return True

class Array(Item, _CustomList):
    """
    An array literal
    """

    def __init__(self, value: list[Item], trivia: Trivia, multiline: bool=False) -> None:
        pass

    def _group_values(self, value: list[Item]) -> list[_ArrayItemGroup]:
        """Group the values into (indent, value, comma, comment) tuples"""
        pass

    def unwrap(self) -> list[Any]:
        pass

    @property
    def discriminant(self) -> int:
        pass

    @property
    def value(self) -> list[Item]:
        return self

    def _iter_items(self) -> Iterator[Item]:
        pass

    def multiline(self, multiline: bool) -> Array:
        """Change the array to display in multiline or not.

        :Example:

        >>> a = item([1, 2, 3])
        >>> print(a.as_string())
        [1, 2, 3]
        >>> print(a.multiline(True).as_string())
        [
            1,
            2,
            3,
        ]
        """
        pass

    def as_string(self) -> str:
        pass

    def _reindex(self) -> None:
        pass

    def add_line(self, *items: Any, indent: str='    ', comment: str | None=None, add_comma: bool=True, newline: bool=True) -> None:
        """Add multiple items in a line to control the format precisely.
        When add_comma is True, only accept actual values and
        ", " will be added between values automatically.

        :Example:

        >>> a = array()
        >>> a.add_line(1, 2, 3)
        >>> a.add_line(4, 5, 6)
        >>> a.add_line(indent="")
        >>> print(a.as_string())
        [
            1, 2, 3,
            4, 5, 6,
        ]
        """
        pass

    def clear(self) -> None:
        """Clear the array."""
        pass

    def __len__(self) -> int:
        return list.__len__(self)

    def item(self, index: int) -> Item:
        pass

    def __getitem__(self, key: int | slice) -> Any:
        return list.__getitem__(self, key)

    def __setitem__(self, key: int | slice, value: Any) -> None:
        it = item(value, _parent=self)
        list.__setitem__(self, key, it)
        if isinstance(key, slice):
            raise ValueError('slice assignment is not supported')
        if key < 0:
            key += len(self)
        self._value[self._index_map[key]].value = it

    def insert(self, pos: int, value: Any) -> None:
        pass

    def __delitem__(self, key: int | slice) -> None:
        length = len(self)
        list.__delitem__(self, key)
        if isinstance(key, slice):
            indices_to_remove = list(range(key.start or 0, key.stop or length, key.step or 1))
        else:
            indices_to_remove = [length + key if key < 0 else key]
        for i in sorted(indices_to_remove, reverse=True):
            try:
                idx = self._index_map[i]
            except KeyError as e:
                if not isinstance(key, slice):
                    raise IndexError('list index out of range') from e
            else:
                group_rm = self._value[idx]
                del self._value[idx]
                if idx == 0 and len(self._value) > 0 and (ind := self._value[idx].indent) and ('\n' not in ind.s):
                    self._value[idx].indent = None
                comma_in_indent = group_rm.indent is not None and ',' in group_rm.indent.s
                comma_in_comma = group_rm.comma is not None and ',' in group_rm.comma.s
                if comma_in_indent and comma_in_comma:
                    group = self._value[idx] if len(self._value) > idx else None
                    if group is not None:
                        if group.indent is None:
                            group.indent = Whitespace(',')
                        elif ',' not in group.indent.s:
                            try:
                                newline_index = group.indent.s.index('\n')
                                group.indent._s = group.indent.s[:newline_index + 1] + ',' + group.indent.s[newline_index + 1:]
                            except ValueError:
                                group.indent._s = ',' + group.indent.s
                elif not comma_in_indent and (not comma_in_comma):
                    for j in range(idx, len(self._value)):
                        group = self._value[j]
                        if group.indent is not None and ',' in group.indent.s:
                            group.indent._s = group.indent.s.replace(',', '', 1)
                            break
                if group_rm.indent is not None and '\n' in group_rm.indent.s:
                    group = self._value[idx] if len(self._value) > idx else None
                    if group is not None and (group.indent is None or '\n' not in group.indent.s):
                        group.indent = group_rm.indent
        if len(self._value) > 0:
            v = self._value[-1]
            if not v.is_whitespace():
                v.comma = None
        self._reindex()

    def _getstate(self, protocol: int=3) -> tuple[list[Item], Trivia, bool]:
        pass

class AbstractTable(Item, _CustomDict):
    """Common behaviour of both :class:`Table` and :class:`InlineTable`"""

    def __init__(self, value: container.Container, trivia: Trivia):
        pass

    def unwrap(self) -> dict[str, Any]:
        pass

    @property
    def value(self) -> container.Container:
        return self._value

    @overload
    def append(self: AT, key: None, value: Comment | Whitespace) -> AT:
        ...

    @overload
    def append(self: AT, key: Key | str, value: Any) -> AT:
        ...

    def append(self: AT, key: Key | str | None, value: Any) -> AT:
        pass

    @overload
    def add(self: AT, key: Comment | Whitespace) -> AT:
        ...

    @overload
    def add(self: AT, key: Key | str, value: Any=...) -> AT:
        ...

    def add(self: AT, key: Key | str | Comment | Whitespace, value: Any | None=None) -> AT:
        pass

    def remove(self: AT, key: Key | str) -> AT:
        pass

    def item(self, key: Key | str) -> Item | OutOfOrderTableProxy:
        pass

    def setdefault(self, key: Key | str, default: Any) -> Any:
        pass

    def __str__(self) -> str:
        return str(self.value)

    def copy(self: AT) -> AT:
        pass

    def __repr__(self) -> str:
        return repr(self.value)

    def __iter__(self) -> Iterator[str]:
        return iter(self._value)

    def __len__(self) -> int:
        return len(self._value)

    def __delitem__(self, key: Key | str) -> None:
        self.remove(key)

    def __getitem__(self, key: Key | str) -> Any:
        return self._value[key]

    def __setitem__(self, key: Key | str, value: Any) -> None:
        if not isinstance(value, Item):
            value = item(value, _parent=self)
        is_replace = key in self
        self._value[key] = value
        if key is not None:
            dict.__setitem__(self, key, value)
        if is_replace:
            return
        m = re.match('(?s)^[^ ]*([ ]+).*$', self._trivia.indent)
        if not m:
            return
        indent = m.group(1)
        if not isinstance(value, Whitespace):
            m = re.match('(?s)^([^ ]*)(.*)$', value.trivia.indent)
            if not m:
                value.trivia.indent = indent
            else:
                value.trivia.indent = m.group(1) + indent + m.group(2)

class Table(AbstractTable):
    """
    A table literal.
    """

    def __init__(self, value: container.Container, trivia: Trivia, is_aot_element: bool, is_super_table: bool | None=None, name: str | None=None, display_name: str | None=None) -> None:
        super().__init__(value, trivia)
        self.name = name
        self.display_name = display_name
        self._is_aot_element = is_aot_element
        self._is_super_table = is_super_table

    @property
    def discriminant(self) -> int:
        pass

    def __copy__(self) -> Table:
        return type(self)(self._value.copy(), self._trivia.copy(), self._is_aot_element, self._is_super_table, self.name, self.display_name)

    def append(self, key: Key | str | None, _item: Any) -> Table:
        """
        Appends a (key, item) to the table.
        """
        pass

    def raw_append(self, key: Key | str | None, _item: Any) -> Table:
        """Similar to :meth:`append` but does not copy indentation."""
        pass

    def is_aot_element(self) -> bool:
        """True if the table is the direct child of an AOT element."""
        pass

    def is_super_table(self) -> bool:
        """A super table is the intermediate parent of a nested table as in [a.b.c].
        If true, it won't appear in the TOML representation."""
        pass

    def as_string(self) -> str:
        pass

    def indent(self, indent: int) -> Table:
        """Indent the table with given number of spaces."""
        pass

    def invalidate_display_name(self) -> None:
        """Call ``invalidate_display_name`` on the contained tables"""
        pass

    def _getstate(self, protocol: int=3) -> tuple[container.Container, Trivia, bool, bool | None, str | None, str | None]:
        pass

class InlineTable(AbstractTable):
    """
    An inline table literal.
    """

    def __init__(self, value: container.Container, trivia: Trivia, new: bool=False) -> None:
        super().__init__(value, trivia)
        self._new = new

    @property
    def discriminant(self) -> int:
        pass

    def append(self, key: Key | str | None, _item: Any) -> InlineTable:
        """
        Appends a (key, item) to the table.
        """
        pass

    def as_string(self) -> str:
        pass

    def __setitem__(self, key: Key | str, value: Any) -> None:
        if hasattr(value, 'trivia') and value.trivia.comment:
            value.trivia.comment = ''
        super().__setitem__(key, value)

    def __copy__(self) -> InlineTable:
        return type(self)(self._value.copy(), self._trivia.copy(), self._new)

    def _getstate(self, protocol: int=3) -> tuple[container.Container, Trivia]:
        pass

class String(str, Item):
    """
    A string literal.
    """

    def __new__(cls, t: StringType, value: str, original: str, trivia: Trivia) -> String:
        return super().__new__(cls, value)

    def __init__(self, t: StringType, _: str, original: str, trivia: Trivia) -> None:
        super().__init__(trivia)
        self._t = t
        self._original = original

    def unwrap(self) -> str:
        pass

    @property
    def discriminant(self) -> int:
        pass

    @property
    def value(self) -> str:
        return self

    def as_string(self) -> str:
        pass

    @property
    def type(self) -> StringType:
        pass

    def __add__(self, other: str) -> String:
        result = super().__add__(other)
        original = self._original + getattr(other, '_original', other)
        return self._new(result, original)

    def _new(self, result: str, original: str) -> String:
        pass

    def _getstate(self, protocol: int=3) -> tuple[StringType, str, str, Trivia]:
        pass

    @classmethod
    def from_raw(cls, value: str, type_: StringType=StringType.SLB, escape: bool=True) -> String:
        pass

class AoT(Item, _CustomList):
    """
    An array of table literal
    """

    def __init__(self, body: list[Table], name: str | None=None, parsed: bool=False) -> None:
        pass

    def unwrap(self) -> list[dict[str, Any]]:
        pass

    @property
    def body(self) -> list[Table]:
        pass

    @property
    def discriminant(self) -> int:
        pass

    @property
    def value(self) -> list[dict[str, Any]]:
        return [v.value for v in self._body]

    def __len__(self) -> int:
        return len(self._body)

    @overload
    def __getitem__(self, key: slice) -> list[Table]:
        ...

    @overload
    def __getitem__(self, key: int) -> Table:
        ...

    def __getitem__(self, key: int | slice) -> Table | list[Table]:
        return self._body[key]

    def __setitem__(self, key: slice | int, value: Any) -> None:
        self._body[key] = item(value, _parent=self)

    def __delitem__(self, key: slice | int) -> None:
        del self._body[key]
        list.__delitem__(self, key)

    def insert(self, index: int, value: dict[str, Any]) -> None:
        pass

    def invalidate_display_name(self) -> None:
        """Call ``invalidate_display_name`` on the contained tables"""
        pass

    def as_string(self) -> str:
        pass

    def __repr__(self) -> str:
        return f'<AoT {self.value}>'

    def _getstate(self, protocol: int=3) -> tuple[list[Table], str | None, bool]:
        pass

class Null(Item):
    """
    A null item.
    """

    def __init__(self) -> None:
        super().__init__(Trivia(trail=''))

    def unwrap(self) -> None:
        pass

    @property
    def discriminant(self) -> int:
        pass

    @property
    def value(self) -> None:
        return None

    def as_string(self) -> str:
        pass

    def _getstate(self, protocol: int=3) -> tuple[()]:
        pass