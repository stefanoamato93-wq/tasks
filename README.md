# Tasks

My own task list, shaped like GoodTask: categories (lists), due dates, repeating tasks, sub-tasks. Dark mode only. Add tasks by voice with Siri on iPhone; they appear live on the web app (Windows + iPhone).

**Rule: every edit to this app must be documented in this README in the same change.**

- Live: https://stefanoamato93-wq.github.io/tasks/
- Repo: `stefanoamato93-wq/tasks` (branch `main`, GitHub Pages)
- Files: `index.html` (whole app, Firebase config inline), icons + `manifest.webmanifest`.

## Icons (v73, 8 Dec 2026)

No emoji anywhere. Simple line SVG icons, same style as Expense Tracker v2 / Patagonia / Calendar v2.0 (24x24, stroke 1.7, `currentColor`), in one `IC` map at the top of the module script. Static buttons carry `data-ic="name"` and are filled at start. v74 adds the header buttons (menu, select, search magnifier). Used in: bottom bar (today, cal, list, check, menu), side list views (Oggi, Domani, Lunedi prossimo, Calendario, Tutti, Completati, Carico per giorno), Modifica elenchi (edit), Elimina vecchi / tutti (trash), category picker groups (work, home), note marker on a task row (note) and the repeat label in the task sheet (repeat). Typographic marks (check, cross, arrows) stay as text. The search placeholder is plain text.

## Data
Firebase Realtime Database, project `groceries-d6616` (same as gym/grocery/calendar), node `taskApp`:

`taskApp/tasks/{id}`:

| Field | Meaning |
|---|---|
| `title` | text |
| `done` | bool |
| `doneAt` | ms, when closed |
| `list` | category name; empty = "Inbox" |
| `due` | `YYYY-MM-DD` = all day; `YYYY-MM-DDTHH:MM` = with time. A time of exactly 00:00 counts as all day. `dueDate` also reads the Italian Shortcuts text format (`1 nov 2026, 14:00`). |
| `repeat` | `{ freq: day/week/month/year, every: n, days?: [0-6, 0 = Sunday] (week only), mdays?: [1-31] (month only) }` or empty. "Giorni lavorativi" = `{ freq: week, every: 1, days: [1,2,3,4,5] }`. `nextOcc` finds the next date; a month day past the month's end (31 in November) falls on the last day. Plain monthly repeats clamp too (31 Jan -> 28 Feb). |
| `lastDone` | ms, last time a repeating task was ticked |
| `notes` | text; **sub-tasks live here** in GoodTask's format, one per line: `- [ ] text` / `- [x] text` (`parseNotes` / `buildNotes`) |
| `source` | `web` / `siri` / `goodtask` (not shown in the UI) |
| `created` | server timestamp |

`taskApp/lists/{key}`: `{ name, color, order }` (key = name with `. # $ [ ] /` replaced by `_`). Lists without an entry get a palette colour by name hash; lists without `order` sort after, by name.
`taskApp/history/{taskId}_{ms}`: `{ id, title, list, at, rep }`, one entry per completion (v87). Written on every tick (one-off and repeat), removed by the toast's Annulla. Kept when a completed task is deleted, so the Storico survives Elimina vecchi / tutti. On load, completed tasks with `doneAt` and the `lastDone` of repeats are copied in if missing (backfill), so history starts from what was already there. `histValid` hides entries a shake-undo reverted.

`taskApp/settings`: `{ defaultList }` (falls back to `1 Urg And Imp`).

**New tasks without `created`** (Siri, anything saved outside the app) get stamped on first sight: `created`, plus `list` = default list and `due` = today when missing (not for `source: goodtask`). So a Siri task lands in the default list for the day the app first sees it.

**No sign-in.** Anyone with the URL can read/write, like the gym app. Do not store anything sensitive.
The node is open in the RTDB rules: `"taskApp": { ".read": true, ".write": true }`.

