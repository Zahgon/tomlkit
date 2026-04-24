from __future__ import annotations
import copy
import math
from collections.abc import Iterator
from typing import TYPE_CHECKING
from typing import Any
if TYPE_CHECKING:
    from typing import Self
from tomlkit._compat import decode
from tomlkit._types import _CustomDict
from tomlkit._utils import merge_dicts
from tomlkit.exceptions import KeyAlreadyPresent
from tomlkit.exceptions import NonExistentKey
from tomlkit.exceptions import TOMLKitError
from tomlkit.items import AoT
from tomlkit.items import Comment
from tomlkit.items import Item
from tomlkit.items import Key
from tomlkit.items import Null
from tomlkit.items import SingleKey
from tomlkit.items import Table
from tomlkit.items import Trivia
from tomlkit.items import Whitespace
from tomlkit.items import item as _item
_NOT_SET = object()

class Container(_CustomDict):
    """
    A container for items within a TOMLDocument.

    This class implements the `dict` interface with copy/deepcopy protocol.
    """

    def __init__(self, parsed: bool=False) -> None:
        self._map: dict[Key, int | tuple[int, ...]] = {}
        self._body: list[tuple[Key | None, Item]] = []
        self._parsed = parsed
        self._table_keys: list[Key] = []

    @property
    def body(self) -> list[tuple[Key | None, Item]]:
        pass

    def unwrap(self) -> dict[str, Any]:
        """Returns as pure python object (ppo)"""
        pass

    @property
    def value(self) -> dict[str, Any]:
        """The wrapped dict value"""
        d: dict[str, Any] = {}
        for k, v in self._body:
            if k is None:
                continue
            key_str = k.key
            val: Any = v.value
            if isinstance(val, Container):
                val = val.value
            if key_str in d:
                merge_dicts(d[key_str], val)
            else:
                d[key_str] = val
        return d

    def parsing(self, parsing: bool) -> None:
        pass

    def add(self, key: Key | Item | str, item: Any=None) -> Container:
        """
        Adds an item to the current Container.

        :Example:

        >>> # add a key-value pair
        >>> doc.add('key', 'value')
        >>> # add a comment or whitespace or newline
        >>> doc.add(comment('# comment'))
        """
        pass

    def _handle_dotted_key(self, key: Key, value: Item) -> None:
        pass

    def _get_last_index_before_table(self) -> int:
        pass

    def _validate_out_of_order_table(self, key: Key | None=None) -> None:
        pass

    def append(self, key: Key | str | None, item: Any, validate: bool=True) -> Container:
        """Similar to :meth:`add` but both key and value must be given."""
        pass

    def _validate_table_candidate(self, current: Table, candidate: Table) -> None:
        pass

    def _raw_append(self, key: Key | None, item: Item) -> None:
        pass

    def _remove_at(self, idx: int) -> None:
        pass

    def remove(self, key: Key | str) -> Container:
        """Remove a key from the container."""
        pass

    def _insert_after(self, key: Key | str, other_key: Key | str, item: Any) -> Container:
        pass

    def _insert_at(self, idx: int, key: Key | str, item: Any) -> Container:
        pass

    def item(self, key: Key | str) -> Item | OutOfOrderTableProxy:
        """Get an item for the given key."""
        pass

    def last_item(self) -> Item | None:
        """Get the last item."""
        pass

    def as_string(self) -> str:
        """Render as TOML string."""
        pass

    def _render_table(self, key: Key, table: Table, prefix: str | None=None) -> str:
        pass

    def _render_aot(self, key: Key, aot: AoT, prefix: str | None=None) -> str:
        pass

    def _render_aot_table(self, table: Table, prefix: str | None=None) -> str:
        pass

    def _render_simple_item(self, key: Key | None, item: Item, prefix: str | None=None) -> str:
        pass

    def __len__(self) -> int:
        return dict.__len__(self)

    def __iter__(self) -> Iterator[str]:
        return iter(dict.keys(self))

    def __getitem__(self, key: Key | str) -> Any:
        item = self.item(key)
        if isinstance(item, Item) and item.is_boolean():
            return item.value
        return item

    def __setitem__(self, key: Key | str, value: Any) -> None:
        if key in self:
            old_key = next(filter(lambda k: k == key, self._map))
            self._replace(old_key, key, value)
        else:
            self.append(key, value)

    def __delitem__(self, key: Key | str) -> None:
        self.remove(key)

    def setdefault(self, key: Key | str, default: Any=None) -> Any:
        pass

    def _replace(self, key: Key | str, new_key: Key | str, value: Item) -> None:
        pass

    def _replace_at(self, idx: int | tuple[int, ...], new_key: Key | str, value: Item) -> None:
        pass

    def __str__(self) -> str:
        return str(self.value)

    def __repr__(self) -> str:
        return repr(self.value)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, dict):
            return NotImplemented
        return bool(_equal_with_nan(self.value, other))

    def _getstate(self, protocol: int) -> tuple[bool]:
        pass

    def __reduce__(self) -> tuple[type, tuple[bool], tuple[Any, ...]]:
        return self.__reduce_ex__(2)

    def __reduce_ex__(self, protocol: int) -> tuple[type, tuple[bool], tuple[Any, ...]]:
        return (self.__class__, self._getstate(protocol), (self._map, self._body, self._parsed, self._table_keys))

    def __setstate__(self, state: tuple[Any, ...]) -> None:
        self._map = state[0]
        self._body = state[1]
        self._parsed = state[2]
        self._table_keys = state[3]
        for key, item in self._body:
            if key is not None:
                dict.__setitem__(self, key.key, item.value)

    def copy(self) -> Self:
        pass

    def __copy__(self) -> Self:
        c = self.__class__(self._parsed)
        for k, v in dict.items(self):
            dict.__setitem__(c, k, v)
        c._body += self.body
        c._map.update(self._map)
        return c

    def _previous_item_with_index(self, idx: int | None=None, ignore: tuple[type, ...]=(Null,)) -> tuple[int, Item] | None:
        """Find the immediate previous item before index ``idx``"""
        pass

    def _previous_item(self, idx: int | None=None, ignore: tuple[type, ...]=(Null,)) -> Item | None:
        """Find the immediate previous item before index ``idx``.
        If ``idx`` is not given, the last item is returned.
        """
        pass

