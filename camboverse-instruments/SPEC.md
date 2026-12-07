# SPEC — how each instrument is built

Shared rules: every model is built by code from turned profiles (lathe), boxes, tubes along paths and extruded
outlines; metres, +Z up in Blender, the player's side toward −Y. Every part is a separate mesh named
`KI3D_<id>_<part>`; many tiny repeated parts (pins, studs, ties, spindles, lacing) are merged into one mesh each to
keep the files light. Textures are drawn by `build/texgen.py`. Sizes are **estimates** of typical instruments.

Tiers: `normal` uses 14 segments around turned parts and 512 px JPEG textures; `ultra` uses 36 segments and 1024 px
textures.

Known simplifications across the set: carving and painting are textures, not geometry; strings are thin tubes and
do not vibrate; lacing is drawn as straight or bowed cords, not knotted; mallets, bows and hammers lie beside the
instrument in a display pose.

## 01 «ទ្រអ៊ូ» tro ou

Two-string bowed fiddle with a coconut-shell body. Neck ~66 cm through the shell, carved bone head, two pegs with bulbous bone heads, the bow's hair passes between the two strings.

- Typical size (estimate): neck ≈0.80 m, shell ≈0.13 m
- Ensembles: mahori, phleng kar
- Certainty: medium
- Parts (21): `bow_frog`, `bow_hair`, `bow_heel`, `bow_stick`, `bow_tip`, `bridge`, `collar`, `face_rim`, `head`, `loop`, `neck`, `peg1_head`, `peg1_knob`, `peg1_shaft`, `peg2_head`, `peg2_knob`, `peg2_shaft`, `shell`, `skin`, `string1`, `string2`
- Questions for makers and players:
  - Shell carving pattern and the head shape (here the carving is a painted texture, not geometry).

## 02 «ទ្រសោ» tro sau

Two-string fiddle, the higher of the pair with the tro ou: a hardwood tube body with a skin face, a long neck with a bone head, turned rosewood pegs.

- Typical size (estimate): ≈0.78 m tall, body ≈0.13 × 0.09 m
- Ensembles: mahori, phleng kar
- Certainty: medium
- Parts (16): `back_ring`, `body`, `bow_frog`, `bow_hair`, `bow_stick`, `bridge`, `collar`, `head`, `loop`, `neck`, `peg1`, `peg2`, `rim`, `skin`, `string1`, `string2`
- Questions for makers and players:
  - Body: tube or slightly tapered? Wood or ivory-coloured trim?
  - Exact head (scroll) shape.

## 03 «ស្គរដៃ ឬ ស្គរដី» skor dai

Goblet hand drum: turned wood with a flared foot, a round bowl under a skin head, laced with cords.

- Typical size (estimate): ≈0.39 m tall, head ≈0.22 m across
- Ensembles: mahori, folk music
- Certainty: medium
- Parts (5): `body`, `head`, `hoop`, `lace_ring`, `lacing`
- Questions for makers and players:
  - Lacing pattern (V or straight) and the number of cords.
  - Is the body usually lacquered or bare wood?

## 04 «ឃឹម» khim

Hammered dulcimer: a trapezoid box (14 courses of 3 strings over two long bridges), two carved rosettes, tuning pins on the right; the lid lies open behind; two bamboo hammers.

- Typical size (estimate): ≈0.86 × 0.36 m box
- Ensembles: mahori, modern ensembles
- Certainty: medium
- Parts (18): `box`, `bridge1`, `bridge2`, `foot1`, `foot2`, `foot3`, `foot4`, `hammer1`, `hammer1_tip`, `hammer2`, `hammer2_tip`, `lid`, `lid_lining`, `pins`, `rosette1`, `rosette2`, `soundboard`, `strings`
- Questions for makers and players:
  - Number of courses varies (14 used here); bridge layout; rosette design.

## 05 «រនាតឯក» roneat aek

Treble xylophone: 21 hardwood keys strung on two cords over a curved, boat-shaped trough on one central pedestal; black lacquer with a gold «ក្បាច់» band, gold rims, upswept end boards.