## Features
- **Views** (sidebar on computer, bottom bar on phone): Oggi, Domani (due tomorrow + repeats falling tomorrow, grouped by category), Calendario, Tutti, Completati, then the categories. Category names in the sidebar wrap instead of being cut (sidebar 220-320 px wide). The task sheet keeps the title and **Fatto** in a sticky header at the top. Last view is remembered (`localStorage.tasksView`).
- **Day bar in Oggi:** ‹ › arrows (and swipe left/right on phone) move to another day; "Oggi" jumps back. Today shows due + late tasks; another day shows tasks due that day plus future repeats falling on it (tick disabled). Quick add uses the shown day.
- **Delete:** red ✕ on every task deletes at once; the toast offers "Annulla" for 3 s. Same for the sheet's Elimina and for "Elimina tutti" in Completati (that one still asks once, since it is bulk).
- **Oggi / Tutti** are grouped by category (name + colour dot + count), in the user's order. **A single category** is grouped by day (In ritardo, then one header per day, then Senza data). Group headers collapse (state in `localStorage.tasksCollapsed`).
- **Search** box (🔍) searches title, notes and category across all tasks, open and completed, grouped by category.
- **Quick add** goes to the default category (`settings.defaultList`, falls back to `1 Urg And Imp`; no UI to change it) due today; inside a category it goes to that category; in Oggi it uses the shown day; in the calendar the selected day. **Phone:** no box at the top, the round + opens it above the keyboard and it stays open for several tasks (closes on tap elsewhere). **Computer:** box stays at the top for speed; press **N** to jump into it. On the phone a new task always goes to the default category (Urg / Imp) due today, whatever view or day is open (v57).
- **Task sheet** (tap a task; every change saves at once): title; date with Oggi / Domani / Nessuna and −/+1 giorno, settimana, mese, plus date/time pickers; category chips; repeat chips (Mai, ogni giorno/settimana/mese/anno) plus "Personalizza: ogni N unità"; sub-tasks (tick, rename, remove, add, plus a "✓ Tutte fatte" / "○ Tutte da fare" button by the heading when there are 2+); notes; Duplica; Elimina.
- **+1D / +1W shortcuts** (`moveTomorrow`, `moveNextWeek`): computer has "+1D" and "+1W" buttons on every row (they replace the old category button; right-click a row still opens Sposta). Future repeats show +1D / +1W too, acting on the real task. +1W moves the task 7 days on from its own date if in the future, else from today; work tasks landing on a weekend go to Monday. Phone swipe left shows **+1 | Sposta | Elimina** (72 px each, 216 px open). "+1"/"+1D" phone swipe left shows **+1 | Sposta | Elimina** (72 px each, 216 px open). It moves the task one day on from its own date when that date is in the future (Domani -> day after tomorrow, and so on), otherwise to tomorrow from today (late or undated tasks); keeps the time. Work tasks (Lavoro lists: Startup Routines, the 4 matrix lists, Awaiting, End, and lists with `group: "work"`, see `isWorkList`) skip Saturday and Sunday, so Friday -> Monday. Annulla toast for 3 s.
- **Drag & drop** (computer): drag a task onto a category in the sidebar, onto a category header, or onto a calendar day.
- **Categories:** "✏️ Modifica elenchi" in the sidebar: ↑/↓ reorder, ✎ rename (updates every task in it, and the default if it was the default), tap the dot to change colour (centred swatch picker + "Altro colore"; the native picker alone opened off-screen), + Nuovo.
- **Calendar** opens on the current week: a rolling 6-week grid from this Monday; ‹ › (or swipe) move 4 weeks; past days are dimmed.
- **Completed** tasks are hidden from every view except "Completati", which has "Elimina tutti" and "Elimina vecchi (n)" with an age picker (> 1 giorno, 3 giorni, 1/2 settimane, 1/3/6 mesi, 1 anno; default 1 settimana, remembered in `localStorage.tasksOldAge`). It deletes only tasks completed before that age, or with no completion time; asks once, 3 s Annulla.
- **Storico** (v87, charts only since v88; sidebar below Carico per giorno): tasks per day over a chosen period, past and future. Past days count completed tasks (`taskApp/history`), today and later count open tasks incl. repeats and late ones (`occurrencesBetween`, future bars lighter). Periods: last 7 / 14 days, last month / 3 months / year, all the past; next 7 / 14 days, next month, next 3 months; 14 days or 1 month before and after; own dates. Filters: category, type (ripetuti / singoli), Escludi weekend (drops Saturdays and Sundays from every chart and from the averages), text. Charts: per day as stacked bars up to 31 days; above 31 days a smooth stacked area chart (SVG, monotone cubic curves, drawArea), one point per day up to 120 days, per week above; future part shaded, dashed line on today, hover shows the day's total and categories, click opens the day, per category, average per weekday, repeating vs one-off, key numbers (total, average, busiest day, empty days). No task list. Filters remembered in `localStorage.tasksHist`.
- **Repeating tasks:** ticking moves the due date to the next occurrence (skipping past dates) and resets sub-tasks. The calendar also shows future repeats (tick disabled there).
- **Sub-tasks** show as "☑ 2/5" on the task; tap to open them inline with round ticks and a "+ sotto-task" field.

