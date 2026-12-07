/**
 * Which meshes light up for each part of each instrument. Patterns match the
 * model's part names (after `KI3D_<id>_`). Names describe the drafts' geometry
 * and await review by makers and musicians.
 */
export const INSTRUMENT_PARTS: Record<string, [title: string, meshes: string][]> = {
  tro_ou: [['Bow', 'bow_.*'], ['Strings', 'string\\d*|loop'], ['Pegs', 'peg\\d*_.*'], ['Head', 'head'], ['Neck', 'neck|collar'], ['Bridge', 'bridge'], ['Skin face', 'skin|face_rim'], ['Coconut shell', 'shell']],
  tro_sau: [['Bow', 'bow_.*'], ['Strings', 'string\\d*|loop'], ['Pegs', 'peg\\d*'], ['Head', 'head'], ['Neck', 'neck|collar'], ['Bridge', 'bridge'], ['Skin face', 'skin|rim'], ['Body', 'body|back_ring']],
  skor_dai: [['Drumhead', 'head'], ['Lacing', 'lacing|lace_ring|hoop'], ['Body', 'body']],
  khim: [['Strings', 'strings'], ['Hammers', 'hammer\\d*.*'], ['Bridges', 'bridge\\d*'], ['Soundboard', 'soundboard|rosette\\d*|pins'], ['Box and feet', 'box|foot\\d*'], ['Lid', 'lid|lid_lining']],
  roneat_aek: [['Keys', 'key\\d+|cord_.*'], ['Mallets', 'mallet\\d*_.*'], ['Resonator', 'body|trough|rim_.*'], ['Ends', 'end_.*'], ['Stand', 'neck_block|pedestal.*|plinth.*']],
  roneat_thung: [['Keys', 'key\\d+|cord_.*'], ['Mallets', 'mallet\\d*_.*'], ['Resonator', 'body|rim_.*'], ['Ends', 'end_.*'], ['Feet', 'foot\\d*']],
  chhap: [['Cymbals', 'cymbal\\d*'], ['Cord', 'cord|knot\\d*']],
  chhing: [['Cups', 'cup\\d*'], ['Cord', 'cord|knot\\d*']],
  takhe: [['Strings', 'string\\d*'], ['Frets', 'fret\\d*'], ['Pegs', 'peg\\d*'], ['Bridge and nut', 'bridge|nut'], ['Body', 'body|inlay|tail'], ['Feet', 'foot\\d*']],
  roneat_dek: [['Metal bars', 'bar\\d+'], ['Mallets', 'mallet\\d*_.*'], ['Box', 'box_.*|rail_.*|trim_.*'], ['Legs and posts', 'leg\\d*|post\\d*']],
  skor_sampho: [['Drumheads', 'body_head\\d*|hoop\\d*'], ['Lacing', 'lacing|band'], ['Body', 'body|handle'], ['Stand', 'stand.*']],
  skor_thom: [['Drumheads', 'drum\\d*_head.*'], ['Barrel bodies', 'drum\\d*|drum\\d*_(?:studs|sun).*'], ['Stand', 'stand.*']],
  sralai: [['Reed', 'reed|staple'], ['Finger holes', 'holes'], ['Body', 'body']],
  khloy: [['Finger holes', 'flute\\d*_holes|flute_holes\\d*'], ['Pipes', 'flute\\d*|flute_node\\d*|flute\\d*_node']],
  pey_au: [['Mouthpiece and reed', 'mouthpiece|reed_holder|ring'], ['Finger holes', 'holes'], ['Pipe', 'pipe']],
  pey_pok: [['Reed window', 'reed_window|top'], ['Finger holes', 'holes'], ['Pipe', 'pipe']],
  sadiev: [['String', 'string'], ['Gourd', 'gourd|gourd_post'], ['Peg', 'peg'], ['Stick', 'stick|end']],
  chapei_dong_veng: [['The moon-round soundbox', 'body|soundhole|bridge|tail'], ['The long neck', 'neck|fret\\d+'], ['The two strings', 'string\\d+'], ['The head & pegs', 'head|peg\\d+']],
  skor_yike: [['Drumhead', 'head|hoop'], ['Lacing', 'lacing'], ['Bowl body', 'bowl']],
  skor_chhayam: [['Drumheads', 'drum\\d*_head|drum_head\\d*'], ['Ruffles', 'drum\\d*_ruffle\\d*|drum_ruffle\\d*'], ['Cords', 'drum\\d*_cord|drum_cord\\d*'], ['Bodies', 'drum\\d*_(body|carved|foot)|drum_(body|carved|foot)\\d*']],
  kong_vong_toch: [['Gongs', 'gong\\d+|ties'], ['Mallets', 'mallet\\d*_.*'], ['Frame', 'ring_.*|spindles_.*|end_.*']],
  kong_vong_thom: [['Gongs', 'gong\\d+|ties'], ['Mallets', 'mallet\\d*_.*'], ['Frame', 'ring_.*|spindles_.*|end_.*']],
};

export const partPattern = (id: string, meshes: string) => new RegExp(`^KI3D_${id}_(?:${meshes})$`);
