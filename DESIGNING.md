# How to design a template

A good template does one job, says little, and leaves most of the page to the person teaching. This
guide says how to get there, with the sizes and colours of the first fifteen. When yours is ready,
[How to add a template](CONTRIBUTING.md) says how to send it.

## Start with the job

Finish this sentence before you draw anything: *"I use this when I want the room to…"* If it needs an
"and", you have two templates.

Then teach from it on paper. Write on it as you would in front of people, and see which parts you use.
Leave out what you skipped.

## The page

![A widescreen page with its margin, its title, its labels and the places to write marked in blue](docs/widescreen-page.svg)

| | Widescreen | Upright |
|---|---|---|
| For | The room's screen | Printing, or filling in by hand |
| Size, in points | 1280 × 720 | 595 × 842, which is A4 |
| Margin | About 60 | 40 |
| Title | 28, 32 or 36 | 28 or 32 |
| Labels | 24, 28 or 32, and never smaller | 16 |
| Lines to write on | 64 or more apart | 29 to 44 apart |

Choose widescreen unless the page is meant for paper.

The text sizes are ones you can choose in Teach, which goes up and down in steps: 12, 16, 20, 24, 28, 32,
36, 43 and on.

## Leave room for the pen

- **Give most of the page to writing.** If the design looks finished while it is empty, there is
  probably too much on it.
- **Make each space big enough for real words.** People write larger on a screen than on paper, and
  larger still when they stand.
- **Put labels at an edge or in a corner,** so that nobody has to write around them.
- **Draw lines only where they help.** A list needs them. A place to sketch does not.

[Big Idea](templates/big-idea) is mostly empty on purpose. [Verse Study](templates/verse-study) has
lines on one side, for copying out the verse, and open space on the other, for thinking.

## Use few words

The first fifteen have 17 words or fewer each, and [Family Tree](templates/family-tree) has none.

- Use labels, not instructions: "Why it matters", not "Write here why this matters to you".
- Use words that a visitor or a child would know.
- Make each text box wider than its words. "The passage" is longer in many other languages.

## Choose colours that can be read

Teach's pen starts out black on light paper and white on a blackboard. **Every place to write must suit
that pen:** light on light paper, dark on a blackboard. A filled shape that breaks this rule is for a
label, not for writing.

### For the art

These are the colours of the first fifteen. You do not have to use them, but they work together. The
number is the contrast with the background, and **words need at least 4.5**.

| On white, `#ffffff` | | On a blackboard, `#121417` | |
|---|---|---|---|
| Ink `#1c2126` | 16.2 | Chalk `#f2f3f5` | 16.6 |
| Grey `#59616c` | 6.3 | Yellow `#ffd23c` | 12.8 |
| Blue `#1d5fd1` | 5.8 | Dust `#a9b0ba` | 8.4 |
| Red `#d23b2a` | 4.8 | Sky `#7fb0ff` | 8.4 |
| | | Coral `#ff8a75` | 8.0 |

- **Yellow `#ffd23c` and pale blue `#d3e3fc` are for filling shapes on white.** Ink reads well on both.
  Yellow words on white, or white words on yellow, cannot be read.
- **Pale grey `#c3c8d0` is for lines to write on,** never for words.
- **Use one strong colour, and a second only if it means something.** In
  [Cross-References](templates/cross-references), blue is the Old Testament and red is the New.
- **Do not let colour carry the meaning alone.** Some people cannot tell red from green, and a projector
  can wash both out. Add a word, a number or a shape.

### For the words

Words typed in Teach can be one of its six colours: Ink, Violet, Blue, Green, Red or Gold. Teach makes them
lighter on a blackboard, where all six can be read. On light paper:

| Behind the words | Colours that can be read |
|---|---|
| White | All but Gold |
| Pale blue `#d3e3fc` | Ink, Violet or Blue |
| Yellow `#ffd23c` | Ink. Violet only just |

If in doubt, use Ink.

## Draw simply

- Use flat shapes and thick lines. On a widescreen page, outlines are 3 to 9 points wide.
- Leave out gradients, shadows and textures. They look dirty on a projector and waste ink on paper.
- Draw something only if it explains: the bridge in [Then and Now](templates/then-and-now) is the idea
  itself. If you could remove it and lose nothing, remove it.

## Make it in Teach

**Draw the art in another app, and type the words in Teach.** The two behave differently:

- Art that fills the page as a PDF or picture stays put. The eraser and Clear Page leave it alone.
- Typed words can be changed, moved and translated by anyone who uses the template.
- **Pen strokes are not for the design.** They become ordinary ink, so the first use of the eraser can
  take part of your template away.

1. In a drawing or slides app, make a page of one of the sizes above. Draw everything but the words.
2. Export that one page as a PDF. A PDF stays sharp when someone zooms in, and a picture does not.
3. In Teach's library, choose **A PDF or Picture**, then your file. If you have no notebooks yet, the button
   is called **Add a PDF**.
4. **If the art is dark, turn on More › Page › Blackboard.** Teach chooses the pen's colour from the
   paper, not from the art, so without this the pen is black on black.
5. Type the words with **Add › Text**. Each piece of text starts large and as wide as the page, on top of
   your art. Use the small and large **A** to set its size, drag its ends in to make it narrower, then drag
   it into place.
6. Choose **More › Page › Save as Template**.

If all you need is typed words on plain, ruled, grid or dotted paper, skip the first four steps.

If you would rather write code, `tools/drawing/first_set.py` draws the first fifteen, and `sheet.py`
beside it saves them.

## Try it before you send it

- [ ] **Add a page from it and fill it in,** at the speed you teach. Without an Apple Pencil, first turn on
      More › View and Drawing › Draw with Finger, or your finger turns the page.
- [ ] **Erase something.** Only your writing should go.
- [ ] **Stand at the back of the room** with it on the screen. Without a room, make it as small as a
      playing card on your screen: you should still be able to read every label.
- [ ] **Look at it in grey.** It should still make sense.
- [ ] **Print it,** if it is upright.
- [ ] **Give it to someone else** and say nothing. If they ask what a part is for, change that part.

For the picture that goes with it, share the empty page as a PDF from Teach, then export it as a PNG,
960 pixels along the longer side.

## If something is wrong

| If | Then |
|---|---|
| There is no room to write | Take away half the boxes |
| The labels are small | Use fewer words, then make them larger |
| It works for one sermon only | Take out the passage, the date and the church's name |
| It explains itself in sentences | Turn each sentence into a label of two or three words |
| Everything is in a box | Keep the one box that matters most |