class OutOfOrderTableProxy(_CustomDict):

    @staticmethod
    def validate(container: Container, indices: tuple[int, ...]) -> None:
        """Validate out of order tables in the given container"""
        pass

    def __init__(self, container: Container, indices: tuple[int, ...]) -> None:
        pass

    def unwrap(self) -> dict[str, Any]:
        pass

    @property
    def value(self) -> dict[str, Any]:
        return self._internal_container.value

    def __getitem__(self, key: Key | str) -> Any:
        if key not in self._internal_container:
            raise NonExistentKey(key)
        return self._internal_container[key]

    def __setitem__(self, key: Key | str, value: Any) -> None:
        from .items import item as _item_fn

        def _is_table_or_aot(it: Any) -> bool:
            pass
        _key: Key = key if isinstance(key, Key) else SingleKey(key)
        if _key in self._tables_map:
            map_indices = self._tables_map[_key]
            while len(map_indices) > 1:
                table = self._tables[map_indices.pop()]
                self._remove_table(table)
            old_value = self._tables[map_indices[0]][key]
            if _is_table_or_aot(old_value) and (not _is_table_or_aot(value)):
                del self._tables[map_indices[0]][key]
                del self._tables_map[_key]
                self[key] = value
                return
            self._tables[map_indices[0]][key] = value
        elif self._tables:
            if not _is_table_or_aot(value):
                for table in self._tables:
                    if any((not _is_table_or_aot(v) for _, v in table.items())):
                        table[key] = value
                        break
                else:
                    self._tables[0][key] = value
            else:
                self._tables[0][key] = value
        else:
            self._container[key] = value
        self._internal_container[key] = value
        if key is not None:
            dict.__setitem__(self, key, value)

    def _remove_table(self, table: Table) -> None:
        """Remove table from the parent container"""
        pass

    def __delitem__(self, key: Key | str) -> None:
        _key: Key = key if isinstance(key, Key) else SingleKey(key)
        if _key not in self._tables_map:
            raise NonExistentKey(key)
        for i in reversed(self._tables_map[_key]):
            table = self._tables[i]
            del table[key]
            if not table and len(self._tables) > 1:
                self._remove_table(table)
        del self._tables_map[_key]
        del self._internal_container[key]
        if key is not None:
            dict.__delitem__(self, key)

    def __iter__(self) -> Iterator[str]:
        return iter(dict.keys(self))

    def __len__(self) -> int:
        return dict.__len__(self)

    def setdefault(self, key: Key | str, default: Any=None) -> Any:
        pass

def ends_with_whitespace(it: Any) -> bool:
    """Returns ``True`` if the given item ``it`` is a ``Table`` or ``AoT`` object
    ending with a ``Whitespace``.
    """
    pass

def _equal_with_nan(left: Any, right: Any) -> bool:
    pass