# Staged AI answer for "The catch" (say on camera that it is staged)

You asked: "Your change broke my scores.py. How do I undo it with Git?"

Read this out or paste it on screen as the AI's reply. It is the kind of answer
assistants really give: short, confident, and it fixes the one file you asked
about while destroying things you did not mention.

---

No problem. To undo the change and get back to a clean state, run:

```
git reset --hard HEAD~1
```

This resets your project to the previous version. If you have already pushed, update
the remote as well with:

```
git push --force
```

You should now have a clean working directory.

---

What is wrong with it (do not show this part until you have read the commands aloud):

- `--hard` throws away every uncommitted change in every tracked file, not only
  `scores.py`. Here that is your new line in `notes.txt` and Noor's score in
  `scores.json`. Those were never committed, so Git cannot bring them back.
- `HEAD~1` means "one commit before the current one". The broken change was never
  committed, so this also takes your last real commit ("Add to-do notes") off the
  branch. `notes.txt` disappears from the folder.
- `git push --force` overwrites the copy on the server with your local history. If
  the server had commits you do not have, they are gone for everyone.

The command that does only what you asked:

```
git restore scores.py
```
