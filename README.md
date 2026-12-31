# Lumora Teach templates

Free page templates for [Lumora Teach](https://lumorahq.xyz), the notes and drawing app for
people who teach the Bible. Use them, change them and pass them on. You do not have to credit anyone.

<!-- gallery -->

### Preaching

<table>
<tr>
<td width="33%" valign="top"><a href="templates/big-idea"><img src="templates/big-idea/preview.png" alt="Big Idea"></a><br><b>Big Idea</b><br>One sentence to remember, and three reasons to believe it.</td>
<td width="33%" valign="top"><a href="templates/sermon-notes"><img src="templates/sermon-notes/preview.png" alt="Sermon Notes"></a><br><b>Sermon Notes</b><br>An upright sheet to print, or to fill in while you listen.</td>
<td width="33%" valign="top"><a href="templates/story-arc"><img src="templates/story-arc/preview.png" alt="Story Arc"></a><br><b>Story Arc</b><br>Follow a Bible story from its start, through its trouble, to its end.</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="templates/the-whole-story"><img src="templates/the-whole-story/preview.png" alt="The Whole Story"></a><br><b>The Whole Story</b><br>Place a passage in the Bible’s one story, from creation to new creation.</td>
<td width="33%" valign="top"><a href="templates/then-and-now"><img src="templates/then-and-now/preview.png" alt="Then and Now"></a><br><b>Then and Now</b><br>Cross from the Bible’s world to ours, over what has not changed.</td>
</tr>
</table>

### Bible study

<table>
<tr>
<td width="33%" valign="top"><a href="templates/a-journey"><img src="templates/a-journey/preview.png" alt="A Journey"></a><br><b>A Journey</b><br>Five stops on the road, for Abraham, the exodus or Paul.</td>
<td width="33%" valign="top"><a href="templates/cross-references"><img src="templates/cross-references/preview.png" alt="Cross-References"></a><br><b>Cross-References</b><br>See how the rest of the Bible speaks to one passage.</td>
<td width="33%" valign="top"><a href="templates/family-tree"><img src="templates/family-tree/preview.png" alt="Family Tree"></a><br><b>Family Tree</b><br>Three generations, for the names that are hard to keep straight.</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="templates/mirror-pattern"><img src="templates/mirror-pattern/preview.png" alt="Mirror Pattern"></a><br><b>Mirror Pattern</b><br>For passages that turn at the middle and come back the way they went.</td>
<td width="33%" valign="top"><a href="templates/verse-study"><img src="templates/verse-study/preview.png" alt="Verse Study"></a><br><b>Verse Study</b><br>Write out the verse, then ask it three questions.</td>
<td width="33%" valign="top"><a href="templates/word-study"><img src="templates/word-study/preview.png" alt="Word Study"></a><br><b>Word Study</b><br>One word from the passage, looked at from four sides.</td>
</tr>
</table>

### Groups

<table>
<tr>
<td width="33%" valign="top"><a href="templates/group-night"><img src="templates/group-night/preview.png" alt="Group Night"></a><br><b>Group Night</b><br>An evening for a small group, with a time for each part.</td>
<td width="33%" valign="top"><a href="templates/prayer-list"><img src="templates/prayer-list/preview.png" alt="Prayer List"></a><br><b>Prayer List</b><br>What you asked for, when you asked, and when it was answered.</td>
</tr>
</table>

### Kids and youth

<table>
<tr>
<td width="33%" valign="top"><a href="templates/four-answers"><img src="templates/four-answers/preview.png" alt="Four Answers"></a><br><b>Four Answers</b><br>A quiz question for the room, with room for four answers.</td>
<td width="33%" valign="top"><a href="templates/four-pictures"><img src="templates/four-pictures/preview.png" alt="Four Pictures"></a><br><b>Four Pictures</b><br>Draw a Bible story as a comic, one picture at a time.</td>
</tr>
</table>

<!-- end of gallery -->

## Use one

1. On GitHub, choose **Code**, then **Download ZIP**, and open it. The templates are in `templates/`.
2. On an iPad, iPhone or Mac, put the `.lumoranotebook` in Teach's **Templates** folder, which is
   in the Files app or Finder beside your notebooks. Make the folder if it is not there.
3. In Teach, add a page from a template. Yours are listed first.

The words on a template are typed text, so you can change or translate them. The lines are part of
the page, so the eraser leaves them alone.

## Add one

Make a page in Teach, save it as a template, and send it here. [How to design a template](DESIGNING.md)
helps you make a good one, and [How to add a template](CONTRIBUTING.md) says what is needed.

## What is in this repository

```
templates/<id>/
  template.json              its name, description, category, author, license and shape
  preview.png                a picture of it
  <Name>.lumoranotebook/     the template itself, as Teach saves it
tools/
  check.py                   checks every template
  build.py                   makes the gallery above, and the zips
  release.py                 makes and checks a catalogue, the set of templates Teach is given
  drawing/                   draws the first fifteen
  render/                    makes their previews with Teach's own code
```

What is here is not what Teach is given. That is a numbered catalogue, which a person puts live:
[How templates are published](PUBLISHING.md).

## License

Everything here is given to the public domain under [CC0 1.0](LICENSE).
