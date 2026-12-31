#!/usr/bin/env python3
"""Draws Lumora's own first fifteen templates into templates/.

You do not need this to add a template: make a page in Teach and save it as one.
"""

import math
import shutil
from pathlib import Path

from sheet import UPRIGHT, Sheet, write_json

INK, QUIET, RULE, PALE, WHITE = "#1c2126", "#59616c", "#c3c8d0", "#f1f3f6", "#ffffff"
YELLOW, RED, BLUE = "#ffd23c", "#d23b2a", "#1d5fd1"
SKY = "#d3e3fc"
# On a blackboard. The first is the board's own colour in Teach.
BOARD, CHALK, DUST, FAINT = "#121417", "#f2f3f5", "#a9b0ba", "#4a515b"
SKY_CHALK, CORAL = "#7fb0ff", "#ff8a75"

TEMPLATES = []


def template(slug, name, category, description, **page):
    def add(draw):
        def make():
            sheet = Sheet(slug, name, **page)
            draw(sheet)
            return sheet

        TEMPLATES.append((make, category, description))
        return draw

    return add


def rules(s, x, right, first, step, count, colour=RULE, width=2):
    for i in range(count):
        s.line((x, first + step * i), (right, first + step * i), stroke=colour, width=width)


# Preaching


@template("big-idea", "Big Idea", "preaching", "One sentence to remember, and three reasons to believe it.")
def big_idea(s):
    s.rect(64, 56, 1152, 300, fill=YELLOW)
    s.text("The big idea", 96, 80, 500, 30, INK, "bold")
    s.line((96, 310), (1184, 310), stroke=INK, width=3)
    for i, label in enumerate(["Why it is true", "Why it matters", "What to do now"]):
        x = 64 + i * 397
        s.line((x + 4, 404), (x + 354, 404), stroke=INK, width=8)
        s.text(label, x, 422, 358, 28, INK, "bold")


@template("story-arc", "Story Arc", "preaching", "Follow a Bible story from its start, through its trouble, to its end.",
          paper=BOARD)
def story_arc(s):
    base, xs = 452, [64, 294, 524, 754, 984]
    s.line((64, base), (1216, base), stroke=FAINT, width=3)
    dots = [(174, 392), (404, 322), (634, 96), (864, 236), (1094, 306)]
    for (x, y) in dots:
        s.line((x, y), (x, base), stroke=FAINT, width=3, dash=[2, 11])
    s.path([("M", 64, 400), ("C", 100, 398, 140, 396, 174, 392), ("C", 270, 382, 340, 362, 404, 322),
            ("C", 500, 262, 560, 96, 634, 96), ("C", 716, 96, 770, 196, 864, 236),
            ("C", 940, 268, 1010, 306, 1094, 306), ("C", 1140, 306, 1180, 303, 1216, 298)],
           stroke=YELLOW, width=9)
    for x, y in dots:
        s.circle(x, y, 13, fill=BOARD, stroke=YELLOW, width=7)
    for x, label in zip(xs, ["The start", "The trouble", "The crisis", "The turn", "The end"]):
        s.text(label, x, base + 20, 220, 28, CHALK, "bold", "center")


@template("then-and-now", "Then and Now", "preaching", "Cross from the Bible’s world to ours, over what has not changed.")
def then_and_now(s):
    top = 372
    for i in range(3):
        y = 560 + i * 46
        steps = [("M", 420, y)]
        for n in range(11):
            x = 420 + n * 40
            steps.append(("C", x + 13, y - 13, x + 27, y - 13, x + 40, y) if n % 2 == 0
                         else ("C", x + 13, y + 13, x + 27, y + 13, x + 40, y))
        s.path(steps, stroke=BLUE, width=5)
    s.path([("M", 0, top), ("L", 452, top), ("L", 436, 470), ("L", 456, 590), ("L", 440, 720), ("L", 0, 720), ("Z",)],
           fill=YELLOW)
    s.path([("M", 1280, top), ("L", 828, top), ("L", 844, 470), ("L", 824, 590), ("L", 840, 720), ("L", 1280, 720),
            ("Z",)], fill=SKY)
    # The bridge: an arch, a deck and the posts between them.
    deck = lambda x: top - 34 * (1 - ((x - 640) / 212) ** 2)
    arch = lambda x: top + 126 - 104 * (1 - ((x - 640) / 204) ** 2)
    for x in range(480, 801, 40):
        s.line((x, deck(x)), (x, arch(x)), stroke=INK, width=4)
    s.line(*[(x, arch(x)) for x in range(436, 845, 8)], stroke=INK, width=8)
    s.line(*[(x, deck(x)) for x in range(428, 853, 8)], stroke=INK, width=12)
    s.text("Their world", 48, 40, 380, 34, INK, "bold")
    s.text("Our world", 852, 40, 380, 34, INK, "bold", "trailing")
    s.text("What stays true", 450, 40, 380, 34, BLUE, "bold", "center")
    s.text("What it meant to them", 48, top + 24, 380, 26, INK)
    s.text("What it means for us", 868, top + 24, 364, 26, INK)


