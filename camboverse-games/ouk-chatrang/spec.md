# ល្បែងចត្រង្គ Chatrang (Ouk): developer spec

Khmer chess for two players on a 64-square board: 16 pieces each, with first-move jumps for the នាង and the ខុន, fish that are turned over when promoted, «អុក» for check, and a move-counting endgame.

Source: rules.md (book pp.84–104). This spec reorders the rules for developers; rules.md is the reference.

Also called **ល្បែងអុក** and **ល្បែងឈើត្រង់** (p.84). Book pp.88–89 and p.100 are missing from the scan.

## At a glance

| Item | Value |
|---|---|
| Type | 1-v-1 board game (chess family) |
| Players | min 2, max 2, typical 2 |
| Teams / roles | Two sides, told apart by colour, e.g. ivory and horn (p.85). The book's drawings use a "lower" and an "upper" side (p.94). |
| Place | The book does not say. Our 3D players kneel at a board on the ground (README; ours). |
| Equipment | A square board of 64 squares (ក្ដារអុក), any size; 32 pieces (pp.84–87) |
| Typical length | The book does not say. (It warns that players can forget meals, water and work, pp.102–103.) |
| When played | The book does not say. It is very old, a game for soldiers to sharpen their wits (p.84). |

## Equipment and field

| Item | Count | Size / make | Source | GLB |
|---|---|---|---|---|
| Board (ក្ដារអុក) | 1 | Square, any size, 64 squares (8 × 8). Ours: squares 0.045 m, 0.36 m of squares plus a rim. | pp.84, 87; README | `glb/ouk_start.glb` |
| ខុន (king) | 1 per side, 2 in all | The tallest turned piece. Ours: ~0.078 m tall. | pp.84–87; README | `glb/ouk_pieces.glb` |
| នាង (queen) | 1 per side, 2 | Smaller than the គោល, turned. | pp.84–87 | `glb/ouk_pieces.glb` |
| គោល (general) | 2 per side, 4 | Same shape as the ខុន but smaller, turned. | pp.84–87 | `glb/ouk_pieces.glb` |
| សេះ (horse) | 2 per side, 4 | A carved horse's head with mouth, nose, ears, neck and shoulders. | pp.84–87 | `glb/ouk_pieces.glb` |
| ទូក (boat) | 2 per side, 4 | A low cone, turned. | pp.84–87 | `glb/ouk_pieces.glb` |
| ត្រី (fish) | 8 per side, 16 | Round and flat, the size of a coin, with a mark to tell its belly from its back. Ours: ~0.03 m across. | pp.84–87; README | `glb/ouk_pieces.glb` |
| ត្រីបក (promoted fish) | made in play | A ត្រី laid upside down. | p.92 | `glb/ouk_pieces.glb`, `glb/ouk_ouk.glb` |

Materials (pp.85–87): ivory, horn or wood. The sides are told apart by colour (one ivory and one horn, or two woods). Pieces are turned on a lathe, except the 4 horses, which are carved; without a lathe, all are carved with a knife.

## Roles

- **Player (×2):** each plays one side.
- **First player:** the two sides agree who starts. After the first game, the **winner** starts the next (p.93).
- **Weaker side in the endgame:** counts its moves aloud (រាប់ដើង) (pp.99–101).

## Setup