- Typical size (estimate): ≈1.2 m long, 21 keys
- Ensembles: pinpeat, mahori
- Certainty: medium
- Parts (44): `body`, `cord_back`, `cord_front`, `end_left`, `end_left_panel`, `end_left_rim`, `end_right`, `end_right_panel`, `end_right_rim`, `key01`, `key02`, `key03`, `key04`, `key05`, `key06`, `key07`, `key08`, `key09`, `key10`, `key11`, `key12`, `key13`, `key14`, `key15`, `key16`, `key17`, `key18`, `key19`, `key20`, `key21`, `mallet1_head`, `mallet1_stick`, `mallet2_head`, `mallet2_stick`, `neck_block`, `pedestal`, `pedestal_band`, `plinth`, `plinth_band`, `rim_bottom_back`, `rim_bottom_front`, `rim_top_back`, `rim_top_front`, `trough`
- Questions for makers and players:
  - End-board carving shape; key wood (bamboo or hardwood).

## 06 «រនាតធុង (រនាតធំ)» roneat thung (roneat thom)

Low xylophone: 16 bamboo keys on cords over a box-shaped trough with a shallow curve and rounded ear-shaped end boards, on four turned feet.

- Typical size (estimate): ≈1.25 m long, 16 keys
- Ensembles: pinpeat, mahori
- Certainty: medium
- Parts (37): `body`, `cord_back`, `cord_front`, `end_left`, `end_left_hook`, `end_left_rim`, `end_right`, `end_right_hook`, `end_right_rim`, `foot1`, `foot2`, `foot3`, `foot4`, `key01`, `key02`, `key03`, `key04`, `key05`, `key06`, `key07`, `key08`, `key09`, `key10`, `key11`, `key12`, `key13`, `key14`, `key15`, `key16`, `mallet1_head`, `mallet1_stick`, `mallet2_head`, `mallet2_stick`, `rim_bottom_back`, `rim_bottom_front`, `rim_top_back`, `rim_top_front`
- Questions for makers and players:
  - Height of the ear-shaped end boards; number of keys (16 used).

## 07 «ឆាប» chhap

A pair of flat cymbals with a small central dome, tied together with a cord through the domes.

- Typical size (estimate): ≈0.15 m across
- Ensembles: pinpeat, folk music
- Certainty: high
- Parts (4): `cord`, `cymbal1`, `cymbal2`, `knot`

## 08 «ឈឹង» chhing

A pair of small, thick cup cymbals tied with a cord; the beat-keeper of the orchestra.

- Typical size (estimate): ≈0.06 m across
- Ensembles: pinpeat, mahori
- Certainty: high
- Parts (4): `cord`, `cup1`, `cup2`, `knot`

## 09 «គងវង់តូច» kong vong toch

Gong circle: two rattan rings joined by turned spindles, open at the back (the player sits inside and enters there), n bossed gongs tied flat between the rings, the largest at the player's left.

- Typical size (estimate): ≈1.1 m across
- Ensembles: pinpeat
- Certainty: medium
- Parts (33): `end_left`, `end_left_post0`, `end_left_post1`, `end_right`, `end_right_post0`, `end_right_post1`, `gong01`, `gong02`, `gong03`, `gong04`, `gong05`, `gong06`, `gong07`, `gong08`, `gong09`, `gong10`, `gong11`, `gong12`, `gong13`, `gong14`, `gong15`, `gong16`, `mallet1_head`, `mallet1_stick`, `mallet2_head`, `mallet2_stick`, `ring_inner_high`, `ring_inner_low`, `ring_outer_high`, `ring_outer_low`, `spindles_inner`, `spindles_outer`, `ties`
- Questions for makers and players:
  - Spindle count and rattan ring heights; gong tuning order direction.

## 10 «គងវង់ធំ» kong vong thom

Gong circle: two rattan rings joined by turned spindles, open at the back (the player sits inside and enters there), n bossed gongs tied flat between the rings, the largest at the player's left.

- Typical size (estimate): ≈1.4 m across
- Ensembles: pinpeat
- Certainty: medium
- Parts (33): `end_left`, `end_left_post0`, `end_left_post1`, `end_right`, `end_right_post0`, `end_right_post1`, `gong01`, `gong02`, `gong03`, `gong04`, `gong05`, `gong06`, `gong07`, `gong08`, `gong09`, `gong10`, `gong11`, `gong12`, `gong13`, `gong14`, `gong15`, `gong16`, `mallet1_head`, `mallet1_stick`, `mallet2_head`, `mallet2_stick`, `ring_inner_high`, `ring_inner_low`, `ring_outer_high`, `ring_outer_low`, `spindles_inner`, `spindles_outer`, `ties`
- Questions for makers and players:
  - Same questions as kong vong toch.