@template("the-whole-story", "The Whole Story", "preaching", "Place a passage in the Bible’s one story, from creation to new creation.",
          paper=BOARD)
def whole_story(s):
    labels = ["Creation", "Fall", "Promise", "Jesus", "Church", "New creation"]
    step, first, y = 196, 150, 160
    # Only the head is filled: chalk is white, and could not be read on yellow.
    s.rect(first + 3 * step - 90, 48, 180, 244, fill=YELLOW)
    s.rect(first + 3 * step - 90, 48, 180, 624, stroke=YELLOW, width=5)
    s.line((64, 292), (first + 3 * step - 90, 292), stroke=FAINT, width=3)
    s.line((first + 3 * step + 90, 292), (1216, 292), stroke=FAINT, width=3)
    for i, label in enumerate(labels):
        s.text(label, first + i * step - 98, 240, 196, 27, INK if i == 3 else CHALK, "bold", "center")
    pen = dict(stroke=CHALK, width=6)
    x = first  # The sun
    s.circle(x, y, 23, **pen)
    for a in range(0, 360, 45):
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.line((x + 38 * c, y + 38 * d), (x + 52 * c, y + 52 * d), **pen)
    x += step  # A circle that has come apart
    s.path([("M", x - 8, y - 48), ("C", x - 62, y - 42, x - 66, y + 40, x - 16, y + 48), ("L", x - 2, y + 20),
            ("L", x - 20, y + 2), ("L", x + 2, y - 20), ("Z",)], **pen)
    s.path([("M", x + 18, y - 46), ("C", x + 66, y - 34, x + 62, y + 42, x + 10, y + 50), ("L", x + 24, y + 22),
            ("L", x + 6, y + 4), ("L", x + 28, y - 18), ("Z",)], **pen)
    x += step  # A rainbow
    for r in (54, 37, 20):
        s.arc(x, y + 28, r, 180, 360, **pen)
    x += step  # The cross
    s.line((x, y - 56), (x, y + 56), stroke=INK, width=13)
    s.line((x - 34, y - 22), (x + 34, y - 22), stroke=INK, width=13)
    x += step  # A flame
    s.path([("M", x + 2, y - 56), ("C", x + 12, y - 24, x + 42, y - 14, x + 40, y + 16),
            ("C", x + 38, y + 40, x + 20, y + 52, x, y + 52), ("C", x - 22, y + 52, x - 40, y + 38, x - 40, y + 14),
            ("C", x - 40, y - 4, x - 28, y - 14, x - 22, y - 26), ("C", x - 16, y - 16, x - 12, y - 12, x - 6, y - 10),
            ("C", x + 2, y - 24, x + 4, y - 40, x + 2, y - 56), ("Z",)], **pen)
    x += step  # A city with its gate open
    s.line((x - 56, y + 50), (x - 56, y - 14), (x - 30, y - 14), (x - 30, y - 40), (x, y - 58), (x + 30, y - 40),
           (x + 30, y - 14), (x + 56, y - 14), (x + 56, y + 50), **pen)
    s.line((x - 17, y + 50), (x - 17, y + 16), **pen)
    s.arc(x, y + 16, 17, 180, 360, **pen)
    s.line((x + 17, y + 16), (x + 17, y + 50), **pen)


@template("sermon-notes", "Sermon Notes", "preaching", "An upright sheet to print, or to fill in while you listen.", size=UPRIGHT)
def sermon_notes(s):
    s.rect(0, 0, 595, 176, fill=YELLOW)
    s.text("Sermon notes", 40, 32, 330, 30, INK, "bold")
    for label, x, y, right in [("Title", 40, 88, 555), ("Passage", 40, 128, 330), ("Date", 350, 128, 555)]:
        s.text(label, x, y, 70, 13, INK)
        s.line((x + (60 if label != "Date" else 40), y + 17), (right, y + 17), stroke=INK, width=1.25)
    rules(s, 40, 555, 218, 29, 15, width=1)
    s.rect(40, 660, 515, 142, stroke=INK, width=3)
    s.text("One thing I will do this week", 58, 676, 460, 16, INK, "bold")
    rules(s, 58, 537, 736, 29, 2, width=1)


