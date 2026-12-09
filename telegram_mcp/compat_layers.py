"""Read Channel objects in older layer shapes alongside Telethon's own.

07.12.2026: Telethon 1.46 (channel#7ad15240) — and Telegram still sends one session the
1.45 shape channel#d49f34c6 too, so it is registered below the same way (_Layer229Channel,
from_reader verbatim from Telethon 1.45, building the 1.46 Channel).


Telegram has been answering one session in both layers: some replies carry
channel#1c32b11c (Telethon 1.44, layer 227), others channel#d49f34c6 (1.45,
layer 229). No single Telethon release parses both, so on 1.45 we register the
old constructor too. Its from_reader is 1.44's verbatim; it builds the 1.45
Channel, whose __init__ accepts every 1.44 field (the new ones default to None).
Remove once Telegram stops sending the old shape.
"""
import logging

from telethon.errors import TypeNotFoundError
from telethon.extensions import BinaryReader
from telethon.tl import alltlobjects, types

log = logging.getLogger(__name__)


class _Layer227Channel(types.Channel):
    CONSTRUCTOR_ID = 0x1C32B11C

    @classmethod
    def from_reader(cls, reader):
        flags = reader.read_int()

        _creator = bool(flags & 1)
        _left = bool(flags & 4)
        _broadcast = bool(flags & 32)
        _verified = bool(flags & 128)
        _megagroup = bool(flags & 256)
        _restricted = bool(flags & 512)
        _signatures = bool(flags & 2048)
        _min = bool(flags & 4096)
        _scam = bool(flags & 524288)
        _has_link = bool(flags & 1048576)
        _has_geo = bool(flags & 2097152)
        _slowmode_enabled = bool(flags & 4194304)
        _call_active = bool(flags & 8388608)
        _call_not_empty = bool(flags & 16777216)
        _fake = bool(flags & 33554432)
        _gigagroup = bool(flags & 67108864)
        _noforwards = bool(flags & 134217728)
        _join_to_send = bool(flags & 268435456)
        _join_request = bool(flags & 536870912)
        _forum = bool(flags & 1073741824)
        flags2 = reader.read_int()

        _stories_hidden = bool(flags2 & 2)
        _stories_hidden_min = bool(flags2 & 4)
        _stories_unavailable = bool(flags2 & 8)
        _signature_profiles = bool(flags2 & 4096)
        _autotranslation = bool(flags2 & 32768)
        _broadcast_messages_allowed = bool(flags2 & 65536)
        _monoforum = bool(flags2 & 131072)
        _forum_tabs = bool(flags2 & 524288)
        _id = reader.read_long()
        if flags & 8192:
            _access_hash = reader.read_long()
        else:
            _access_hash = None
        _title = reader.tgread_string()
        if flags & 64:
            _username = reader.tgread_string()
        else:
            _username = None
        _photo = reader.tgread_object()
        _date = reader.tgread_date()
        if flags & 512:
            reader.read_int()
            _restriction_reason = []
            for _ in range(reader.read_int()):
                _x = reader.tgread_object()
                _restriction_reason.append(_x)

        else:
            _restriction_reason = None
        if flags & 16384:
            _admin_rights = reader.tgread_object()
        else:
            _admin_rights = None
        if flags & 32768:
            _banned_rights = reader.tgread_object()
        else:
            _banned_rights = None
        if flags & 262144:
            _default_banned_rights = reader.tgread_object()
        else:
            _default_banned_rights = None
        if flags & 131072:
            _participants_count = reader.read_int()
        else:
            _participants_count = None
        if flags2 & 1:
            reader.read_int()
            _usernames = []
            for _ in range(reader.read_int()):
                _x = reader.tgread_object()
                _usernames.append(_x)

        else:
            _usernames = None
        if flags2 & 16:
            _stories_max_id = reader.tgread_object()
        else:
            _stories_max_id = None
        if flags2 & 128:
            _color = reader.tgread_object()
        else:
            _color = None
        if flags2 & 256:
            _profile_color = reader.tgread_object()
        else:
            _profile_color = None
        if flags2 & 512:
            _emoji_status = reader.tgread_object()
        else:
            _emoji_status = None
        if flags2 & 1024:
            _level = reader.read_int()
        else:
            _level = None
        if flags2 & 2048:
            _subscription_until_date = reader.tgread_date()
        else:
            _subscription_until_date = None
        if flags2 & 8192:
            _bot_verification_icon = reader.read_long()
        else:
            _bot_verification_icon = None
        if flags2 & 16384:
            _send_paid_messages_stars = reader.read_long()
        else:
            _send_paid_messages_stars = None
        if flags2 & 262144:
            _linked_monoforum_id = reader.read_long()
        else:
            _linked_monoforum_id = None
        return types.Channel(id=_id, title=_title, photo=_photo, date=_date, creator=_creator, left=_left, broadcast=_broadcast, verified=_verified, megagroup=_megagroup, restricted=_restricted, signatures=_signatures, min=_min, scam=_scam, has_link=_has_link, has_geo=_has_geo, slowmode_enabled=_slowmode_enabled, call_active=_call_active, call_not_empty=_call_not_empty, fake=_fake, gigagroup=_gigagroup, noforwards=_noforwards, join_to_send=_join_to_send, join_request=_join_request, forum=_forum, stories_hidden=_stories_hidden, stories_hidden_min=_stories_hidden_min, stories_unavailable=_stories_unavailable, signature_profiles=_signature_profiles, autotranslation=_autotranslation, broadcast_messages_allowed=_broadcast_messages_allowed, monoforum=_monoforum, forum_tabs=_forum_tabs, access_hash=_access_hash, username=_username, restriction_reason=_restriction_reason, admin_rights=_admin_rights, banned_rights=_banned_rights, default_banned_rights=_default_banned_rights, participants_count=_participants_count, usernames=_usernames, stories_max_id=_stories_max_id, color=_color, profile_color=_profile_color, emoji_status=_emoji_status, level=_level, subscription_until_date=_subscription_until_date, bot_verification_icon=_bot_verification_icon, send_paid_messages_stars=_send_paid_messages_stars, linked_monoforum_id=_linked_monoforum_id)


