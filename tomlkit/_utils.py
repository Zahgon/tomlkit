from __future__ import annotations
import re
from collections.abc import Collection
from collections.abc import Mapping
from datetime import date
from datetime import datetime
from datetime import time
from datetime import timedelta
from datetime import timezone
from typing import Any
from tomlkit._compat import decode
RFC_3339_LOOSE = re.compile('^(?P<date>(?P<year>\\d{4})-(?P<month>\\d{2})-(?P<day>\\d{2}))?((?P<sep>[Tt ])?(?P<time>(?P<hour>\\d{2}):(?P<minute>\\d{2})(:(?P<second>\\d{2})(\\.(?P<fraction>[0-9]+))?)?)(?P<tz>([Zz])|([\\+\\-]([01][0-9]|2[0-3]):([0-5][0-9])))?)?$')
RFC_3339_DATETIME = re.compile('^(?P<year>\\d{4})-(?P<month>0[1-9]|1[012])-(?P<day>0[1-9]|[12][0-9]|3[01])[Tt ](?P<hour>[01][0-9]|2[0-3]):(?P<minute>[0-5][0-9])(:(?P<second>[0-5][0-9]|60)(\\.(?P<fraction>[0-9]+))?)?(?P<tz>([Zz])|([\\+\\-]([01][0-9]|2[0-3]):([0-5][0-9])))?$')
RFC_3339_DATE = re.compile('^([0-9]+)-(0[1-9]|1[012])-(0[1-9]|[12][0-9]|3[01])$')
RFC_3339_TIME = re.compile('^(?P<hour>[01][0-9]|2[0-3]):(?P<minute>[0-5][0-9])(:(?P<second>[0-5][0-9]|60)(\\.(?P<fraction>[0-9]+))?)?$')
_utc = timezone(timedelta(), 'UTC')

def parse_rfc3339(string: str) -> datetime | date | time:
    pass
CONTROL_CHARS = frozenset((chr(c) for c in range(32))) | {chr(127)}
_escaped = {'b': '\x08', 't': '\t', 'n': '\n', 'f': '\x0c', 'r': '\r', 'e': '\x1b', '"': '"', '\\': '\\'}
_compact_escapes = {**{v: f'\\{k}' for k, v in _escaped.items()}, '"""': '""\\"'}
_basic_escapes = CONTROL_CHARS | {'"', '\\'}

def _unicode_escape(seq: str) -> str:
    pass

def escape_string(s: str, escape_sequences: Collection[str]=_basic_escapes) -> str:
    pass

def merge_dicts(d1: dict[str, Any], d2: dict[str, Any]) -> None:
    pass