# Interface

Title, settings, pause and the HUD are usable: open the screens with `ScreenStack`, add `ui/hud.tscn` once.

The interface is a workshop manual that happens to be lit. The world is the picture; the interface is the ink around it.

## Three things that make it ours

1. **The scale.** Menus, sliders, prices, the day and a bolt's torque are all the same instrument: a graduated line and an orange needle. If something has an amount, it gets a scale and not a bar.
2. **The leader line.** Words about a thing in the world hang on a thin line that starts at the thing, as in an exploded drawing. The prompt, the part you point at, the torque ring and the tags all do this.
3. **The cut corner.** 60 degrees, from a hex head. Only things you can press or that float have it. Round corners exist on key caps and nowhere else.

And two materials. **Steel**: flat carbon pages for menus, lists and the HUD. **Paper**: ivory sheets for what would really be paper (clipboard, notebook, orders, books, letters, receipts). The office computer is the one exception: eighty columns on a paper-white tube, about 1994, with no color at all.

## Rules

- One orange button on a screen: the thing you most likely want. Orange means "you can do this now" and never decorates.
- Shape before color. Proven is a filled octagon with a cross, suspected a hollow diamond with a question mark, fine a check.
- One thing is lit at a time. Mouse, keys and controller share the same light: pointing at something focuses it.
- Buttons say what happens, with the number in it: "Offer $1,850", not "Confirm".
- Sentence case. Short sentences. American English. Dollars without cents. No middle dots, no all-caps labels, no emoji.
- Text that does not fit can be read on with up and down, page up and page down, or the right stick. Lists follow the light by themselves.
- A disabled thing says why, next to it. Buttons that refuse still take focus where the reason would otherwise be hidden (the shop, the parts counter): they send `refused`.
- Movement of 120 to 220 ms, only to show where something came from. None at all with "Less motion".

## Tokens (`ui/kit/look.gd`)

| Name | Value | For |
| --- | --- | --- |
| CARBON, GRAPHITE, GUNMETAL, STEEL | #101214, #1B1E22, #292E34, #3D444C | page, dialog, lit row and plain button, hairlines |
| IVORY, SILVER | #F1EFE9, #A2ABB5 | text, second text |
| ORANGE | #E87832 | the thing you can do now. Text on it is CARBON |
| GREEN | #73AE89 | fine, profit |
| RED, RED_TEXT | #D35F5F, #E68484 | marks and fills; words |
| PAPER, INK, INK_SOFT | #EAE6DC, #16181B, #565B60 | documents |
| INK_ORANGE, INK_GREEN, INK_RED | #98410D, #2C6645, #A43034 | the same meanings on paper |

Contrast, lowest first: INK_SOFT on a chosen paper row 4.6, ORANGE on GUNMETAL 4.7, RED_TEXT on GUNMETAL 5.2, INK_ORANGE on paper 5.4, SILVER on GUNMETAL 5.9, CARBON on ORANGE 6.4, IVORY on CARBON 16.3. Only disabled words are below 4.5 (3.6), and the reason next to them is not.

Space: 8, 16, 24, 32, 48, 64, 96. Type, in pixels at 1080p:

| Size | Name | Face |
| --- | --- | --- |
| 19 | Small | Inter |
| 22 | Body, Strong, Figure | Inter; IBM Plex Mono for money and measurements |
| 26 | Lead | Inter |
| 30 | Sub, buttons | Barlow Condensed SemiBold |
| 42, 60, 96 | Head, Title, Huge | Barlow Condensed SemiBold |

Hex Sign (`assets/ui/fonts/hex_sign.ttf`) is the lettering of the logo as a font: capitals, digits and a few marks. It is ours, so signs in the world may use it.

Everything is laid out for 1920x1080 units and must survive 1371x771 (1.4 scale, or a small window). `Screen.tight()` is true below 1560.

## Pieces (`ui/kit/`)

`Kit` has short makers for everything (`text`, `row`, `col`, `button`, `line_button`, `pair`, `state_line`, `scroll`, `hints`). Whole controls: `GaugeMenu`, `OptionRow`, `Tabs`, `PriceScale`, `KeyGlyph`, `Pips`, `ShopSign`, `CutBox`. Anything that can be focused has a meta `key`; `refresh` uses it to keep your place, and meta `first` marks what is lit on opening.

## Connecting a screen

