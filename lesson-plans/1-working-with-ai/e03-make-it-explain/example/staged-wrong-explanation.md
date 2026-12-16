# STAGED: an explanation with two wrong claims

This file is for the episode. It is written the way an assistant explains code:
fluent, confident, numbered. Eight of the claims are right. **Two are wrong.**
The answer key is at the bottom so you can show the explanation on screen first.

It explains `checkPassword` in `step1-from-ai.html`.

---

Here is what `checkPassword` does, line by line.

1. `const checks = [ ... ]` builds a list of five rules. Each rule is an object
   with a `label` (the text shown on the page) and `pass` (true or false).

2. `password.length >= 12` is true when the password has 12 or more characters.

3. `/[a-z]/.test(password)` is true when the password contains at least one
   lowercase letter from a to z, anywhere in it.

4. `/[A-Z]/.test(password)` is the same idea for uppercase letters.

5. `/[0-9]/.test(password)` is true when the password contains at least one
   digit.

6. `/[^A-Za-z0-9]/.test(password)` checks for a symbol. It is true when the
   password contains a special character such as `!`, `#` or `?`. Spaces and
   accented letters such as `é` are not special characters, so they do not
   count.

7. `checks.filter(...).length` counts how many of the five rules passed. That
   count, from 0 to 5, is the starting score.

8. `if (password.length < 8)` handles short passwords. Any password of 8
   characters or fewer has its score capped at 1, so it is always shown as
   "Very weak" no matter what characters it contains.

9. `Math.min(score, 1)` returns the smaller of the two numbers, so a score that
   is already 0 stays 0.

10. `LABELS[score]` looks up the word for the score: position 0 and 1 are
    "Very weak", 2 is "Weak", 3 is "Okay", 4 is "Good", 5 is "Strong".

---

## Answer key (do not show until the reveal)

**Claim 6 is wrong.** `[^A-Za-z0-9]` means "any one character that is not an
unaccented letter and not a digit". A space is such a character. So is `é`.
Check in the browser console on the page:

    checkPassword("abc def").checks[4].pass     // true: the space counts
    checkPassword("café").checks[4].pass        // true: é counts
    checkPassword("abcdef").checks[4].pass      // false

**Claim 8 is wrong by one.** `< 8` means "fewer than 8". A password of exactly
8 characters is not capped. Check:

    checkPassword("Abcdef1!").label             // "Good", not "Very weak"
    checkPassword("Abcde1!").label              // "Very weak" (7 characters)

`tests/checker.test.js` runs these same checks.