class _Layer229Channel(types.Channel):
    CONSTRUCTOR_ID = 0xD49F34C6

    @classmethod
    def from_reader(cls, reader):
        flags = reader.read_int()

        _creator = bool(flags & 1)
        _left = bool(flags & 4)
        _broadcast = bool(flags & 32)
        _verified = bool(flags & 128)
        _megagroup = bool(flags & 256)
        _restricted = bool(flags & 512)
        _signatures = bool(flags & 2048)
        _min = bool(flags & 4096)
        _scam = bool(flags & 524288)
        _has_link = bool(flags & 1048576)
        _has_geo = bool(flags & 2097152)
        _slowmode_enabled = bool(flags & 4194304)
        _call_active = bool(flags & 8388608)
        _call_not_empty = bool(flags & 16777216)
        _fake = bool(flags & 33554432)
        _gigagroup = bool(flags & 67108864)
        _noforwards = bool(flags & 134217728)
        _join_to_send = bool(flags & 268435456)
        _join_request = bool(flags & 536870912)
        _forum = bool(flags & 1073741824)
        flags2 = reader.read_int()

        _stories_hidden = bool(flags2 & 2)
        _stories_hidden_min = bool(flags2 & 4)
        _stories_unavailable = bool(flags2 & 8)
        _signature_profiles = bool(flags2 & 4096)
        _autotranslation = bool(flags2 & 32768)
        _broadcast_messages_allowed = bool(flags2 & 65536)
        _monoforum = bool(flags2 & 131072)
        _forum_tabs = bool(flags2 & 524288)
        _id = reader.read_long()
        if flags & 8192:
            _access_hash = reader.read_long()
        else:
            _access_hash = None
        _title = reader.tgread_string()
        if flags & 64:
            _username = reader.tgread_string()
        else:
            _username = None
        _photo = reader.tgread_object()
        _date = reader.tgread_date()
        if flags & 512:
            reader.read_int()
            _restriction_reason = []
            for _ in range(reader.read_int()):
                _x = reader.tgread_object()
                _restriction_reason.append(_x)

        else:
            _restriction_reason = None
        if flags & 16384:
            _admin_rights = reader.tgread_object()
        else:
            _admin_rights = None
        if flags & 32768:
            _banned_rights = reader.tgread_object()
        else:
            _banned_rights = None
        if flags & 262144:
            _default_banned_rights = reader.tgread_object()
        else:
            _default_banned_rights = None
        if flags & 131072:
            _participants_count = reader.read_int()
        else:
            _participants_count = None
        if flags2 & 1:
            reader.read_int()
            _usernames = []
            for _ in range(reader.read_int()):
                _x = reader.tgread_object()
                _usernames.append(_x)

        else:
            _usernames = None
        if flags2 & 16:
            _stories_max_id = reader.tgread_object()
        else:
            _stories_max_id = None
        if flags2 & 128:
            _color = reader.tgread_object()
        else:
            _color = None
        if flags2 & 256:
            _profile_color = reader.tgread_object()
        else:
            _profile_color = None
        if flags2 & 512:
            _emoji_status = reader.tgread_object()
        else:
            _emoji_status = None
        if flags2 & 1024:
            _level = reader.read_int()
        else:
            _level = None
        if flags2 & 2048:
            _subscription_until_date = reader.tgread_date()
        else:
            _subscription_until_date = None
        if flags2 & 8192:
            _bot_verification_icon = reader.read_long()
        else:
            _bot_verification_icon = None
        if flags2 & 16384:
            _send_paid_messages_stars = reader.read_long()
        else:
            _send_paid_messages_stars = None
        if flags2 & 262144:
            _linked_monoforum_id = reader.read_long()
        else:
            _linked_monoforum_id = None
        if flags2 & 1048576:
            _linked_community_id = reader.read_long()
        else:
            _linked_community_id = None
        return types.Channel(id=_id, title=_title, photo=_photo, date=_date, creator=_creator, left=_left, broadcast=_broadcast, verified=_verified, megagroup=_megagroup, restricted=_restricted, signatures=_signatures, min=_min, scam=_scam, has_link=_has_link, has_geo=_has_geo, slowmode_enabled=_slowmode_enabled, call_active=_call_active, call_not_empty=_call_not_empty, fake=_fake, gigagroup=_gigagroup, noforwards=_noforwards, join_to_send=_join_to_send, join_request=_join_request, forum=_forum, stories_hidden=_stories_hidden, stories_hidden_min=_stories_hidden_min, stories_unavailable=_stories_unavailable, signature_profiles=_signature_profiles, autotranslation=_autotranslation, broadcast_messages_allowed=_broadcast_messages_allowed, monoforum=_monoforum, forum_tabs=_forum_tabs, access_hash=_access_hash, username=_username, restriction_reason=_restriction_reason, admin_rights=_admin_rights, banned_rights=_banned_rights, default_banned_rights=_default_banned_rights, participants_count=_participants_count, usernames=_usernames, stories_max_id=_stories_max_id, color=_color, profile_color=_profile_color, emoji_status=_emoji_status, level=_level, subscription_until_date=_subscription_until_date, bot_verification_icon=_bot_verification_icon, send_paid_messages_stars=_send_paid_messages_stars, linked_monoforum_id=_linked_monoforum_id, linked_community_id=_linked_community_id)