# Study


@template("verse-study", "Verse Study", "study", "Write out the verse, then ask it three questions.")
def verse_study(s):
    s.rect(0, 0, 560, 720, fill=PALE)
    s.text("The passage", 56, 48, 440, 34, INK, "bold")
    rules(s, 56, 504, 168, 64, 8)
    for i, (label, colour) in enumerate([("What does it say?", BLUE), ("What does it mean?", RED),
                                         ("What will I do?", INK)]):
        y = 48 + i * 216
        if i:
            s.line((608, y - 24), (1224, y - 24), stroke=RULE, width=2)
        x, cy = 640, y + 30
        s.circle(x, cy, 32, fill=colour)
        pen = dict(stroke=WHITE, width=4)
        if i == 0:  # An eye
            s.path([("M", x - 20, cy), ("C", x - 10, cy - 16, x + 10, cy - 16, x + 20, cy),
                    ("C", x + 10, cy + 16, x - 10, cy + 16, x - 20, cy), ("Z",)], **pen)
            s.circle(x, cy, 5, fill=WHITE)
        elif i == 1:  # A magnifying glass
            s.circle(x - 4, cy - 4, 12, **pen)
            s.line((x + 5, cy + 5), (x + 16, cy + 16), **pen)
        else:  # An arrow
            s.line((x - 16, cy), (x + 16, cy), **pen)
            s.line((x + 4, cy - 12), (x + 16, cy), (x + 4, cy + 12), **pen)
        s.text(label, 692, y + 11, 532, 32, colour, "bold")


@template("word-study", "Word Study", "study", "One word from the passage, looked at from four sides.")
def word_study(s):
    s.line((640, 56), (640, 664), stroke=RULE, width=3)
    s.line((64, 360), (1216, 360), stroke=RULE, width=3)
    s.rect(306, 254, 668, 212, fill=WHITE)
    # Two strokes of a highlighter
    s.path([("M", 340, 292), ("L", 926, 272), ("L", 944, 352), ("L", 352, 370), ("Z",)], fill=YELLOW)
    s.path([("M", 330, 364), ("L", 930, 344), ("L", 950, 428), ("L", 344, 450), ("Z",)], fill=YELLOW)
    s.text("In Hebrew or Greek", 64, 52, 540, 30, INK, "bold")
    s.text("What it means", 676, 52, 540, 30, INK, "bold", "trailing")
    s.text("Where else it is used", 64, 632, 540, 30, INK, "bold")
    s.text("In my own words", 676, 632, 540, 30, INK, "bold", "trailing")


@template("cross-references", "Cross-References", "study", "See how the rest of the Bible speaks to one passage.")
def cross_references(s):
    for side, labels, colour in [(0, ["Law and history", "Psalms and wisdom", "Prophets"], BLUE),
                                 (1, ["Gospels and Acts", "Letters", "Revelation"], RED)]:
        for i, label in enumerate(labels):
            y = 56 + i * 212
            x = 56 if side == 0 else 864
            edge, middle, sign = (416, 480, 1) if side == 0 else (864, 800, -1)
            cy = y + 92
            s.path([("M", edge, cy), ("C", edge + 50 * sign, cy, middle - 40 * sign, 360, middle, 360)],
                   stroke=colour, width=5)
            s.rect(x, y, 360, 184, r=10, fill=WHITE, stroke=colour, width=4)
            s.text(label, x + 20, y + 14, 320, 25, colour, "bold")
    s.circle(640, 360, 164, fill=YELLOW)
    s.text("The passage", 500, 244, 280, 28, INK, "bold", "center")


@template("mirror-pattern", "Mirror Pattern", "study", "For passages that turn at the middle and come back the way they went.")
def mirror_pattern(s):
    colours = [BLUE, RED, "#6b4fb3", INK]
    for i, label in enumerate(["A", "B", "C", "X", "C′", "B′", "A′"]):
        depth = min(i, 6 - i)
        x, y, colour = 56 + depth * 92, 48 + i * 90, colours[depth]
        if depth == 3:
            s.rect(x, y - 6, 1000 - x, 84, fill=YELLOW)
        else:
            s.line((x + 88, y + 66), (1000, y + 66), stroke=RULE, width=2)
        s.rect(x, y if depth < 3 else y - 6, 72 if depth < 3 else 84, 72 if depth < 3 else 84, fill=colour)
        s.text(label, x, y + 14, 72 if depth < 3 else 84, 36, WHITE, "bold", "center")
    for depth in range(3):
        right, top, bottom = 1216 - depth * 64, 48 + depth * 90 + 36, 48 + (6 - depth) * 90 + 36
        s.line((1024, top), (right, top), (right, bottom), (1024, bottom), stroke=colours[depth], width=5)


