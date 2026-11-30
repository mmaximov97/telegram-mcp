"""Plain-text (Markdown-ish) rendering of Telegram rich messages.

Newer clients can send a message whose body lives in ``message.rich_message``
(RichMessage: Instant-View-style PageBlocks — paragraphs, headings, lists,
tables) while ``message.message`` stays empty. Without this, tools showed such
messages as "[empty]". ``message_text(msg)`` returns the plain text if present,
otherwise the rendered rich body.
"""
from __future__ import annotations

from typing import Any, Iterable

_INLINE_WRAP = {
    "TextBold": "**",
    "TextItalic": "_",
    "TextStrike": "~~",
    "TextFixed": "`",
}


def rich_text(t: Any) -> str:
    """Render a RichText tree (TextPlain, TextBold, TextConcat, …) to a string."""
    if t is None:
        return ""
    if isinstance(t, str):
        return t
    name = type(t).__name__
    if name == "TextEmpty":
        return ""
    if name == "TextConcat":
        return "".join(rich_text(x) for x in (t.texts or []))
    if name == "TextCustomEmoji":
        return getattr(t, "alt", "") or ""
    if name == "TextImage":
        return "[image]"
    if name == "TextMath":
        return f"${getattr(t, 'source', '')}$"
    inner = rich_text(getattr(t, "text", None))
    if name in _INLINE_WRAP and inner.strip():
        w = _INLINE_WRAP[name]
        return f"{w}{inner}{w}"
    if name == "TextUrl":
        url = getattr(t, "url", "") or ""
        return f"[{inner}]({url})" if url and url != inner else inner
    return inner


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def _table(block: Any) -> list[str]:
    rows = []
    header_done = False
    out: list[str] = []
    title = rich_text(getattr(block, "title", None)).strip()
    if title:
        out.append(f"**{title}**")
    for row in getattr(block, "rows", None) or []:
        cells = getattr(row, "cells", None) or []
        rendered: list[str] = []
        for c in cells:
            rendered.append(_cell(rich_text(getattr(c, "text", None))))
            rendered.extend([""] * ((getattr(c, "colspan", None) or 1) - 1))
        rows.append((rendered, all(getattr(c, "header", False) for c in cells) and cells))
    if not rows:
        return out
    width = max(len(r) for r, _ in rows)
    for i, (r, is_header) in enumerate(rows):
        r = r + [""] * (width - len(r))
        out.append("| " + " | ".join(r) + " |")
        if not header_done and (is_header or i == 0):
            out.append("|" + "---|" * width)
            header_done = True
    return out


def _caption(block: Any) -> str:
    cap = getattr(block, "caption", None)
    if cap is None:
        return ""
    if type(cap).__name__ == "PageCaption":
        return rich_text(cap.text).strip()
    return rich_text(cap).strip()


def _items(items: Iterable[Any], ordered: bool, start: int) -> list[str]:
    out: list[str] = []
    for i, item in enumerate(items or []):
        if ordered:
            num = getattr(item, "num", None) or f"{start + i}."
            marker = num if str(num).endswith((".", ")")) else f"{num}."
        else:
            marker = "-"
        if getattr(item, "checkbox", False):
            marker += " [x]" if getattr(item, "checked", False) else " [ ]"
        if getattr(item, "blocks", None) is not None:
            body = render_blocks(item.blocks).splitlines() or [""]
        else:
            body = [rich_text(getattr(item, "text", None))]
        out.append(f"{marker} {body[0]}")
        out.extend("  " + line for line in body[1:])
    return out


def _block(b: Any) -> list[str]:
    name = type(b).__name__
    if name in ("PageBlockTitle", "PageBlockHeading1", "PageBlockHeader"):
        return [f"# {rich_text(b.text)}"]
    if name in ("PageBlockSubtitle", "PageBlockHeading2", "PageBlockSubheader"):
        return [f"## {rich_text(b.text)}"]
    if name.startswith("PageBlockHeading"):
        level = int(name[-1]) if name[-1].isdigit() else 3
        return [f"{'#' * level} {rich_text(b.text)}"]
    if name in ("PageBlockParagraph", "PageBlockKicker", "PageBlockFooter", "PageBlockThinking"):
        return [rich_text(b.text)]
    if name == "PageBlockPreformatted":
        return [f"```{getattr(b, 'language', '') or ''}", rich_text(b.text), "```"]
    if name == "PageBlockMath":
        return [f"$${getattr(b, 'source', '')}$$"]
    if name == "PageBlockDivider":
        return ["---"]
    if name == "PageBlockTable":
        return _table(b)
    if name == "PageBlockList":
        return _items(b.items, ordered=False, start=1)
    if name == "PageBlockOrderedList":
        return _items(b.items, ordered=True, start=getattr(b, "start", None) or 1)
    if name in ("PageBlockBlockquote", "PageBlockPullquote"):
        lines = ["> " + line for line in rich_text(b.text).splitlines() or [""]]
        cap = _caption(b)
        return lines + ([f"> — {cap}"] if cap else [])
    if name == "PageBlockBlockquoteBlocks":
        lines = ["> " + line for line in render_blocks(b.blocks).splitlines()]
        cap = _caption(b)
        return lines + ([f"> — {cap}"] if cap else [])
    if name == "PageBlockDetails":
        return [f"▸ {rich_text(b.title)}", *("  " + l for l in render_blocks(b.blocks).splitlines())]
    if name in ("PageBlockCover",):
        return _block(b.cover)
    if name in ("PageBlockAnchor", "PageBlockUnsupported"):
        return []
    if name == "PageBlockAuthorDate":
        return [rich_text(getattr(b, "author", None))]
    # media and embeds: a placeholder plus caption, so the reader knows it's there
    label = name.removeprefix("PageBlock").lower() or "block"
    url = getattr(b, "url", None)
    cap = _caption(b)
    text = f"[{label}{': ' + url if url else ''}]"
    return [f"{text} {cap}".strip()]


def render_blocks(blocks: Iterable[Any]) -> str:
    lines: list[str] = []
    for b in blocks or []:
        out = _block(b)
        if type(b).__name__ == "PageBlockTable" and out:
            # a table must be its own paragraph in Markdown
            if lines and lines[-1] != "":
                lines.append("")
            out = out + [""]
        lines.extend(out)
    return "\n".join(lines).strip("\n")


def rich_message_to_text(rm: Any) -> str:
    if rm is None:
        return ""
    return render_blocks(getattr(rm, "blocks", None) or [])


def message_text(msg: Any) -> str:
    """Text of a message: plain body if set, else rendered rich_message, else ''."""
    text = getattr(msg, "message", None) or ""
    if text:
        return text
    return rich_message_to_text(getattr(msg, "rich_message", None))
