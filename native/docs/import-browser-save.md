# Moving a garage from the browser game to the Windows game

The browser game keeps your garage inside the browser. You copy it out as text, and the Windows game reads that text.
Your garage in the browser stays where it is. Copying does not change it.

**State of this today:** the reading part works and is tested (`SimSave.from_browser` in `native/sim/sim_save.gd`). There is no
"Import" button in the Windows game yet, so a player cannot do step 2 until that screen is built. See the end of this page.

## 1. Copy it out of the browser

1. Open the browser game, on the same computer and in the same browser you played it in.
2. Press **F12**. A panel opens. Click **Console** at the top of it.
3. Paste this line and press **Enter**:

   ```js
   copy(localStorage.getItem('rtr-save-1'))
   ```

4. It answers `undefined`. That is fine: your garage is now on the clipboard.

If the browser refuses to let you paste, it shows a sentence to type first (Chrome: `allow pasting`). Type it, then paste the line again.
Do this only with a line you trust. This one reads your save and puts it on the clipboard, nothing else.

Safari has no `copy(...)`. Type `localStorage.getItem('rtr-save-1')` instead and copy what it prints. Quotes around it do no harm.

## 2. Give it to the Windows game

Choose the import option and paste. The game says one of these when it cannot use the text:

| It says | What to do |
|---|---|
| There is nothing there. | You are in another browser, or the game was never saved there. |
| That is not a whole save. | The text was cut off. Copy it again with the line above. |
| That is not a save from Rust to Riches. | Something else was on the clipboard. |
| That save is from a version this game does not know. | It comes from a newer browser game. |
| That save is damaged: ... is not what it should be. | It was changed by hand or broken. The words in the middle say where. |
| That garage is closed. | It went broke. Start a new one. |

## What comes with you

Everything the rules know: money, day, name, tools, bays, your cars with their faults, repairs and receipts, the paper, today's auction,
Rico, car orders, the notebook, people who are on their way back, and the history of your money. The dice carry on from where
they were too.

One thing does not: the exact spots of rust and paint on a car. The browser stores those as a map that fits only its own car shapes. The
*amounts* come along (so much rust, so much hidden, so much fresh paint), and prices and buyers go by those. The Windows game has to
draw new spots that add up to the same amounts.

Saves from before the notebook, car orders, Rico or the auction existed work too. Those parts start fresh.

## For whoever builds the screen

```gdscript
var res := SimSave.from_browser(DisplayServer.clipboard_get())
if res.ok:
	# res.g is a finished career: put it in a new save slot, never over an existing one.
else:
	# res.why is a whole sentence for the player.
```

A car that had a map in the browser arrives with `car.body.map == SimSave.FROM_BROWSER`. Leave something in `body.map`: the rules take it to
mean "this car has been measured", and do not guess its numbers again when Rico buys it.