@template("family-tree", "Family Tree", "study", "Three generations, for the names that are hard to keep straight.")
def family_tree(s):
    pen = dict(stroke=INK, width=4)
    s.line((560, 124), (720, 124), **pen)
    s.line((640, 124), (640, 230), **pen)
    s.line((239, 230), (1041, 230), **pen)
    for x in (300, 720):
        s.rect(x, 72, 260, 104, r=10, fill=YELLOW, stroke=INK, width=4)
    for i in range(3):
        x = 239 + i * 401
        s.line((x, 230), (x, 290), **pen)
        s.line((x, 394), (x, 460), **pen)
        s.line((x - 94, 460), (x + 94, 460), **pen)
        s.rect(x - 140, 290, 280, 104, r=10, fill=SKY, stroke=INK, width=4)
        for dx in (-94, 94):
            s.line((x + dx, 460), (x + dx, 520), **pen)
            s.rect(x + dx - 84, 520, 168, 128, r=10, fill=WHITE, stroke=INK, width=4)


@template("a-journey", "A Journey", "study", "Five stops on the road, for Abraham, the exodus or Paul.", paper=BOARD)
def a_journey(s):
    stops = [(150, 520), (400, 250), (640, 520), (890, 250), (1130, 520)]
    route = [("M", *stops[0])]
    for (x, y), (to_x, to_y) in zip(stops, stops[1:]):
        middle = (x + to_x) / 2
        route.append(("C", middle, y, middle, to_y, to_x, to_y))
    s.path(route, stroke=SKY_CHALK, width=7, dash=[20, 20])
    for i, (x, y) in enumerate(stops):
        s.circle(x, y, 13, fill=BOARD, stroke=SKY_CHALK, width=6)
        # The pin stands on its stop.
        s.path([("M", x, y - 8), ("C", x - 10, y - 40, x - 38, y - 52, x - 38, y - 84),
                ("C", x - 38, y - 106, x - 21, y - 122, x, y - 122), ("C", x + 21, y - 122, x + 38, y - 106, x + 38, y - 84),
                ("C", x + 38, y - 52, x + 10, y - 40, x, y - 8), ("Z",)], fill=YELLOW)
        s.text(str(i + 1), x - 38, y - 107, 76, 38, INK, "bold", "center")
        s.line((x - 78, y + 88), (x + 78, y + 88), stroke=DUST, width=3)
    # North
    s.line((1200, 130), (1200, 64), stroke=DUST, width=4)
    s.line((1186, 82), (1200, 62), (1214, 82), stroke=DUST, width=4)
    s.text("N", 1180, 136, 40, 24, DUST, "bold", "center")


# Groups