1. Place the board between the players (64 squares).
2. Use coordinates files a–h (from the lower side's left) and ranks 1–8 (rank 1 nearest the lower side) (p.94).
3. Set the pieces (p.94):

| Rank | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|
| 8 (upper back rank) | ទូក | សេះ | គោល | **នាង** | **ខុន** | គោល | សេះ | ទូក |
| 7 | | | | | | | | |
| 6 (upper fish) | ត្រី | ត្រី | ត្រី | ត្រី | ត្រី | ត្រី | ត្រី | ត្រី |
| 5 | | | | | | | | |
| 4 | | | | | | | | |
| 3 (lower fish) | ត្រី | ត្រី | ត្រី | ត្រី | ត្រី | ត្រី | ត្រី | ត្រី |
| 2 | | | | | | | | |
| 1 (lower back rank) | ទូក | សេះ | គោល | **ខុន** | **នាង** | គោល | សេះ | ទូក |

4. The two ខុន do not face each other: the lower ខុន is on **d1**, the upper on **e8** (p.94).
5. The sides agree who moves first (p.93).

## Play loop

1. **Side to move** → choose a legal move (see Rules engine) → make it → *after move*.
2. **After move** →
   - if the moved piece (or a piece uncovered by it, ជាយ) can now take the enemy ខុន, the player calls out **«អុក»** (check) (p.84, pp.94–98);
   - if a ត្រី reached its promotion rank, turn it upside down: it is now a ត្រីបក (p.92);
   - if the counting rule is on, the weaker side says its next count number aloud after its move (pp.99–101) → *end test*.
3. **End test** →
   - the enemy ខុន is in check and cannot escape: it is killed, the side that gave check **wins** (pp.101–102);
   - the side to move is **អាប់** (see Rules engine): not lost, not won (p.98) → draw (ours, see below);
   - the count has passed the limit: **draw** (pp.99–101);
   - otherwise → the other side moves → back to step 1.

Spoken words, exactly as in rules.md:
- **«អុក»**: said by a player when he moves a piece to a square from which it can take the enemy ខុន (check) (p.84, p.97).
- **រាប់ដើង**: in the counting endgame the weaker side counts its moves aloud, one number per move (pp.99–101). The book's exact counting words were on the missing p.100.

## Legal and illegal actions

- **May:** move any piece along its move-line (pp.90–92). A piece on another's move-line can be taken: **ស៊ី** (pp.94–98).
- **May (first move only):** the នាង may jump straight ahead over one square; the ខុន may jump like a horse (pp.93–94).
- **Must:** answer a check. "The ខុន only has to escape being killed" (pp.92–93). Ways shown in the book: move the ខុន, take the checker, or **បិទ** (block): put a piece in the line of a ទូក that checks (pp.94–98).
- **Not allowed:** the ខុន may take a piece only where nothing can take it back (pp.92–93).
- **Not allowed:** the two ខុន can never check each other: they must keep apart (pp.94–98).
- **On an illegal move:** the book does not say. Ours (suggested default): the app does not allow it.

## Rules engine

**Board model.** 8 × 8 squares, `file` 0–7 (a–h), `rank` 0–7 (ranks 1–8). The lower side's forward direction is `+1` rank; the upper side's is `−1`. Each piece: `{side, kind, hasMoved}`; kinds `KHON, NEANG, KOL, SES, TOUK, TREY, TREY_BOK`.

**Initial position.** As in Setup. FEN-style (ours: K = ខុន, Q = នាង, B = គោល, N = សេះ, R = ទូក, P = ត្រី, M = ត្រីបក; upper side lowercase, lower uppercase), rank 8 first:
`rnbqkbnr/8/pppppppp/8/8/PPPPPPPP/8/RNBKQBNR`

**Move generation (pseudo-legal), by piece** (pp.90–94). `f` = forward (+1 lower, −1 upper). A target square is allowed if it is empty or holds an enemy piece (that is a capture, ស៊ី); never an own piece.

| Piece | Moves (Δfile, Δrank) | Notes |
|---|---|---|
| ទូក | slide along a rank or file, any distance: (±1,0), (0,±1) repeated | Stops at the first piece; may take it if it is an enemy. That a piece blocks the line is shown by **អន់** (p.94–98). |
| សេះ | (±1,±2), (±2,±1): the 8 jumps "across 3 squares at a slant" | It **jumps** (pp.90–92); ours: pieces in between never block it. |
| គោល | (±1,±1) and (0,f): 5 ways | One square only. |
| នាង | (±1,±1): 4 ways | One square only. |
| ខុន | the 8 squares around it | One square only. |
| ត្រី | move (0,f) to an **empty** square; take on (±1,f) | Takes only one square diagonally forward; does not take straight ahead. |
| ត្រីបក | (±1,±1): like the នាង | Laid upside down (p.92). |

**First-move jumps** (pp.93–94):
- **នាង:** if `hasMoved == false`, also (0, 2f): straight ahead over one square, to its own fish rank (e1→e3 for the lower side, d8→d6 for the upper).
- **ខុន:** if `hasMoved == false`, also the 8 horse jumps (±1,±2), (±2,±1) (d1→b2, e8→g7 in the book's drawing).
- After the piece has moved once, these jumps are gone.
- Ours (suggested defaults, not in the book): the square jumped over need not be empty; the jump may land on an enemy piece and take it; the ខុន's jump must obey the same check rules as any ខុន move.

**Promotion** (p.92): when a ត្រី arrives (by a move or a capture) on the rank where the **opponent's fish stood at the start** (rank 6 for the lower side, rank 3 for the upper side), it becomes a **ត្រីបក** at once and moves like the នាង from then on. Promotion is always to ត្រីបក (no choice).

**Attack test.** Square `s` is attacked by side X if any X piece has a pseudo-legal capture onto `s` (first-move jumps included, ours). The ខុន attacks the 8 squares around it.

**Legal move filter.** Ours (suggested default), built from p.92–98 ("the ខុន only has to escape being killed"; "it may take a piece only where nothing can take it back"; "the two ខុន ... must keep apart"): a move is legal only if, after it, the mover's own ខុន is not attacked. This also stops the two ខុន from standing next to each other.

**Check (អុក).** The side to move is in check if its ខុន is attacked (p.97). The player who gives check calls «អុក».

**Hint words** (pp.94–98), for the UI:
- **ស៊ី:** a capture.
- **ចង:** a piece that can be taken, but another piece of its side can take back (the target square is attacked by the enemy and defended by its own side).
- **ជាយ:** discovered check: a piece moves out of a ទូក's line so the ទូក attacks the ខុន.
- **អន់:** a ទូក on a line to the ខុន, but blocked by one of the ខុន's own pieces.
- **បិទ:** a block: a piece moved into the line of a ទូក that checks.
- **អុកបែក:** forked check: a check that also attacks another piece (e.g. a សេះ checking the ខុន and a ទូក).
- **អាប់:** see below.

**Optional handicap** (pp.92–93; our reading, please check): a strong player may play with a **ទូកបក**: one ទូក that moves only like a ត្រីបក, laid upside down on any square of his second rank.

**End-of-game test** (run after every move, for the side to move):
1. In check and no legal move → the ខុន is killed → the other side **wins** (pp.101–102: "the game is lost when the ខុន is killed").
2. Not in check and every square around the ខុន is attacked → **អាប់** (p.98). The ខុន must stay where it is; it is **not lost**, and the other side has **not won**.
   - Ours (suggested default): if the side to move also has no legal move with any other piece, the game ends as a **draw**. If it has other legal moves, it must make one and play goes on.
3. Counting rule ended (below) → **draw**.

**Counting endgame: ផ្សងព្រេង** (pp.99–101; p.100 missing).

Trigger A (pp.99–100):
1. When one side (the weaker side) has only its **ខុន** left, the other side hunts it down.
2. If the bare ខុន still has an unpromoted ត្រី, play goes on as normal (no counting).
3. Otherwise the weaker side **counts its moves aloud** (រាប់ដើង).
4. **Start number:** add up all the pieces on the board of both sides; counting starts from the next number (4 pieces → start at 5; 5 → at 6; etc.).
5. **Limit**, by the stronger side's pieces (p.101):

| Stronger side has | Count to |
|---|---|
| 1 ទូក | 16 (ដើងទូក) |
| 2 ទូក | 8 |
| 1 សេះ | 64 (ដើងសេះ) |
| 2 សេះ | 32 |
| 1 គោល | 44 (ដើងគោល) |
| 2 គោល | 22 |
| ត្រីបក or នាង | 64 (ដើងត្រី); more ត្រីបក do not lower it |
| a mix | the lowest of its pieces: e.g. ទូក + anything → 16; សេះ + 2 គោល → 22; សេះ + គោល → 44; 2 សេះ + គោល → 32 |

   Code: `limit = min(over the stronger side's piece kinds of LIMIT[kind][count])`, with `LIMIT[TOUK] = {1:16, 2:8}`, `LIMIT[SES] = {1:64, 2:32}`, `LIMIT[KOL] = {1:44, 2:22}`, `LIMIT[NEANG] = LIMIT[TREY_BOK] = 64` for any count. Unpromoted ត្រី and the ខុន are not in the table (see Open questions).
6. Each move of the weaker side says the next number. If the count **passes the limit** before the ខុន is killed → **draw**. If the ខុន is killed first → the weaker side **loses**.

Trigger B, "a second way" (p.101):
1. If the weaker side has only its ខុន and **one** other piece, and the stronger side has **3 or more** pieces, the weaker side counts from **1 to 64**.
2. If the stronger side then promotes a ត្រី, the weaker side switches to counting by the pieces' limits above (Trigger A table).

## Scoring, winning and end of game

- **Win:** the enemy ខុន is killed: in check and cannot escape (pp.101–102). The app may call this checkmate (rules.md app notes, ours).
- **Not a win:** **អាប់**: the ខុន is not lost and the other side has not won (p.98). Ours (suggested default): a draw when the side has no legal move at all.
- **Draw:** in the counting endgame, the count passes the limit before the ខុន is killed (pp.99–101).
- **Next game:** the winner starts (p.93).
- The book gives no points.

## Forfeit / penalty for the loser

The book does not say. (The winner starts the next game, p.93.)

## Parameters

| Name | Default | Allowed range | Source |
|---|---|---|---|
| Board | 8 × 8 = 64 squares | 64 | book p.84 |
| Pieces per side | 16 (1 ខុន, 1 នាង, 2 គោល, 2 សេះ, 2 ទូក, 8 ត្រី) | fixed | book pp.84–85 |
| Lower fish rank / upper fish rank | 3 / 6 | fixed | book p.94 |
| Promotion rank (lower / upper) | 6 / 3 | fixed | book p.92, p.94 |
| នាង first-move jump | 2 squares straight ahead | first move only | book pp.93–94 |
| ខុន first-move jump | horse jump | first move only | book pp.93–94 |
| Count start | pieces on board + 1 | — | book pp.99–100 |
| Count limits | 16, 8, 64, 32, 44, 22, 64 | see table | book p.101 |
| Second-way count | 1 to 64 | — | book p.101 |
| Second-way trigger | weaker: ខុន + 1 piece; stronger: 3 or more pieces | — | book p.101 |
| Square size | 0.045 m | any | ours (README) |
| ខុន height | 0.078 m | any | ours (README) |
| ត្រី diameter | 0.03 m (coin size) | coin size | book p.87; metres ours (README) |
| Handicap (ទូកបក) | off | on / off | book pp.92–93 (our reading; please check) |

## Edge cases

- **Who starts:** agreed for the first game; then the winner of the last game (p.93). After a draw, the book does not say. Ours (suggested default): the player who did not start the last game.
- **Two ខុន next to each other:** never allowed (pp.94–98).
- **ខុន taking a guarded piece:** not allowed (pp.92–93).
- **អាប់ with other pieces able to move:** the book only says the ខុន must stay. Ours (suggested default): play on with the other pieces.
- **Bare ខុន with an unpromoted ត្រី:** play goes on as normal (p.99).
- **Start number already above the limit** (e.g. 2 ទូក → 8 with 9 pieces on the board): the book does not say. Ours (suggested default): a draw at once.
- **Limit after a capture during counting:** the book does not say whether the limit is recomputed. Ours (suggested default): recompute after every capture or promotion, keep the count going.
- **Repetition, 50-move rule, draw by agreement:** the book does not say. Ours (suggested default): none, except by agreement.
- **A player leaving:** the book does not say. Ours (suggested default): he loses.

## Open questions

1. Book **pp.88–89 are missing** from the scan. rules.md does not say what they held; they fall between the piece shapes (p.87) and the moves (pp.90–92), so a rule on the board or the moves may be missing.
2. Book **p.100 is missing**: it held part of the endgame counting rules; "the exact counting words on that page need checking with the owner before the rule is locked in".
3. The author's name in the footnote on p.84 (please check).
4. The handicap **ទូកបក** (a ទូក that moves only like a ត្រីបក, laid upside down on any square of his second rank) is our reading (please check).
5. "A few other words are marked" (rules.md header): please check.
6. Does the start count include the two ខុន? "4 pieces → start at 5" does not say.
7. "Passes the limit": is it a draw when the count reaches the limit, or only when it goes past it?
8. Trigger A says "only its ខុន left", then "if the bare ខុន still has an unpromoted ត្រី": does counting start while the weaker side still has promoted pieces, or only unpromoted ត្រី?
9. Trigger B: does "3 or more" count the ខុន? Is the ខុន the "one other piece"?
10. Unpromoted ត្រី on the stronger side: what limit do they give?
11. Is the limit recomputed when the stronger side loses or gains pieces during the count?
12. Does the stronger side count, or only the weaker? Which move gets the first number?
13. First-move jumps: may the នាង jump over an occupied square? May either jump take a piece? May the ខុន jump while in check or out of check? Is the right lost if the ខុន is checked first?
14. Does the សេះ jump over pieces (rules.md says "jumps"; never blocked is ours)?
15. អាប់: is it a draw only when no piece can move, or whenever the ខុន is stuck? The book says "not lost" and "not won".
16. Is checkmate needed, or is the ខុន actually taken? The book says the game is lost "when the ខុន is killed".
17. Who starts after a draw?

## 3D assets

| File | What it shows |
|---|---|
| `glb/ouk_pieces.glb` | The six kinds of piece in both colours: ខុន, នាង, គោល, សេះ, ទូក, ត្រី, and one ត្រីបក laid upside down (pp.85–87, 92). |
| `glb/ouk_start.glb` | The board with all 32 pieces at the start (p.94). |
| `glb/ouk_opening.glb` | The book's opening: fish forward, then the នាង's and ខុន's first-move jumps (pp.93–94). |
| `glb/ouk_ouk.glb` | Two players at the board; the ivory ទូក checks the horn ខុន along the rank: «អុក» (p.97); a promoted fish lies upside down. The position is ours. |

Notes (README): one side ivory, the other horn (which colour sits where is ours). The board lies on the ground at the origin; squares 0.045 m. The ivory side is at −x and plays toward +x (so ivory is the lower side, ranks 1–3). Files a–h run from +y to −y as the ivory player sees them. Square (file f, rank r) is at x = (r − 3.5) × 0.045, y = (3.5 − f) × 0.045, with f and r counted 0–7 (our reading of README). Units are metres, Blender Z-up (glTF Y-up after export). The players' grey and blue shorts are a colour code, not clothing.

**Test case: the book's opening** (pp.93–94). Lower: e3–e4, f3–f4, then នាង e1–e3 and ខុន d1–b2. Upper: c6–c5, d6–d5, then នាង d8–d6 and ខុន e8–g7. All of these must be legal in the engine. Players usually first move two or three fish in front of the ខុន.
