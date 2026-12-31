# How templates are published

**A change to this repository never reaches Teach by itself.** Teach is given a *catalogue*: a numbered
set of templates that a person has looked at and put live. Merging, pushing or editing on `main` changes
no catalogue.

| | What it is | Who sees it |
|---|---|---|
| `main` | Templates that have been accepted | Anyone looking at GitHub |
| A draft catalogue | `main` at one moment, numbered and packed | People who can write to this repository |
| The live catalogue | The one catalogue that was put live | Everyone who uses Teach |

The live catalogue is at `https://lumorahq.xyz/teach-templates/index.json`.

## Publish

1. **Accept templates** as pull requests, as often as you like.
2. **Prepare.** Under Actions, run **Prepare a catalogue**. It checks every template, compares them with
   the live catalogue and makes a draft release, such as `catalogue-4`. If nothing changed, it stops.
3. **Look at the draft** under Releases. It shows what is new, changed or removed, with pictures.
   Download the zips of the new and changed ones, put them in Teach's Templates folder and write on them.
4. **Put it live.** Run **Put a catalogue live** and give the number. It checks the files again, waits for
   approval if the repository asks for it, and puts them online. It can take ten minutes or so to be seen
   everywhere.

Only step 4 changes what Teach is given. Pressing Publish on the release page does not.

If something in the draft is wrong, delete the draft and prepare another.

### Hold one back, or take one away

**Prepare a catalogue** has two boxes, for folder names separated by spaces:

- **Hold** keeps a template as it is in the live catalogue. A new one is left out. Use it when `main` has
  something that is not ready.
- **Remove** takes a live template away. Deleting its folder is not enough: preparing stops until you name
  it here, so that nothing disappears by accident.

## Go back

Run **Put a catalogue live** with an older number. Nothing is made again: the same files go online as
before. Then fix `main` and publish a new catalogue. Its number is always higher than any before it.

## What is in a catalogue

`index.json` has the catalogue's number and, for each template, its details, its zip and its picture, each
with a SHA-256. A file is named for what is in it, so a file never changes under a name that is in use. The
files of the catalogue before stay online, for anyone whose list is a few minutes old.

## What Teach must do

Teach does not read catalogues yet. When it does:

- **Read only the live address.** Never GitHub's `main`, and never a release directly.
- **Check every zip** against its size and SHA-256, and open nothing that differs.
- **Leave out what it cannot read:** a list whose `version` is newer, or a template whose `formatVersion`
  is.
- **Never change what someone has.** A page made from a template is theirs, and so is a template they
  added. A new version is offered, not put in its place, and one that was taken away stays with those who
  have it.
- **Keep the last good list,** so that no network, or a bad answer, only means nothing new.
- **Send nothing about the person.** It asks for files, and no more.

## Setting up the repository

Once, by someone who owns it:

1. Settings › Pages: set the source to **GitHub Actions**.
2. Settings › Environments › `github-pages`: name the **required reviewers**, and allow only `main`.
3. Settings › General › Releases: turn on **release immutability**, so that a published catalogue cannot be
   changed.
4. Settings › Rules: for `main`, require a pull request and the **check** to pass.