```gdscript
stack.show_screen("clipboard", data)      # opens over the one below, which waits
stack.refresh("clipboard", data)          # newer facts, same place lit
stack.close_top()
var yes: bool = await stack.ask({"title": ..., "text": ..., "yes": ..., "no": ..., "danger": false})
stack.action.connect(func(screen, id, data): ...)
```

A screen never closes itself. It says `back` (Escape or B) and waits for you. Keys marked * are optional. Money is a number, hours are hours.

### Before and around the game

| Screen | Data | Actions |
| --- | --- | --- |
| title | save {name, day, cash, cars}, has_saves, version, intro* (plays the logo and "press any key") | continue, new_career, load_career, workshop, settings, credits, exit, ready (the logo is done) |
| new_career | name*, names* (suggestions), money*, options* [{id, name, about, values [[words, value]], value}] | start {name, options {id: value}}, back |
| load_career | saves (as `Saves.list()` gives them), current* | load {id}, delete {id} (already confirmed), show_folder, import, import_paste, back. `import_help: true`* shows the four steps for a garage from the browser game, `import_note`* says in red why it did not work |
| loading | title, text*, progress* (0..1). `set_progress(k)` moves it | none |
| credits | sections* | back |
| confirm | title, text, yes, no ("" makes it a message with one button; Escape then answers yes), danger*, seconds* (answers no by itself), wait_text* | yes, no. Use `stack.ask` |
| settings | tab* | back. Reads, writes and saves `Settings` itself |
| pause | name, day, cash, hours_left, can_save*, why_not*, saved_ago* (seconds), free* | resume, notebook, finances, save, load_career, settings, title, exit |

new_career shows only the options you pass. Two that make sense, both written to `Settings` when it starts: `gameplay/wrench` and `gameplay/hints`. The sample is in `preview_data.gd`.

### In the garage

| Screen | Data | Actions |
| --- | --- | --- |
| toolbox | tools [{id, name, about, icon*, size*, sizes* [..], swatches* [hex, one for each size, "" for none], left*}], current, title* | pick {id, size}, back. Up to 16 tools fit on one wheel, more make pages; the wheel or shoulder buttons change the size (or the page), up and down always the size. Open it while `tool_wheel` is held: letting go takes the tool |
| clipboard | title, miles, mine*, minutes*, can_talk*, notes*, notes_title*, proven, suspected, body, fine, fitted, order*, value, bill, spent* or most* (shapes in the file). Yours: sell* (false hides it), why_sell* (says why instead), work* (false hides it) | talk (seller), sell, work and parts (yours), back |
| parts_catalog | car, cash, systems [[id, name]], system*, part*, parts [{id, name, system, state*, note*, fitted*, grades [{id, name, price, hours, note}]}] | buy {part, grade}, refused, back |
| parts_shelf | car, parts [{id, name, icon*, grade, for, fits*, why*}] | take {id}, catalog, refused, back |
| repair_result | part, car, good, title*, lines [{text, state}], cost, hours, receipt*, next* [{name, state}] | done, test |
| notebook | pages [{model, name, make, kind, line, price, sold, best, habits [{name, how}], slots}], model*, total | back |
| upgrades | tab*, cash, tools [{id, name, about, price, owned*, needs*, icon*}], bays [{name, bays, rent, price, now*, owned*, next*}], lot_price, owns* | buy {id}, bay, buy_lot, refused, back |
| finances | cash, rent, rent_days, owns*, rank, next_rank* {name, profit}, profit, sold, best* {name, profit}, secrets, name_word, cars*, ledger [{day, why, amount}] newest first | back |
| computer | tab*, day, clock, news, auction* {text, hours, why*}, ads [{id, title, miles, ask, seller, text, days, hours, rico*, why*}], mail [{id, from, subject, text, kind (refund, info), refund*}], orders (how many) | visit {id}, refund {id}, refuse {id}, auction, orders, parts, upgrades, refused, back |
| orders | offers, taken, full* (shapes in the file) | take {id}, more {id}, drop {id}, deliver {id, car}, back |

### With people