def install():
    alltlobjects.tlobjects.setdefault(_Layer227Channel.CONSTRUCTOR_ID, _Layer227Channel)
    alltlobjects.tlobjects.setdefault(_Layer229Channel.CONSTRUCTOR_ID, _Layer229Channel)


# Запасной путь для следующего нового вида группы (07.12.2026): Telegram меняет channel#… чаще,
# чем выходит Telethon, и одна незнакомая группа в ответе роняет весь вызов. Тип объекта в TL не
# несёт длины, поэтому «перепрыгнуть» его нельзя; вместо этого незнакомый конструктор пробуем
# прочитать каждой известной версией Channel и принимаем результат, только если он похож на
# группу. Иначе — прежняя ошибка TypeNotFoundError.
_CHANNEL_READERS = (types.Channel, _Layer229Channel, _Layer227Channel)
_original_tgread_object = BinaryReader.tgread_object


def _looks_like_channel(obj):
    return (
        isinstance(obj, types.Channel)
        and isinstance(obj.id, int) and obj.id > 0
        and isinstance(obj.title, str)
        and isinstance(obj.photo, (types.ChatPhoto, types.ChatPhotoEmpty))
    )


def _tolerant_tgread_object(self):
    # 09.12.2026: inside a fallback attempt nested reads must not fall back again, or each
    # nesting level is re-read by every reader (3**depth) and the event loop spins forever.
    if getattr(self, "_compat_in_fallback", False):
        return _original_tgread_object(self)
    start = self.tell_position()
    try:
        return _original_tgread_object(self)
    except TypeNotFoundError as exc:
        for reader_cls in _CHANNEL_READERS:
            self.set_position(start + 4)
            self._compat_in_fallback = True
            try:
                obj = reader_cls.from_reader(self)
            except Exception:
                continue
            finally:
                self._compat_in_fallback = False
            if _looks_like_channel(obj):
                log.warning("unknown TL constructor 0x%08x read as %s", exc.invalid_constructor_id, reader_cls.__name__)
                return obj
        self.set_position(start)
        raise


def install_tolerant_reader():
    if BinaryReader.tgread_object is not _tolerant_tgread_object:
        BinaryReader.tgread_object = _tolerant_tgread_object