## Siri Shortcut "Aggiungi task"
1. Richiedi input ("Che task?").
2. URL action: `https://groceries-d6616-default-rtdb.europe-west1.firebasedatabase.app/taskApp/tasks.json` (use a separate URL action; the URL slot of Ottieni contenuti often refuses a paste).
3. Ottieni contenuti dell'URL: POST, JSON body `title` = Richiedi input, `done` = false, `source` = `siri`. Optional `list`, `due`.

## Import from GoodTask (Apple Reminders) - Shortcut "Importa GoodTask"
Trova promemoria (Non è completato) -> Ripeti con ognuno -> URL + Ottieni contenuti (POST JSON): `title` = Elemento ripetizione, `list` = Elemento ripetizione > Elenco, `due` = > Data di scadenza, `notes` = > Note, `done` = false, `source` = `goodtask`.
Needs iPhone Settings > App > Comandi > Avanzate > "Consenti condivisione grandi quantità di dati". Run once (each run adds everything again).
Shortcuts cannot read a reminder's repeat rule, so repeats are set by hand in the app.
31 Oct 2026: the first full import sent dates as Italian text with the title stuck on (`1 nov 2026, 00:00Affitto`); all 184 were rewritten once to `YYYY-MM-DD[THH:MM]`.

## Email alerts (v78, 19 Dec 2026)
In the task sheet, under the date: "Avviso mail se non fatta alle" + a time. Saves `alert: "HH:MM"` on the task (Togli clears it). Works with the PC off:
- **Since 19 Dec 2026 evening the alerts run in Google Apps Script** (`alerts/apps-script.gs`, project on script.google.com in stefanoamato93@gmail.com), with a time trigger every 5 min made by its `setup()` function. It sends with MailApp (no app password). Reason: GitHub's `*/5` schedule ran only once, 4 hours late, so the 17:00 alert on 19 Dec never fired. To change the script, edit the file here and paste it again into the Apps Script project.
- `.github/workflows/alerts.yml` is now manual only (Run workflow), as a backup. It calls `.github/alerts/send_alerts.py`, same logic in Python with SMTP.
- Both scripts read `taskApp/tasks` over REST. A task that is not done, with `alert` set, whose due day (Europe/Rome) is today and past the alert time, or already past, gets one mail from `stefanoamato93@gmail.com` to `ALERT_TO` (same Gmail). Then it writes `alertSent: "<due day>"`, so each due day mails once. Undated tasks count as due every day. A repeating task mails again on its next date. Changing the alert time clears `alertSent`.
- The GitHub backup needs the repo secret `GMAIL_APP_PASSWORD` (set 19 Dec 2026).

`taskApp/tasks/{id}` extra fields: `alert` (HH:MM), `alertSent` (YYYY-MM-DD).

