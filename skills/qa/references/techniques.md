# Provocations by type of change

Choose by risk. Three well-aimed provocations are worth more than thirty automatic ones.

## How to choose values

- **Groups:** separate the inputs the system should treat the same and test one from each group, including the invalid ones.
- **Boundary:** errors live at the edge. Rule "5 to 500": test 4, 5, 500 and 501.
- **Rule combinations:** when two or more conditions decide the result, build a table with the combinations and test the ones that change the answer.

## Form and field

- Empty, only spaces, space before and after.
- Accents, emoji, quotes, `<b>test</b>` and `'` (does the text appear as typed, without turning into formatting or an error?).
- Very long text, pasted; negative number, zero, decimal with comma and with dot.
- Submit with Enter, double-click fast, go back and forward in the browser, reload after submitting.
- On error: does the message say what to fix, and is what was typed still there?

## List, search and filter

- Zero items, one, exactly one page, one more.
- Filter with no result, combined filter, filter kept when going back.
- Item created, changed or deleted by another person while the list is open.

## API

- No login, expired login, wrong profile.
- Field missing, null, of the wrong type, extra. Broken body.
- A code that does not exist and **a code that exists but belongs to someone else**.
- The same call twice in a row and two at the same time: does the effect happen only once?
- Status, error code and format equal to the contract's. The error does not show internal detail.

## Permission

- Each profile, for each action: view, create, change, delete.
- Open directly by address the screen the menu hides; call directly the API the screen hides.
- Change the record's code in the address or in the request.
- Lose the permission with the screen open; "back" button after logging out.

## Money, numbers and dates

- Cents, rounding, sum of the parts equal to the total, discount larger than the value.
- Is the total recalculated on the server or does it accept what the screen sends?
- Day, month and year rollover, February 29, time zone, deadline at the exact minute.

## State and flow

- Draw the states (open, paid, cancelled...). Test the allowed transitions and try the **forbidden** ones.
- Repeat the action on a record that has already changed (cancel the cancelled).
- Do the effects follow? Stock, balance, e-mail, history: did they happen, only once, and do they revert when the action is undone?
- Stop in the middle: close the tab, drop the network. Does it stay half done?

## Screen

- Loading, empty, error and success. Take the API down: does the screen warn or pretend it worked?
- Phone (375 px), large text, long name.
- Keyboard only: can you reach it, see the focus, trigger it and leave?
- No new console error.

## Integration and background task

- The external service is slow, returns an error, returns empty, responds twice.
- The same notice arrives repeated or out of order.

## Database and migration

- Old data, created before the change, still opens and saves.
- Run the migration on a database with records, not only on an empty one.

## Performance (only when there is risk)

- Volume close to the real one, not three records. Measure and report the number and the conditions; "I found it slow" does not help.
