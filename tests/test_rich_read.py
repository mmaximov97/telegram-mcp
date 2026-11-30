"""Reading rich messages: body in msg.rich_message, msg.message empty."""

from datetime import datetime, timezone
from types import SimpleNamespace

from telethon.tl import types as t

from telegram_mcp.rich_text import message_text, rich_message_to_text
from telegram_mcp.tools import messages


def _cell(text, header=False):
    return t.PageTableCell(text=t.TextPlain(text), header=header)


def _rich():
    return t.RichMessage(
        blocks=[
            t.PageBlockParagraph(text=t.TextPlain("Спринт 1 (30.11–13.12)")),
            t.PageBlockParagraph(text=t.TextEmpty()),
            t.PageBlockParagraph(text=t.TextBold(t.TextPlain("Блокеры"))),
            t.PageBlockTable(
                title=t.TextEmpty(),
                rows=[
                    t.PageTableRow(cells=[_cell("#", True), _cell("Задача", True)]),
                    t.PageTableRow(cells=[_cell("1"), _cell("MD-48 a|b")]),
                ],
            ),
            t.PageBlockList(items=[t.PageListItemText(text=t.TextConcat([
                t.TextPlain("см. "), t.TextUrl(t.TextPlain("доску"), url="https://board", webpage_id=0),
            ]))]),
        ],
        photos=[],
        documents=[],
    )


def _msg(**kw):
    base = dict(
        id=12367, date=datetime(2026, 11, 27, tzinfo=timezone.utc), message="", rich_message=None,
        media=None, sender=None, sender_id=1, from_id=None, out=False, reply_to=None, fwd_from=None,
        grouped_id=None, edit_date=None, via_bot_id=None, pinned=False, reply_markup=None, action=None,
        reactions=None, views=None, forwards=None, replies=None, ttl_period=None, entities=[],
    )
    base.update(kw)
    return SimpleNamespace(**base)


def test_renders_paragraphs_bold_table_and_list():
    text = rich_message_to_text(_rich())
    assert text.splitlines() == [
        "Спринт 1 (30.11–13.12)",
        "",
        "**Блокеры**",
        "",
        "| # | Задача |",
        "|---|---|",
        "| 1 | MD-48 a\\|b |",
        "",
        "- см. [доску](https://board)",
    ]


def test_message_text_prefers_plain_body():
    assert message_text(_msg(message="hi", rich_message=_rich())) == "hi"
    assert message_text(_msg()) == ""
    assert "MD-48" in message_text(_msg(rich_message=_rich()))


def test_message_line_is_not_empty_for_rich_message():
    line = messages.format_message_line(_msg(rich_message=_rich()))
    assert "[empty]" not in line
    assert "MD-48" in line