| Screen | Data | Actions |
| --- | --- | --- |
| negotiation, buying | role "buy", name, title, line, temper, max_temper, theirs, lo, hi, offer, offers, cash, most, room, car, cards [{id, kind, label, played}], over, price*, note* | offer {price}, silence, walk, card {id}, done |
| negotiation, selling | role "sell", the same people, sticker, paid, spent, raised* {label, rival*}, replies, off* | offer {price}, silence, walk, reply {how}, done |
| sell | title, paid, spent, lo, hi, price, verdict (a Callable: price, told ids, gives a sentence), faults [{id, name, off}], told*, scrap, listed*, visits* [{id, name, title, note}] | list {price, told}, scrap, unlist, meet {id}, back |
| auction | phase look, bid or over, and what that part needs (listed at the top of the file) | inspect {id}, start {id}, leave; bid, jump, pass, tell {id}; next |
| sale_summary | car, buyer, price, paid, parts, hours, profit, secrets, name_word, thanks*, best*, rank* | done |
| receipt | shop, address, day, lines [[what, amount]], total, cash*, note* | done |
| letter | kind (customer, court, landlord, thanks), id, from, address, date, title, text, refund*, sign, buttons* | pay {id}, refuse {id}, later {id} (Escape on one that wants an answer), done {id} |
| game_over | kind broke or yours, name, day, profit, sold, best*, secrets, rank | go_on, new_career, load_career, title |

The rules already hand out most of this in the same shape: `SimPlay.offer_range`, `cards`, `replies`, `bill`, `break_even`, `SimOrders.needs`, `SimNotebook.spots`, `SimAuction`. `most` is `break_even`. A reply's cost `off` is `raised.drop * 0.7`.

Negotiation and auction only use a strip along the bottom, so point the camera at the person with their face in the upper half.

## HUD (`ui/hud.tscn`, class `Hud`)

Nothing is on screen until something is worth saying. An empty dictionary takes a thing away.

| Call | What it does |
| --- | --- |
| `prompt({action, verb, name, detail, hold, blocked})` | next to the crosshair. Takes `Interact.prompt_for` as it is |
| `hold(k)` | fills the key while it is held, 0 to 1 |
| `crosshair("dot", "open", "none")` | prompt does this by itself |
| `tool(info)` | the tool in your hand, lower right, for a few seconds. Takes `WorkMode.tool_changed` as it is |
| `work_hover(info)` | the part or bolt the hand is over, on a leader line. Takes `WorkMode.hover_changed` |
| `fastener(info)` | the torque ring. Takes `WorkMode.turning`; size and target come from the last `work_hover`. Fades when nothing turns |
| `money(n)`, `day({day, hours_left, clock*, free*})` | show only when they change. `free` hides the day |
| `status(on)` | keeps both up while a key is held |
| `toast(text, kind)` | info, good, warn, bad, note |
| `say(name, text, seconds*)` | subtitles, if the player wants them |
| `checklist(items, title*)` | [{text, done, now, how}] |
| `progress(text, k)` | below zero takes it away |
| `tags(list)` | [{world: Vector3, text, state}] notes that stay beside places on a car |
| `quiet(on)` | hides everything |

## Checking

```bash
bash native/tools/gd.sh -s res://ui/preview.gd -- list
bash native/tools/gd.sh -s res://ui/preview.gd -- negotiation buy out.png 1280x720 scale=1.4 bg=some.png focus=walk pad
bash native/tools/gd.sh -s res://ui/preview.gd -- all out/folder
bash native/tools/gd.sh -s res://ui/check.gd              # works every screen with the keys; takes some minutes
bash native/tools/gd.sh -s res://ui/check.gd -- title pause   # only these. No "problems" line at the end means it did not finish
```

`preview` also says which words or buttons are off the screen. `check` makes sure something is lit when a screen opens, that the arrows reach everything, that every button answers, that the opening leads to the menu with and without movement, that the credits name everybody in `ASSET_LICENSES.md`, that a refresh keeps your place, and that rebinding and "Keep this?" work.

## Making the pictures again

In `assets/ui/src/` (Python with fontTools and Pillow; Godot ignores the folder): `make_logo.py` writes the logos and the app icon, `make_font.py` the Hex Sign font, `make_icons.py` all icons. A new icon needs an `.import` file with `importer="svg"` next to it (copy one), so that it stays sharp at every interface size.

Logo files: `logo.svg` (dark), `logo_on_light.svg`, `logo_one_color.svg`, `logo_sign.svg` (4:1, painted board), `mark.svg`, `icon.png`, `icon.ico`.