@template("group-night", "Group Night", "groups", "An evening for a small group, with a time for each part.")
def group_night(s):
    x = 56
    for label, width, colour, words in [("Welcome", 232, YELLOW, INK), ("Read", 292, SKY, INK),
                                        ("Talk", 364, "#8fb8fb", INK), ("Pray", 232, "#dfe3e9", INK)]:
        s.rect(x, 56, width, 168, fill=colour)
        s.text(label, x + 22, 70, width - 40, 34, words, "bold")
        pen, cx, cy = dict(stroke=words, width=5), x + width - 56, 172
        if label == "Welcome":  # A cup
            s.line((cx - 26, cy - 18), (cx - 26, cy + 8), (cx - 14, cy + 22), (cx + 8, cy + 22), (cx + 18, cy + 8),
                   (cx + 18, cy - 18), (cx - 26, cy - 18), **pen)
            s.arc(cx + 18, cy - 4, 11, -80, 80, **pen)
        elif label == "Read":  # An open book
            s.path([("M", cx, cy - 12), ("C", cx - 10, cy - 22, cx - 24, cy - 24, cx - 36, cy - 20), ("L", cx - 36, cy + 18),
                    ("C", cx - 24, cy + 14, cx - 10, cy + 16, cx, cy + 24),
                    ("C", cx + 10, cy + 16, cx + 24, cy + 14, cx + 36, cy + 18), ("L", cx + 36, cy - 20),
                    ("C", cx + 24, cy - 24, cx + 10, cy - 22, cx, cy - 12), ("Z",)], **pen)
            s.line((cx, cy - 12), (cx, cy + 24), **pen)
        elif label == "Talk":  # Two people speaking
            s.path([("M", cx - 56, cy - 26), ("L", cx - 6, cy - 26), ("L", cx - 6, cy + 4), ("L", cx - 32, cy + 4),
                    ("L", cx - 44, cy + 17), ("L", cx - 44, cy + 4), ("L", cx - 56, cy + 4), ("Z",)], **pen)
            s.path([("M", cx + 8, cy - 8), ("L", cx + 32, cy - 8), ("L", cx + 32, cy + 20), ("L", cx + 22, cy + 20),
                    ("L", cx + 22, cy + 32), ("L", cx + 10, cy + 20), ("L", cx - 16, cy + 20)], **pen)
        else:  # A candle
            s.line((cx - 12, cy + 26), (cx - 12, cy - 4), (cx + 12, cy - 4), (cx + 12, cy + 26), (cx - 12, cy + 26), **pen)
            s.path([("M", cx, cy - 38), ("C", cx + 11, cy - 26, cx + 9, cy - 14, cx, cy - 14),
                    ("C", cx - 9, cy - 14, cx - 11, cy - 26, cx, cy - 38), ("Z",)], fill=words)
        s.line((x + 22, 200), (x + 82, 200), stroke=words, width=3)
        s.text("min", x + 90, 178, 60, 22, words)
        s.rect(x, 224, width, 440, stroke=INK, width=3)
        x += width + 16


@template("four-pictures", "Four Pictures", "kids", "Draw a Bible story as a comic, one picture at a time.")
def four_pictures(s):
    for i in range(4):
        x, y = 48 + (i % 2) * 604, 36 + (i // 2) * 334
        s.rect(x, y, 580, 242, fill=WHITE, stroke=INK, width=8)
        s.rect(x - 4, y - 4, 66, 66, fill=[YELLOW, BLUE, RED, INK][i])
        s.text(str(i + 1), x - 4, y + 5, 66, 40, INK if i == 0 else WHITE, "bold", "center")
        s.line((x, y + 296), (x + 580, y + 296), stroke=QUIET, width=3)


@template("four-answers", "Four Answers", "kids", "A quiz question for the room, with room for four answers.", paper=BOARD)
def four_answers(s):
    s.text("Question", 64, 44, 400, 30, YELLOW, "bold")
    s.line((64, 262), (1216, 262), stroke=FAINT, width=3)
    for i, (letter, colour) in enumerate(zip("ABCD", [YELLOW, SKY_CHALK, CORAL, CHALK])):
        x, y = 64 + (i % 2) * 588, 310 + (i // 2) * 186
        s.rect(x, y, 564, 160, stroke=colour, width=5)
        s.rect(x, y, 120, 160, fill=colour)
        s.text(letter, x, y + 35, 120, 74, BOARD, "bold", "center")


@template("prayer-list", "Prayer List", "groups", "What you asked for, when you asked, and when it was answered.", size=UPRIGHT)
def prayer_list(s):
    s.text("Prayer list", 40, 36, 400, 30, INK, "bold")
    s.rect(40, 92, 515, 128, fill=YELLOW)
    s.text("Thank you for", 56, 104, 300, 16, INK, "bold")
    s.text("Please", 40, 248, 200, 16, INK, "bold")
    s.text("Asked", 366, 248, 80, 16, INK, "bold")
    s.text("Answered", 466, 248, 89, 16, INK, "bold")
    s.line((40, 276), (555, 276), stroke=INK, width=3)
    for i in range(12):
        y = 276 + 44 * (i + 1)
        s.line((40, y), (555, y), stroke=RULE, width=1)
        s.circle(478, y - 22, 9, stroke=INK, width=1.75)
    for x in (354, 454):
        s.line((x, 276), (x, 804), stroke=RULE, width=1)


def main():
    root = Path(__file__).resolve().parents[2] / "templates"
    for make, category, description in TEMPLATES:
        sheet = make()
        folder = root / sheet.slug
        package = folder / f"{sheet.name}.lumoranotebook"
        if package.exists():
            shutil.rmtree(package)
        sheet.save(folder)
        write_json(folder / "template.json", dict(
            name=sheet.name, description=description, category=category, author="Lumora", license="CC0-1.0",
            shape="widescreen" if sheet.size[0] > sheet.size[1] else "upright"))
    print(f"Drew {len(TEMPLATES)} templates.")


if __name__ == "__main__":
    main()