## Changelog
- v92 (28 Dec 2026): Storico 'Escludi weekend' checkbox (remembered) removes Sat/Sun days and their tasks from all charts and numbers. Header label v92.
- v91 (28 Dec 2026): 'oggi' label on the area chart no longer cut at the right edge. Header label v91.
- v90 (28 Dec 2026): area chart without layer outlines (cleaner where a category is zero), edge date labels no longer cut, note says 'zona scura' for the future part. Header label v90.
- v89 (28 Dec 2026): Storico per-day chart becomes a smooth stacked area chart above 31 days (per week above 120 days), with hover tooltip, today line and shaded future. Header label v89.
- v88 (28 Dec 2026): Storico shows charts only (per day, per category, per weekday, ripetuti/singoli, numbers), no task list. Period menu adds future (next 7 / 14 days, next month, next 3 months) and before+after ranges; future counts open tasks incl. repeats. Header label v88.
- v87 (28 Dec 2026): Storico view (history of completed tasks per day, past dates, filters on period/category/type/text, chart + day list). New node `taskApp/history` logs every completion, backfilled from existing `doneAt` / `lastDone`. Header label v87.
- v86 (28 Dec 2026): tasks inside each calendar day are ordered like the sidebar lists (Start of Day, Startup Routines, Urg / Imp ... End of Day; `allLists()` order), then by time. Before they were by time only. Header label v86.
- v85 (28 Dec 2026): bulk select works in Calendario. In select mode a tap on a task chip selects it (a future repeat copy selects its real task) instead of opening it; a tap on the day itself selects/unselects all the real tasks of that day. Selected chips get a white outline, the others fade. The bulk bar (incl. Rientro) then acts on them. Header label v85.
- v84 (28 Dec 2026): "Rientro" = move to the first day that is not OOO (counted from the task's own day if later than today, else from today; work tasks also skip weekends; time kept, "Annulla"). On rows it shows (teal) only when OOO days are in the way, i.e. when it differs from +1D. Also in the bulk bar (after +1 sett) and in the task editor (full-width button above ±1 sett). Header label v84.
- v83 (28 Dec 2026): Calendario has a "Tutti" toggle (next to OOO). Off = compact view (3 tasks per day + "+N"). On = every open task of the day stacked as a coloured chip (time first if set, title on up to 2 lines, count next to the day number); tap a chip to open the task, drag it onto another day to move it; future repeat copies are a bit faded and not draggable. The choice is kept on the device (localStorage `tasksCalStacked`). Header label v83.
- v82 (28 Dec 2026): OOO days also come from the Calendar app (read live from `travelCalendar/days/{date}.ferie`, cached in localStorage `tasksFerie`) and from Italian national holidays (same list as the Calendar app, incl. 12-07 Sant'Ambrogio, Easter + Pasquetta computed). Those days show a teal tag with "Ferie" or the holiday name; days marked by hand keep the purple "OOO" tag. Tapping an automatic day in OOO mode only shows a toast (change it in the Calendar app). Header label v82.
- v81 (28 Dec 2026): OOO days. Calendar has an "OOO" button: in OOO mode a tap on a day marks/unmarks it (striped cell, purple OOO tag), saved in `taskApp/settings/ooo/{YYYY-MM-DD}: true`. "Sposta task" moves every open WORK task dated on an OOO day: one-off tasks to the next working day that is not OOO, repeating tasks to their next occurrence not on an OOO day (time kept, "Annulla" undoes). Life tasks are never moved. Future repeat copies of work tasks are hidden on OOO days; +1 and +1W skip OOO days for work tasks. The calendar now always opens on the current week. Header label v81.
- v80 (22 Dec 2026): the bulk bar has a "Data…" button (after Dom). It opens the calendar; the picked date goes to every selected task, keeping any set time, with "Annulla". The native date input lies invisible over the button (`#bulkDate`). Header label v80.
- v79 (20 Dec 2026): changing day (arrows or swipe) slides the list in fast, 160 ms: next day from the right, previous from the left. Header label v79.
- v78b (19 Dec 2026, evening): alerts moved to Google Apps Script; the GitHub schedule is off (manual backup only).
- v78 (19 Dec 2026): email alerts (see "Email alerts"). Header label v78.
- v72 (8 Dec 2026): Sab and Dom buttons added after Ven, in the task sheet's Data section and in the bulk bar. They move the task to the next Saturday / Sunday after today, keeping any set time. Header label v72.
- v71 (7 Dec 2026): the bulk bar's single Lunedì button is replaced by Lun Mar Mer Gio Ven, the same as the task sheet. Each moves every selected task to the next such day after today, keeping any set time, with "Annulla". Header label v71.
- v70 (6 Dec 2026): on the phone, scrolling the search results no longer clears the search. Only a real tap outside the search box, results or open task clears it (click instead of pointerdown). Header label v70.
- v69 (4 Dec 2026): in the task sheet's Data section, the old Lunedì / Venerdì buttons are replaced by a row Lun Mar Mer Gio Ven. Each moves the task to the next such day after today (on a Tuesday, "Mar" means next Tuesday), keeping any set time. Header label v69.
- v68 (4 Dec 2026): the task sheet's Ripeti section always shows the weekday buttons (lun ... dom) when the task does not repeat or repeats weekly. Tapping a day on a non-repeating task turns on a weekly repeat on that day; tap more days to add them (lun-ven = Giorni lavorativi). Hidden for daily, monthly and yearly repeats. Header label v68.
- v67 (3 Dec 2026): a typed sub-task is also added when its box loses focus, so the iPhone keyboard's ✓ / Fatto button adds it (before, only Enter did). Applies to the task sheet box (`addNewSub`) and the inline "+ sotto-task" box. Header label v67.
- v66 (3 Dec 2026): one button sets all sub-tasks done ("✓ Tutte fatte") or, when all are done, all back to do ("○ Tutte da fare"). In the task sheet it sits next to the Sotto-task heading; in the inline list under a task it sits under the add field. Shown only with 2+ sub-tasks. Annulla for 3 s (`setAllSubs`). Header label v66.
- v65 (26 Nov 2026): on future repeats, +1D / +1W line up with the other rows (hidden placeholder where the delete button sits). Header version label (`<span class="ver">` in index.html) bumped to v65; bump it on every version.
- v64 (26 Nov 2026): future repeats (grey copies of repeating tasks on later days) also show +1D / +1W on the computer; they move the real task.
- v63 (26 Nov 2026): computer rows get +1D and +1W buttons; +1W replaces the category button (right-click still moves category).
- v62 (24 Nov 2026): "+1" counts from the task's own date when it is in the future (Domani page -> day after tomorrow); late tasks still go to tomorrow.
- v61 (18 Nov 2026): the old-completed delete gets an age picker (1 day to 1 year) and shows how many tasks it will delete.
- v60 (18 Nov 2026): Completati gets a "Più vecchi di 1 settimana" button that deletes only tasks completed more than 7 days ago.
- v77 (10 Dec 2026): phone task sheet is compact so date, Pesante, category and repeat fit on one screen without scrolling. Date buttons in tight grids (Pesante now sits in the Oggi / Domani / Nessuna row, also on the computer), category tiles 3 per row and 34 px tall, matrix 2 x 2 without the axis words, repeat buttons 3 per row. On the phone, the weekday picker shows only for a weekly repeat, and the "Personalizza" row and repeat label only once a repeat is on. Computer layout unchanged.
- v76 (10 Dec 2026): phone rows show the **+1D** and **+1W** buttons too (small outlined buttons at the right of each row, also on future repeats). Swipe stays **+1 | Sposta | Elimina**. (v75 had put +1W in the swipe instead; Stefano wanted buttons, so v76 undoes that.)
- v59 (16 Nov 2026): "+1" shortcut on each task (computer row button, phone swipe) moves it to tomorrow; work tasks go to the next working day (no weekends).
- v58 (10 Nov 2026): phone: tapping the keyboard's check (it only closes the keyboard) now saves the typed task to Urg / Imp, due today, with an Annulla toast; before, the text was lost.
- v57 (10 Nov 2026): phone: a new task always lands in Urg / Imp, due today, from any view or day.
- v56 (5 Nov 2026): phone: the add box shows at the top of the screen (not low near the + button); the task sheet fills the whole screen; after adding, closing the sheet goes back to the list (computer still returns to the add box).
- v54 (3 Nov 2026): 'Pesante' (heavy) flag on a task (field heavy: true); button in the editor under the date, orange tag in the list.
- v53 (3 Nov 2026): inside every group (category, day, search) tasks are sorted A-Z by name.
- v52 (3 Nov 2026): sub-tasks reorder by dragging the handle (mouse and finger); drop a task onto another (phone: hold 0.5 s, then drag) to make it a sub-task, after a confirm, with undo; matrix tiles show only the list name; Enter in the sub-task box never closes the task page.
- v51 (3 Nov 2026): computer: sidebar uses the full screen height (zoom .8 made it stop early and scroll).
- v50 (3 Nov 2026): computer: task sheet in 2 columns (date, repeat, sub-tasks, notes left; categories right) so nothing needs scrolling; categories in the sidebar can be reordered by drag and drop.
- v49 (3 Nov 2026): computer: task sheet wider and taller, Lavoro and Vita categories side by side so they fit without scrolling.
- v48 (3 Nov 2026): category tiles use each list's own colour; every tile (matrix, Lavoro, Vita, Altri) has the same size, 2 per row, lined up with the matrix.
- v47 (3 Nov 2026): after adding a task, closing its sheet puts the cursor back in the add box; the sheet always opens scrolled to the top; the 4 Urg/Imp squares have no icons, each has its own colour (red, blue, amber, grey) and a bigger tap area.
- v46 (3 Nov 2026): lists have a group (Lavoro / Vita) saved in taskApp/lists/{key}/group. A new list asks Lavoro or Vita; the category picker puts it there. Raf 1:1 set to Lavoro. Search clears itself when you tap anywhere outside the search box, results or the open task.
- v45 (3 Nov 2026): computer shortcuts on the open task sheet (also right after adding) or on the bulk selection: Shift + "+" = +1 day, Shift + "-" = −1 day, Shift + Canc (or Backspace) = delete. All with "Annulla". Italian layout handled (Shift gives `*` / `_`). Ignored while typing in notes, search, add box or sub-tasks.
- v44 (3 Nov 2026): computer: Enter closes the task sheet (type, Enter = add + open sheet, Enter again = close). Not inside notes or while typing a sub-task.
- v43 (3 Nov 2026): adding a task (phone and computer) saves it and opens its sheet at once, to set date, category, repeat (`openWhenReady`). Bulk mode: ☑ in the header (Esc or Chiudi to leave); tap tasks to select, "Tutti" selects the current view; bar actions Fatto, Oggi, Domani, +1 g, +1 sett, Lunedì, Senza data, Categoria…, Ripeti…, Elimina. One write per action, with "Annulla" (`bulkUpdate`). Category picker: every category is a same-size tile (min 46 px, grid), so the non-matrix ones are easy to tap.
- v41 (2 Nov 2026): category picker (editor and Sposta, `buildCatPicker`) grouped as 💼 Lavoro (Startup Routines; the 4 urgent/important lists as a 2x2 matrix: 🔥 Fai ora, 📅 Pianifica, 👥 Delega, 💤 Dopo; Awaiting, End) and 🏠 Vita (Start of Day, Todo, House, End of Day); unmapped lists go in Altri.
- v19 (31 Oct 2026): move a task to another category from any view: phone swipe left shows **Sposta** next to Elimina; computer has a ⇄ button and right-click; drag now drops on the whole group (header or its tasks), not just the header. `openMove()` picker; moves offer Annulla.
- v18 (31 Oct 2026): removed all haptics (`haptic`, `hapticTrigger`): they did not work on Stefano's iPhone and the overlay caused the tap-anywhere bug. The tick animation stays.
- v17 (31 Oct 2026): BUG FIX: on iPhone any tap on a task ticked it. The haptic overlay label was absolute but its circle was not `position:relative` (detached element, no computed style), so the label covered the whole row. Now `.ring` is `position:relative; overflow:hidden` and `hapticTrigger` always pins the parent. Ticking now shows the fill with a small pop and a strike-through for ~0.4 s before the task moves. Chart: bars now scale inside a fixed bar area (labels outside), so 38 and 33 no longer look the same.
- v16 (31 Oct 2026): "📊 Carico per giorno" view (sidebar, below the categories): bar chart of open tasks per day for the next 21 days plus an "In ritardo" bar, bars stacked by category colour, repeats included; tap a bar to open that day. Tapping a calendar day now opens that day's page (`openDay`). Day bar: the "Oggi" button moved to the left and only fades in/out, so ‹ › stay put and can be tapped repeatedly.
- v15 (31 Oct 2026): future-repeat circles look like the others (were dimmed); tapping one shows a toast instead of ticking. Task sheet date buttons add "Lunedì" / "Venerdì" = next Monday / Friday after today, keeping the time.
- v14 (31 Oct 2026): repeat marker on task rows is a small grey "↻" text instead of the 🔁 emoji; future repeats just say "ripetizione futura".
- v13 (31 Oct 2026): iPhone haptics fixed. A programmatic click on a hidden switch no longer ticks; Safari only ticks on a real tap on an `<input switch>`. `hapticTrigger(el)` lays an invisible switch label over: the round tick, "Aggiungi", the + button and the red "Elimina". Limits: the keyboard's Invio key and the full swipe cannot tick on iPhone (not taps); Android still vibrates via `navigator.vibrate`.
- v12 (31 Oct 2026): phone: after adding, the keyboard closes; haptic tick on add and when a swipe crosses the full-delete point (60% of the row; letting go there deletes, with undo). `haptic()` uses `navigator.vibrate` (Android) or the iOS 18 hidden `<input switch>` trick (iPhone Safari). Day swipes no longer start on a task row in either direction (rows are for delete); the date bar is sticky at the top on phone so days can always be swiped there, or on empty space, or with ‹ ›.
- v11 (31 Oct 2026): phone delete is now swipe-left on a task to show a red "Elimina", tap it to confirm (still with undo). The one-tap ✕ stays on computer only. A row swipe does not change the day; swipe on empty space or headers for that. Row markup: `li > .rowInner (ring, body, ✕) + .swipeDel`.
- v10 (31 Oct 2026): on computer the lists sidebar is sticky (follows the scroll; scrolls on its own if taller than the window).
- v9 (31 Oct 2026): finer repeats: Giorni lavorativi, weekly on chosen weekdays, monthly on chosen days of the month (works with "ogni N"); month-end clamp fix.
- v8 (31 Oct 2026): Domani view, sidebar names wrap, Fatto moved to a sticky header in the task sheet.
- v7 (31 Oct 2026): removed the star / default-list UI and the hint under the add box; phone add only via the + button; N shortcut on computer; undo toast 3 s.
- v6 (31 Oct 2026): red ✕ delete with undo, colour picker on screen, calendar starts on the current week, removed Programmati, day arrows + swipe in Oggi, fixed the Completati "Elimina tutti" bar.
- v5 (31 Oct 2026): dark mode, GoodTask-like layout (category groups, round ticks, bottom bar on phone), task sheet with quick date/category/repeat/duplicate, drag & drop, rename/reorder/default categories, separate Completati view with "Elimina tutti", search, per-day groups inside a category, new tasks and Siri default to the ★ category for today. Removed the Siri setup panel.
- v4 (31 Oct 2026): list colours, calendar view, sub-tasks from notes, reads Italian Shortcuts dates.
- v3 (31 Oct 2026): lists sidebar, due dates with groups, repeating tasks, notes, edit sheet.
- v2 (31 Oct 2026): removed sign-in. Moved to Realtime Database (`groceries-d6616`, node `taskApp`).
- v1 (31 Oct 2026): MVP with Google sign-in (Firestore).
