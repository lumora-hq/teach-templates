# How to add a template

Not drawn it yet? [How to design a template](DESIGNING.md) has the sizes, the colours and what makes one
work in front of a room.

1. **Make a page in Teach** that would help someone else teach. Leave plenty of room to write.
2. **Save it as a template**: More, then Page, then Save as Template. This leaves behind your notes and
   anything you erased.
3. **Find it** in Teach's Templates folder, in the Files app or Finder.
4. **Make a folder** in `templates/` named in small letters with hyphens, such as `three-questions`, and
   put in it:
   - the `.lumoranotebook`, as it is;
   - `preview.png`, a picture of the page, 960 pixels along its longer side;
   - `template.json`, like this one:

     ```json
     {
       "author": "Your name, or your church's",
       "category": "study",
       "description": "Ask a passage three questions.",
       "license": "CC0-1.0",
       "name": "Three Questions",
       "shape": "widescreen"
     }
     ```

   The name must be the notebook's file name. The category is `preaching`, `study`, `groups` or `kids`.
   The shape is `widescreen` for a wide page and `upright` for a tall one.
5. **Run the checks**, then open a pull request:

   ```
   python3 tools/build.py
   python3 tools/check.py
   ```

## What we accept

- **It is yours to give.** You made all of it, and you give it to the public domain under
  [CC0 1.0](LICENSE). Anyone may use it without asking or crediting you.
- **No text from a modern Bible translation.** They are under copyright. Leave room for the verse.
- **No logos, and no photos of people.**
- **It can be read from the back of the room.** On a widescreen page, words are 22 points or larger.
- **The pen can be read on it.** Teach's pen is black on light paper and white on a blackboard, so keep
  the places people write in light on light paper, and dark on a blackboard.
- **It is for any church.** Leave out names, dates and one church's own events.

We may change a template a little so that it matches the others, or say no to one that is close to one
we have.

## After it is accepted

It is in this repository at once, and in Teach later: templates are gathered into a
[catalogue](PUBLISHING.md) that we try out and put live by hand.
