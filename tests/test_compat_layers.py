"""Channel из разных слоёв Telegram и незнакомый конструктор (07.12.2026)."""
import struct
import time
from datetime import datetime, timezone

import pytest
from telethon.errors import TypeNotFoundError
from telethon.extensions import BinaryReader
from telethon.tl import types

from telegram_mcp import compat_layers

compat_layers.install()
compat_layers.install_tolerant_reader()


def _channel_bytes(constructor):
    ch = types.Channel(id=4485570884, title="ux help", photo=types.ChatPhotoEmpty(),
                       date=datetime(2026, 12, 7, tzinfo=timezone.utc), megagroup=True, forum=True,
                       access_hash=123)
    raw = bytes(ch)
    return struct.pack("<I", constructor) + raw[4:]


@pytest.mark.parametrize("constructor", [types.Channel.CONSTRUCTOR_ID, 0xD49F34C6, 0x1C32B11C])
def test_known_channel_layers(constructor):
    obj = BinaryReader(_channel_bytes(constructor)).tgread_object()
    assert isinstance(obj, types.Channel) and obj.title == "ux help" and obj.forum


def test_unknown_constructor_read_as_channel_when_it_fits():
    obj = BinaryReader(_channel_bytes(0xDEADBEEF)).tgread_object()
    assert isinstance(obj, types.Channel) and obj.id == 4485570884


def test_unknown_constructor_still_fails_on_garbage():
    with pytest.raises(TypeNotFoundError):
        BinaryReader(struct.pack("<I", 0xDEADBEEF) + b"\x00" * 8).tgread_object()


def _nested_unknown(depth):
    """Unknown constructor whose Channel body carries, as photo, another unknown one — depth deep.

    09.12.2026: nested fallback reads re-entered the fallback, so each level was parsed three
    times over (3**depth); two live servers spun at 100% CPU and stopped answering.
    """
    ch = types.Channel(id=1, title="x", photo=types.ChatPhotoEmpty(),
                       date=datetime(2026, 12, 7, tzinfo=timezone.utc))
    raw, empty = bytes(ch), bytes(types.ChatPhotoEmpty())
    i = raw.index(empty)
    blob = empty
    for _ in range(depth):
        blob = struct.pack("<I", 0xDEADBEEF) + raw[4:i] + blob + raw[i + len(empty):]
    return blob


def test_nested_unknown_constructors_fail_fast():
    started = time.monotonic()
    with pytest.raises(TypeNotFoundError):
        BinaryReader(_nested_unknown(12)).tgread_object()
    assert time.monotonic() - started < 1.0