## 11 «តាខេ» takhe

Floor zither: a long hollow body (a wide resonator joined to a narrower neck), 11 high frets, 3 strings, three lateral tuning pegs at the right end, on small feet.

- Typical size (estimate): ≈1.25 m long
- Ensembles: mahori
- Certainty: low
- Parts (27): `body`, `bridge`, `foot1`, `foot2`, `foot3`, `foot4`, `foot5`, `fret01`, `fret02`, `fret03`, `fret04`, `fret05`, `fret06`, `fret07`, `fret08`, `fret09`, `fret10`, `fret11`, `inlay`, `nut`, `peg1`, `peg2`, `peg3`, `string1`, `string2`, `string3`, `tail`
- Questions for makers and players:
  - Body outline: the classic crocodile form with a carved head is simplified here to a lobed body.
  - Fret count (11 used) and peg layout.

## 12 «រនាតដែក» roneat dek

Metal xylophone: 21 bronze/iron bars lying on cushioned rails in a long rectangular wooden box on short legs, turned finials at the four corners; two mallets with soft heads.

- Typical size (estimate): ≈1.04 m long, 21 bars
- Ensembles: pinpeat
- Certainty: medium
- Parts (42): `bar01`, `bar02`, `bar03`, `bar04`, `bar05`, `bar06`, `bar07`, `bar08`, `bar09`, `bar10`, `bar11`, `bar12`, `bar13`, `bar14`, `bar15`, `bar16`, `bar17`, `bar18`, `bar19`, `bar20`, `bar21`, `box_back`, `box_bottom`, `box_front`, `box_left`, `box_right`, `leg1`, `leg2`, `leg3`, `leg4`, `mallet1_head`, `mallet1_stick`, `mallet2_head`, `mallet2_stick`, `post1`, `post2`, `post3`, `post4`, `rail_back`, `rail_front`, `trim_back`, `trim_front`
- Questions for makers and players:
  - Bar metal (bronze or iron) and the shape of the corner finials.

## 13 «ស្គរសម្ភោរ» skor sampho

Two-headed barrel drum lying on a wooden stand, laced end to end with thongs and bound by a woven band; played with both hands. One head is a little larger.

- Typical size (estimate): ≈0.50 m long, heads ≈0.25 m
- Ensembles: pinpeat
- Certainty: medium
- Parts (13): `band`, `body`, `body_head1`, `body_head2`, `handle`, `hoop1`, `hoop2`, `lacing`, `stand_base`, `stand_cradleL`, `stand_cradleR`, `stand_postL`, `stand_postR`
- Questions for makers and players:
  - Lacing pattern and band; stand design.

## 14 «ស្គរធំ» skor thom

A pair of large barrel drums, red lacquer with gold bands and a gold sun medallion, studded heads; each rests tilted on a wooden A-frame stand and is struck with sticks.

- Typical size (estimate): ≈0.46 m long, ≈0.48 m across
- Ensembles: pinpeat
- Certainty: medium
- Parts (28): `drum1`, `drum1_head1`, `drum1_head2`, `drum1_studs`, `drum1_sun`, `drum1_sun_rays`, `drum2`, `drum2_head1`, `drum2_head2`, `drum2_studs`, `drum2_sun`, `drum2_sun_rays`, `stand1_back-1`, `stand1_back1`, `stand1_cross`, `stand1_cross2`, `stand1_leg-1`, `stand1_leg1`, `stand1_peg-1`, `stand1_peg1`, `stand2_back-1`, `stand2_back1`, `stand2_cross`, `stand2_cross2`, `stand2_leg-1`, `stand2_leg1`, `stand2_peg-1`, `stand2_peg1`
- Questions for makers and players:
  - Painted decoration (the gold sun medallion is our choice); stand form and tilt.

## 15 «ស្រឡៃ» sralai

