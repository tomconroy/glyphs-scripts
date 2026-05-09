#MenuTitle: Transform Tab Case…
# -*- coding: utf-8 -*-
__doc__ = """
Convert the text in the current Edit tab to UPPERCASE, lowercase, or Title Case.
Preserves glyph suffixes (.ss01, .alt, …) when a matching counterpart exists.
"""

from AppKit import NSAlert, NSApp


def compute_new_text(tab, mode):
    font = Glyphs.font
    uni_map = {}
    for g in font.glyphs:
        if g.unicode:
            try:
                uni_map[chr(int(g.unicode, 16))] = g
            except ValueError:
                pass

    def case_for(char, at_word_start):
        if mode == "upper":
            return char.upper()
        if mode == "lower":
            return char.lower()
        if mode == "title":
            return char.upper() if at_word_start else char.lower()
        return char

    def find_counterpart(glyph, at_word_start):
        base, dot, rest = glyph.name.partition(".")
        suffix = (dot + rest) if dot else ""
        base_glyph = font.glyphs[base]
        if not base_glyph or not base_glyph.unicode:
            return glyph
        try:
            char = chr(int(base_glyph.unicode, 16))
        except ValueError:
            return glyph
        new_char = case_for(char, at_word_start)
        if new_char == char:
            return glyph
        target = uni_map.get(new_char)
        if not target:
            return glyph
        if suffix:
            suffixed = font.glyphs[target.name + suffix]
            if suffixed:
                return suffixed
        return target

    def is_word_break(glyph):
        if not glyph or not glyph.unicode:
            return True
        try:
            return chr(int(glyph.unicode, 16)).isspace()
        except ValueError:
            return False

    parts = []
    at_word_start = True
    for layer in tab.layers:
        glyph = layer.parent
        if glyph is None or glyph.name == "newline" or (glyph.unicode and glyph.unicode == "000A"):
            parts.append("\n")
            at_word_start = True
            continue
        new_glyph = find_counterpart(glyph, at_word_start)
        parts.append("/" + new_glyph.name)
        at_word_start = is_word_break(glyph)
    return "".join(parts)


def main():
    font = Glyphs.font
    if font is None or font.currentTab is None:
        Message("Open an Edit tab first.", title="Transform Case")
        return

    NSApp.activateIgnoringOtherApps_(True)

    alert = NSAlert.alloc().init()
    alert.setMessageText_("Transform Tab Case")
    alert.setInformativeText_("Choose a transformation for the current tab.")
    alert.addButtonWithTitle_("UPPERCASE")   # 1000
    alert.addButtonWithTitle_("lowercase")    # 1001
    alert.addButtonWithTitle_("Title Case")   # 1002
    alert.addButtonWithTitle_("Cancel")       # 1003 (Esc)
    response = alert.runModal()

    modes = {1000: "upper", 1001: "lower", 1002: "title"}
    mode = modes.get(response)
    if not mode:
        return

    tab = font.currentTab
    old_text = str(tab.text)
    new_text = compute_new_text(tab, mode)
    if new_text == old_text:
        return

    tab.text = new_text


main()