Quadruple-reed oboe: a turned rosewood body with rings, six finger holes, a flared foot, a metal staple and a reed of palm leaf at the top.

- Typical size (estimate): ≈0.43 m with reed
- Ensembles: pinpeat
- Certainty: medium
- Parts (4): `body`, `holes`, `reed`, `staple`
- Questions for makers and players:
  - Ring profile of the body; reed and staple shape.

## 16 «ខ្លុយ» khloy

Bamboo duct flutes (two sizes): seven finger holes on the front and a thumb hole behind, node rings.

- Typical size (estimate): 0.46 m and 0.40 m
- Ensembles: mahori, folk music
- Certainty: medium
- Parts (6): `flute1`, `flute1_holes`, `flute1_node`, `flute2`, `flute2_holes`, `flute2_node`
- Questions for makers and players:
  - Hole count and the duct (mouth) end are simplified.

## 17 «ប៉ីអ» pey au

Bamboo pipe with a free reed set in a side mouthpiece; burnt-in flower patterns.

- Typical size (estimate): ≈0.54 m
- Ensembles: phleng kar, folk music
- Certainty: low
- Parts (5): `holes`, `mouthpiece`, `pipe`, `reed_holder`, `ring`
- Questions for makers and players:
  - Shape of the mouthpiece and reed holder.

## 18 «ប៉ីពក» pey pok

Long bamboo pipe with a free reed at the top end; burnt-in patterns.

- Typical size (estimate): ≈0.56 m
- Ensembles: folk music
- Certainty: low
- Parts (4): `holes`, `pipe`, `reed_window`, `top`
- Questions for makers and players:
  - Reed position and decoration.

## 19 «សាដៀវ ឬ សាយដៀវ» sadiev

Monochord stick zither: a long stick with an upturned head, one string, a half-gourd resonator held against the chest, a tuning peg at the lower end.

- Typical size (estimate): ≈0.92 m long
- Ensembles: folk music
- Certainty: low
- Parts (6): `end`, `gourd`, `gourd_post`, `peg`, `stick`, `string`
- Questions for makers and players:
  - Head shape and how the gourd is attached; display pose (gourd down) is ours.

## 20 «ចាប៉ីដងវែង» chapei dong veng

Long-necked lute: a rounded square body, a long neck with 12 high frets, a head bent back with two lateral pegs, two strings; it accompanies sung stories.

- Typical size (estimate): ≈1.25 m tall
- Ensembles: solo sung stories, phleng kar
- Certainty: medium
- Parts (22): `body`, `bridge`, `fret01`, `fret02`, `fret03`, `fret04`, `fret05`, `fret06`, `fret07`, `fret08`, `fret09`, `fret10`, `fret11`, `fret12`, `head`, `neck`, `peg1`, `peg2`, `soundhole`, `string1`, `string2`, `tail`
- Questions for makers and players:
  - Fret count and height; head curve; body outline.

## 21 «ស្គរយីកេ» skor yike

Bowl-shaped frame drum (for yike theatre): a shallow wooden bowl laced with strips under one wide skin head.

- Typical size (estimate): ≈0.44 m across, ≈0.19 m deep
- Ensembles: yike theatre
- Certainty: low
- Parts (4): `bowl`, `head`, `hoop`, `lacing`
- Questions for makers and players:
  - Lacing and the bowl's depth.

## 22 «ស្គរឆៃយ៉ាំ» skor chhayam

A pair of tall goblet drums for the chhayam procession dance: carved wooden foot, long body, skin head; the upper body is dressed in bands of bright ruffled cloth and a blue cord is tied at the waist.

- Typical size (estimate): ≈0.66 m tall
- Ensembles: chhayam procession
- Certainty: medium
- Parts (18): `drum1_body`, `drum1_carved`, `drum1_cord`, `drum1_foot`, `drum1_head`, `drum1_ruffle1`, `drum1_ruffle2`, `drum1_ruffle3`, `drum1_ruffle4`, `drum2_body`, `drum2_carved`, `drum2_cord`, `drum2_foot`, `drum2_head`, `drum2_ruffle1`, `drum2_ruffle2`, `drum2_ruffle3`, `drum2_ruffle4`
- Questions for makers and players:
  - Colours and number of cloth ruffles vary; the carving band is a texture.
