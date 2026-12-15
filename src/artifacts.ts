/**
 * Khmer traditional life 3D artifacts you can inspect up close, in plain view
 * or in VR, with an educational explanation and their everyday uses: everyday
 * objects and tools, and traditional buildings like the Khmer stilt house.
 *
 * Unlike heritage sites (which live on the map), these are self-contained
 * objects. Each carries a `model` (glTF) and points of interest that teach how
 * it works. They're seeded into the Asset registry as commons assets (license/
 * provenance/consent) just like sites see src/worker/rails.ts.
 */
import type { Poi } from "./spots";
import neangkoalNormal from "../camboverse-farm-tools/models/neangkoal-v1-normal.glb?url";
import neangkoalUltra from "../camboverse-farm-tools/models/neangkoal-v1-ultra.glb?url";
import rotesKoNormal from "../camboverse-carts/models/rotes-ko-v1-normal.glb?url";
import rotesKoUltra from "../camboverse-carts/models/rotes-ko-v1-ultra.glb?url";

/**
 * How an artifact's 3D model was made surfaced honestly to visitors. A DPG for
 * heritage must not pass off a generative reconstruction as a measured record,
 * so `ai-image` models (e.g. a single photo run through TripoSplat) are labelled
 * as reconstructions, not captures. See docs/CAPTURE_ARTIFACT_TRIPOSPLAT.md.
 */
export interface ArtifactProvenance {
  method: "procedural" | "photogrammetry" | "3dgs" | "ai-image";
  /** The tool/model used, e.g. "TripoSplat (VAST-AI-Research, MIT)". */
  tool?: string;
  /** Who made / contributed the 3D asset. */
  by?: string;
  /** Licence of the 3D asset (open licences only). */
  license?: string;
  /** For a capture or AI reconstruction: credit + consent for the source photo. */
  sourcePhoto?: string;
}

export const METHOD_LABEL: Record<ArtifactProvenance["method"], string> = {
  procedural: "Procedural stand-in",
  photogrammetry: "Photogrammetry capture",
  "3dgs": "3D-Gaussian-Splatting capture",
  "ai-image": "AI-reconstructed from a photo",
};

/** Fallback for artifacts that don't declare provenance (today's hand-built ones). */
export const DEFAULT_PROVENANCE: ArtifactProvenance = {
  method: "procedural",
  by: "CamboVerse Center / NUM",
  license: "CC-BY-4.0",
};

export interface Artifact {
  id: string;
  /** Khmer name. */
  khmer: string;
  /** Romanized name. */
  name: string;
  /** English gloss. */
  english: string;
  /** e.g. "Traditional tool". */
  category: string;
  /** One-line summary. */
  blurb: string;
  /** A fuller educational explanation. */
  story: string;
  /** What it's used for bullet points for learning. */
  utilities: string[];
  /** Where it comes from / who makes it. */
  origin: string;
  model: string;
  /** Optional Blender-authored higher detail; same scale and learning parts. */
  ultraModel?: string;
  /** Optional splat capture for a photoreal toggle (.splat / .ply). */
  splat?: string;
  /** How the 3D model was made (defaults to a procedural stand-in). */
  provenance?: ArtifactProvenance;
  /** Inspect points that teach the object's parts and how it works. */
  pois: Poi[];
}

export const ARTIFACTS: Artifact[] = [
  {
    id: "kaom",
    khmer: "ក្អម",
    name: "K'am",
    english: "Earthenware water pot",
    category: "Traditional tool",
    blurb:
      "A round-bellied terracotta pot that stores drinking water and keeps it naturally cool.",
    story:
      "The ក្អម (k'am) is a traditional Khmer water pot, hand-thrown from clay and fired by village potters. Its magic is simple physics: the fired earthenware is slightly porous, so a little water seeps to the outside and evaporates. Evaporation draws heat away, so the water inside stays cool even in the heat of the dry season a clay refrigerator, with no electricity. Its round belly holds plenty of water, and the narrow neck helps keep it clean and slows evaporation to the right amount. For generations the k'am has sat in Khmer homes, at pagodas, and beside village paths offering cool water to family, monks, and passing travellers, a small everyday act of generosity.",
    utilities: [
      "Stores drinking water in the home",
      "Cools the water naturally by evaporation through the clay no electricity",
      "The narrow neck helps keep the water clean",
      "Placed at pagodas and roadsides to offer cool water to travellers (an act of merit)",
      "Made by hand from local clay by village potters a living craft",
    ],
    origin:
      "Hand-made by village potters across Cambodia Kampong Chhnang province is especially famous for its earthenware.",
    model: "/models/kaom.glb",
    pois: [
      {
        id: "mouth",
        title: "Mouth & neck",
        khmer: "មាត់ក្អម",
        info: "The narrow neck keeps the water clean and slows evaporation to just the right amount. It's sized to dip a cup or coconut ladle.",
        target: [0, 1.7, 0],
        camera: [1.7, 2.1, 2.5],
      },
      {
        id: "belly",
        title: "The belly how it cools",
        khmer: "ពោះក្អម",
        info: "The wide belly holds the water. Fired clay is slightly porous, so a little water seeps out and evaporates; evaporation carries heat away, cooling the water inside. Feel the outside and it is cool and faintly damp.",
        target: [0, 0.9, 0],
        camera: [2.6, 1.4, 3.4],
      },
      {
        id: "base",
        title: "The base",
        khmer: "បាតក្អម",
        info: "The rounded base sits in a woven or clay ring, or nestles into sand, so the pot stands steady. Its shape comes from being turned on a potter's wheel and shaped by hand.",
        target: [0, 0.2, 0],
        camera: [2.0, 0.8, 3.0],
      },
    ],
  },
];

ARTIFACTS.push({
  id: "changkran",
  khmer: "ចង្ក្រាន",
  name: "Changkran",
  english: "Clay cookstove",
  category: "Traditional tool",
  blurb: "A portable fired-clay stove that cooks with charcoal or firewood the heart of the Khmer kitchen.",
  story:
    "The ចង្ក្រាន (changkran) is the traditional Khmer cookstove: a bucket-shaped pot of fired clay that burns charcoal or firewood. Fuel is fed through an arched mouth at the front, which also lets in air to feed the flames; the fire burns in a chamber inside, and the cooking pot rests on three clay supports on the rim, just above the coals. The thick clay walls soak up the heat and radiate it steadily, so little fuel is wasted, and the whole stove is light enough to carry from kitchen to courtyard to market stall. From family rice pots to bubbling somlar and street-side grills, the changkran has cooked Khmer food for generations and still does, wherever there is no gas or electricity.",
  utilities: [
    "Cooks food with charcoal or firewood no gas or electricity",
    "Thick fired-clay walls hold and radiate heat evenly, saving fuel",
    "Portable carried between kitchen, courtyard, market, and street stall",
    "The front mouth feeds fuel and lets in air to control the heat",
    "Made by hand from local clay by village potters",
  ],
  origin: "Hand-made by village potters across Cambodia; a fixture of home and street-food cooking.",
  model: "/models/changkran.glb",
  pois: [
    {
      id: "mouth",
      title: "The fire mouth",
      khmer: "មាត់ភ្លើង",
      info: "The arched opening at the front. Charcoal or firewood is fed in here, and it also lets in the air that feeds the flames push fuel in or pull it back to make the fire hotter or gentler.",
      target: [0, 0.5, 1.0],
      camera: [1.7, 1.0, 3.1],
    },
    {
      id: "cradle",
      title: "The pot supports",
      khmer: "ជើងទ្រ",
      info: "Three clay lugs on the rim cradle the cooking pot just above the coals, leaving a gap so heat and smoke can rise around it. The pot sits here, never directly on the fire.",
      target: [0, 1.55, 0],
      camera: [2.0, 2.1, 2.9],
    },
    {
      id: "body",
      title: "The body how it holds heat",
      khmer: "តួចង្ក្រាន",
      info: "The thick fired-clay walls absorb the fire's heat and radiate it steadily onto the pot, so the stove keeps cooking evenly and wastes little fuel. Yet it stays light enough to pick up and carry.",
      target: [0, 0.8, 0],
      camera: [2.7, 1.3, 3.3],
    },
    {
      id: "pot",
      title: "The cooking pot",
      khmer: "ឆ្នាំង",
      info: "A clay ឆ្នាំង (chnang) rests in the cradle. Clay cooks gently and evenly ideal for simmering Khmer stews like somlar, steaming rice, or boiling water. Its lid holds in the heat.",
      target: [0, 2.0, 0],
      camera: [1.8, 2.6, 2.9],
    },
  ],
});

ARTIFACTS.push({
  id: "phteah",
  khmer: "ផ្ទះខ្មែរ",
  name: "Phteah Khmer",
  english: "Traditional stilt house",
  category: "Traditional house",
  blurb: "A wooden house raised high on posts, with a steep tiled roof climate wisdom in timber.",
  story:
    "The traditional Khmer house (ផ្ទះខ្មែរ) is a wooden home raised high on sturdy posts. Standing on stilts keeps the living floor cool with airflow, lifts it above seasonal floods and animals, and opens a shaded space below for work, rest, weaving, and storage. The steep roof tiled or thatched sheds the heavy monsoon rain, and wide eaves shade the walls; the ridge ends often curl upward in decorative finials (kbach). Walls are wooden planks with shuttered windows, thrown open for the breeze and closed against storms. A steep staircase climbs to an open veranda the sociable heart of the home, where guests are received and the family gathers. Built by village carpenters from local hardwood and shaped by Cambodia's tropical climate, the Khmer house is architecture as everyday wisdom. Its forms vary by region and status styles such as Rong, Keng, Pet, and Kantaing.",
  utilities: [
    "Raised on posts cool airflow, and safe above floods and animals",
    "The shaded space below is used for work, weaving, rest, and storage",
    "The steep roof sheds heavy monsoon rain; wide eaves shade the walls",
    "Wooden shutters open for the breeze and close against storms",
    "The open veranda is the social heart for guests and family life",
    "Built from local hardwood by village carpenters, tuned to the tropical climate",
  ],
  origin: "Built by village carpenters across rural Cambodia; regional styles include Rong, Keng, Pet, and Kantaing.",
  model: "/models/phteah.glb",
  pois: [
    {
      id: "stilts",
      title: "On stilts",
      khmer: "ជើងផ្ទះ",
      info: "Sturdy hardwood posts raise the whole house. This lifts the living floor above floods and animals, lets cool air flow underneath, and creates a shaded ground-level space used for work, weaving, resting, and storage.",
      target: [0, 1.1, 1.6],
      camera: [4.2, 1.8, 6.6],
    },
    {
      id: "stairs",
      title: "The staircase",
      khmer: "ជណ្ដើរ",
      info: "A steep wooden stair climbs from the ground to the raised veranda. It's often steep and sometimes removable a modest threshold between the public ground and the private home above.",
      target: [0, 1.4, 3.0],
      camera: [2.4, 2.2, 6.8],
    },
    {
      id: "veranda",
      title: "The veranda",
      khmer: "រានហាល",
      info: "The open front porch is the sociable heart of the house shaded and airy, where the family gathers, guests are received, children play, and daily work is done.",
      target: [0, 3.0, 1.8],
      camera: [3.4, 3.6, 6.2],
    },
    {
      id: "roof",
      title: "The roof & finials",
      khmer: "ដំបូល",
      info: "The steep roof tiled or thatched sheds Cambodia's heavy monsoon rain quickly, while wide eaves shade the walls from sun and rain. The ridge ends curl upward in carved finials (kbach), a signature of Khmer roofs.",
      target: [0, 6.0, 0],
      camera: [4.6, 6.4, 7.4],
    },
    {
      id: "walls",
      title: "Walls & shutters",
      khmer: "ជញ្ជាំង និងបង្អួច",
      info: "Walls are wooden planks; the windows are wooden shutters with no glass opened wide to catch the breeze in the heat, and closed against wind and storms. Simple, repairable, and made from local timber.",
      target: [-2.9, 3.8, -0.8],
      camera: [-6.4, 4.1, 3.2],
    },
  ],
});

ARTIFACTS.push({
  id: "ansom",
  khmer: "អន្សម",
  name: "Ansom",
  english: "Sticky-rice cake in banana leaf",
  category: "Traditional cake",
  blurb: "Cambodia's iconic festival cake sticky rice and a filling, wrapped in banana leaf and steamed.",
  story:
    "អន្សម (ansom) is the most iconic Khmer cake. Glutinous (sticky) rice, soaked and mixed with coconut, is pressed around a filling and rolled up tightly in a banana leaf, tied with strips, and steamed or boiled for hours. Sweet អន្សមចេក has a banana or mung-bean centre; savoury អន្សមជ្រូក holds seasoned pork with mung bean. Ansom is above all a festival and family food made especially for Khmer New Year (បុណ្យចូលឆ្នាំ) and Pchum Ben, when families gather the night before to wrap and boil dozens together, then share them with neighbours and offer them at the pagoda. The banana leaf is wrapper and flavour in one: it perfumes the rice as it steams, and it's completely natural and compostable.",
  utilities: [
    "Glutinous rice with coconut, wrapped around a sweet (banana / mung bean) or savoury (pork) filling",
    "Rolled in banana leaf, tied with strips, then steamed or boiled for hours",
    "Made especially for Khmer New Year and Pchum Ben a family and community food",
    "Families wrap and boil dozens together, then share them and offer them at the pagoda",
    "The banana leaf flavours the rice and is a natural, compostable wrapper",
  ],
  origin: "A festive food made nationwide; families prepare it together for the big holidays.",
  model: "/models/ansom.glb",
  pois: [
    {
      id: "wrap",
      title: "The banana-leaf wrap",
      khmer: "ស្លឹកចេក",
      info: "Each roll is wrapped in a banana leaf and its ends folded over. The leaf holds the shape while it steams, perfumes the rice with its aroma, and is a natural, compostable wrapper no plastic needed.",
      target: [0, 1.6, -0.45],
      camera: [1.9, 2.3, 2.7],
    },
    {
      id: "ties",
      title: "The ties",
      khmer: "ខ្សែចង",
      info: "Strips of leaf rib, bamboo, or reed bind the roll tightly at intervals so it keeps its firm cylinder shape through hours of steaming or boiling.",
      target: [0.5, 1.6, 0.15],
      camera: [2.3, 2.1, 2.5],
    },
    {
      id: "rice",
      title: "The sticky rice",
      khmer: "អង្ករដំណើប",
      info: "Cut one open and you see the glutinous rice soaked, mixed with coconut, and steamed until dense and chewy. It's the heart of the cake, pressed firmly around the filling.",
      target: [0, 1.92, 0.85],
      camera: [1.5, 2.4, 2.6],
    },
    {
      id: "filling",
      title: "The filling",
      khmer: "ខ្លឹមក្នុង",
      info: "At the centre sits the filling sweet ripe banana or mung bean for អន្សមចេក, or seasoned pork with mung bean for the savoury អន្សមជ្រូក. It's what makes each ansom sweet or savoury.",
      target: [0, 1.95, 0.85],
      camera: [1.0, 2.3, 2.4],
    },
  ],
});

ARTIFACTS.push({
  id: "roneat",
  khmer: "រនាតឯក",
  name: "Roneat Ek",
  english: "Lead Khmer xylophone",
  category: "Traditional instrument",
  blurb: "The lead xylophone of the Pinpeat tuned bars over a carved, boat-shaped resonator.",
  story:
    "រនាតឯក (Roneat Ek) is the leading xylophone of the Pinpeat, Cambodia's classical ensemble for temple, court, and shadow-puppet (Sbek Thom) music. Twenty-one tuned bars of bamboo or hardwood are suspended by cord over a graceful boat-shaped wooden resonator often richly carved and gilded, with ends that sweep up like naga tails. The player strikes the bars with two mallets: hard mallets for a bright, ringing tone, padded ones for a soft, mellow sound. As the 'ek' (leader), it carries the fast, ornamented melody the ensemble follows, answered by its deeper-toned partner, the Roneat Thung.",
  utilities: [
    "21 tuned bars of bamboo or hardwood, struck with two mallets",
    "The carved, gilded boat-shaped body resonates and warms the sound",
    "Leads the melody in the Pinpeat ensemble (temple, court, shadow theatre)",
    "Hard mallets give a bright tone; padded mallets a mellow one",
    "Paired with the lower-pitched Roneat Thung",
  ],
  origin: "The Pinpeat ensemble Cambodia's classical court and temple music.",
  model: "/models/roneat.glb",
  pois: [
    {
      id: "bars",
      title: "The tuned bars",
      khmer: "ដងសំឡេង",
      info: "Twenty-one bars of bamboo or hardwood, each shaved to a precise pitch and hung on cords. Longer, thicker bars sound lower. The player strikes them with two mallets to carry the melody.",
      target: [0, 1.57, 0],
      camera: [0.6, 2.5, 2.6],
    },
    {
      id: "body",
      title: "The resonator",
      khmer: "តួធុង",
      info: "The hollow, boat-shaped wooden body sits beneath the bars and resonates their sound, giving the Roneat Ek its warm, ringing voice. It is often beautifully carved and gilded.",
      target: [0, 1.2, 0],
      camera: [2.6, 1.7, 3.0],
    },
    {
      id: "ends",
      title: "The naga-tail ends",
      khmer: "ក្បាច់ចុង",
      info: "The ends of the body sweep upward in carved, gilded flourishes like naga tails a reminder that a Khmer instrument is also a work of art and devotion, not only a tool for sound.",
      target: [1.28, 1.72, 0],
      camera: [3.2, 2.1, 2.6],
    },
    {
      id: "mallets",
      title: "The mallets",
      khmer: "ដៃវាយ",
      info: "Two mallets play the bars. Hard, unpadded heads give a bright, brilliant tone for lively pieces; padded heads give a soft, mellow sound for gentle ones.",
      target: [0.15, 1.63, 0.3],
      camera: [1.6, 2.2, 2.8],
    },
  ],
});

ARTIFACTS.push({
  id: "skor",
  khmer: "ស្គរ",
  name: "Skor",
  english: "Khmer barrel drum",
  category: "Traditional instrument",
  blurb: "The two-headed barrel drum that gives Khmer music its pulse.",
  story:
    "ស្គរ (skor) are the drums that give Khmer music its pulse. This two-headed barrel drum is carved from a single log of hardwood and headed at both ends with stretched animal hide, laced and tensioned with cord to tune its pitch. In the Pinpeat ensemble the drums mark the rhythm the whole group locks to; drums also lead ceremonies and weddings, spur on the racing paddlers of the Water Festival (Bon Om Touk), and drive the ring at Kun Khmer boxing. Played with the hands or with sticks, one drummer can voice both a high, sharp 'crack' and a deep 'boom' from the two heads.",
  utilities: [
    "A two-headed barrel drum carved from hardwood, headed with animal hide",
    "Cord lacing tensions the skins and tunes the pitch",
    "Keeps the rhythm the Pinpeat ensemble locks to",
    "Also drives weddings, the Water Festival, and Kun Khmer boxing",
    "Played with the hands or sticks high and low tones from the two heads",
  ],
  origin: "Central to the Pinpeat ensemble and to Khmer ceremony, festival, and sport.",
  model: "/models/skor.glb",
  pois: [
    {
      id: "head",
      title: "The drumhead",
      khmer: "ស្បែក",
      info: "Each end is a head of stretched animal hide. Struck with the hand or a stick, it sounds the beat; the tighter the skin, the higher the pitch.",
      target: [0.9, 1.25, 0],
      camera: [3.0, 1.7, 2.4],
    },
    {
      id: "barrel",
      title: "The barrel body",
      khmer: "តួស្គរ",
      info: "The body is a hardwood barrel, traditionally hollowed from a single log. Its shape and cavity resonate the beat into a full, deep tone.",
      target: [0, 1.25, 0],
      camera: [2.6, 1.7, 3.1],
    },
    {
      id: "lacing",
      title: "The lacing",
      khmer: "ខ្សែស្ទឹង",
      info: "Cords laced between the two heads pull the skins tight. Tightening or loosening the lacing tunes the drum the drummer's way of setting its voice.",
      target: [0, 1.6, 0.5],
      camera: [2.2, 2.1, 3.0],
    },
    {
      id: "role",
      title: "The pulse of the music",
      khmer: "ចង្វាក់",
      info: "In the Pinpeat, the skor keeps the rhythm the whole ensemble follows. Beyond the ensemble, drums lead weddings and festivals, race the Water Festival boats, and drive Kun Khmer boxing.",
      target: [0, 1.25, 0],
      camera: [2.4, 1.9, 3.3],
    },
  ],
});

ARTIFACTS.push({
  id: "roteh-koh",
  khmer: "រទេះគោ",
  name: "Roteh Koh",
  english: "Khmer ox-cart",
  category: "Traditional transport",
  blurb: "The iconic wooden ox-cart that has transported rice and people across the Cambodian countryside for centuries.",
  story:
    "The រទេះគោ (Roteh Koh) is the traditional ox-drawn cart of Cambodia. Built entirely of hardwood by village craftsmen, its large spoked wheels and sturdy bed were designed to navigate the deep ruts, mud, and dust of rural roads where modern vehicles might fail. Pulled by a pair of strong oxen (or water buffalo), it has carried harvests of rice, supplies, and families for generations. Though modern tractors are replacing it today, the ox-cart remains a powerful symbol of Khmer agricultural life and rural endurance.",
  utilities: [
    "Used for transporting rice harvests, firewood, and goods",
    "Navigates deep mud and rough country roads better than many vehicles",
    "Pulled by a matched pair of oxen or water buffalo",
    "Hand-built entirely of local hardwoods by skilled village wrights",
  ],
  origin: "Constructed in rural villages across Cambodia, though increasingly rare today.",
  // The model from camboverse-carts (built by code in Blender); it replaced the simple stand-in
  // public/models/roteh-koh.glb. Points are in the page's scene units (the model fitted to its display size).
  model: rotesKoNormal,
  ultraModel: rotesKoUltra,
  provenance: { method: "procedural", tool: "Built by code in Blender (camboverse-carts); draft awaiting review by cart-makers", by: "CamboVerse Center", license: "CC-BY-4.0" },
  pois: [
    {
      id: "wheels",
      title: "The wooden wheels",
      khmer: "កង់រទេះ",
      info: "Large, sturdy wooden wheels lift the cart high above deep mud and flooded roads: about 1.24 m across, with 16 spokes set into a massive wooden hub, and bound by an iron rim.",
      target: [-2.09, 1.36, 1.48],
      camera: [0.2, 2.4, 6.0],
    },
    {
      id: "axle",
      title: "The axle",
      info: "A wooden axle under the bed carries the cart's weight on the two hubs, held in by a pin at each end. Its form here is an estimate.",
      target: [-2.09, 1.36, 0],
      camera: [0.4, 1.8, 5.2],
    },
    {
      id: "bed",
      title: "The cart bed",
      khmer: "ទ្រុងរទេះ",
      info: "The slatted wooden bed carries heavy loads of unhusked rice (paddy), tools, or passengers. Side rails keep the cargo secure on bumpy trails.",
      target: [-2.09, 2.06, 0],
      camera: [0.6, 4.2, 6.2],
    },
    {
      id: "crosspiece",
      title: "The carved crosspiece",
      info: "Cart-makers carve a Khmer design on the crosspiece at the front of the bed. The scroll and lotus on this model were drawn for it; they copy no cart.",
      target: [0.12, 1.99, 0],
      camera: [3.2, 2.8, 3.4],
    },
    {
      id: "yoke",
      title: "The drawpole & yoke",
      khmer: "នឹម",
      info: "The two long poles that carry the bed run forward and close together into the drawpole, which ends in a wooden crossbar yoke. This rests on the necks of two oxen, transferring their pulling power to the cart.",
      target: [3.53, 2.42, 0],
      camera: [5.6, 3.8, 4.6],
    },
  ],
});

ARTIFACTS.push({
  id: "krama",
  khmer: "ក្រមា",
  name: "Krama",
  english: "Traditional woven scarf",
  category: "Traditional clothing",
  blurb: "The iconic checkered scarf of Cambodia worn, wrapped, tied, and used for everything.",
  story:
    "The ក្រមា (krama) is the national symbol of Khmer identity. This sturdy, checkered cotton scarf is woven on wooden handlooms in villages across the country, most classically in red-and-white or blue-and-white. It is infinitely versatile: a farmer wraps it around their head to block the sun, a mother fashions it into a hammock for her baby, a martial artist ties it around their waist, and bathers use it as a towel or modesty wrap. Softening with every wash, a good krama lasts for years. It is a piece of clothing, a tool, a bag, and a symbol of rural pride all woven into one.",
  utilities: [
    "Worn as a sun-shield, sweatband, or dust mask in the fields",
    "Tied as a sturdy baby hammock or carrying sling",
    "Used as a bathing wrap or quick-drying towel",
    "Woven by hand on traditional wooden looms in Khmer villages",
  ],
  origin: "Woven in villages nationwide, especially in Takeo and Kampong Cham provinces.",
  model: "/models/krama.glb",
  pois: [
    {
      id: "checkers",
      title: "The checkered weave",
      khmer: "ក្រឡា",
      info: "The classic krama is woven in a grid of red-and-white or blue-and-white. The sturdy cotton weave softens with age and absorbs water quickly.",
      target: [0, 0.55, 0],
      camera: [0, 1.2, 1.2],
    },
    {
      id: "folds",
      title: "The folds",
      khmer: "ផ្នត់",
      info: "Lightweight but large, a krama can be folded small to pack, or opened wide to wrap around the shoulders or waist.",
      target: [0.4, 0.5, 0],
      camera: [1.2, 0.8, 1.0],
    },
  ],
});

ARTIFACTS.push({
  id: "angrut",
  khmer: "អង្រុត",
  name: "Angrut",
  english: "Bamboo fish trap",
  category: "Traditional tool",
  blurb: "A woven bamboo plunge basket used by farmers to catch fish in shallow flooded fields.",
  story: "The អង្រុត (angrut) is a classic plunge basket used for catching fish in shallow, muddy waters. Hand-woven from thinly sliced bamboo and rattan, it has a wide, open bottom and a narrow top opening. A fisher wades through knee-deep water and plunges the angrut down into the mud when they spot movement. If a fish is trapped inside the cone, they reach down through the top hole to grab it. It is an essential, sustainable tool of rural Cambodian life, perfectly adapted to the annual flooding of the Tonle Sap and the rice paddies.",
  utilities: [
    "Used to catch fish in shallow, muddy waters like flooded rice fields",
    "Plunged over a fish to trap it against the mud",
    "Hand-woven from flexible, durable bamboo strips",
    "Lightweight and perfectly suited for the seasonal floods of Cambodia",
  ],
  origin: "Woven by farmers and fishermen in rural villages across Cambodia.",
  model: "/models/angrut.glb",
  pois: [
    {
      id: "top-opening",
      title: "The top opening",
      khmer: "មាត់អង្រុត",
      info: "A reinforced circular opening at the top. Once a fish is trapped under the basket, the fisher reaches an arm down through this hole to secure the catch.",
      target: [0, 1.2, 0],
      camera: [1.5, 2.0, 1.5],
    },
    {
      id: "bamboo-weave",
      title: "The bamboo weave",
      khmer: "តួអង្រុត",
      info: "Thin bamboo strips are woven closely together. They are strong enough to withstand being repeatedly plunged into the mud, yet spaced just enough to let water flow through.",
      target: [0, 0.6, 0.5],
      camera: [1.5, 1.0, 2.0],
    },
    {
      id: "wide-base",
      title: "The wide base",
      khmer: "បាតអង្រុត",
      info: "The wide, open bottom covers a large area, increasing the chances of trapping a fish when plunged blindly into murky water.",
      target: [0, 0, 0],
      camera: [2.0, 0.5, 2.0],
    },
  ],
});

ARTIFACTS.push({
  id: "tbal",
  khmer: "ត្បាល់ និង អង្រែ",
  name: "Tbal & Angre",
  english: "Mortar and pestle",
  category: "Traditional tool",
  blurb: "The heavy mortar and pestle that pounds kroeung the aromatic paste at the heart of Khmer cooking.",
  story:
    "The ត្បាល់ (tbal, mortar) and អង្រែ (angre, pestle) are the heartbeat of the Khmer kitchen literally: in the late afternoon a village rings with the steady thud of pounding as evening meals begin. Their great work is គ្រឿង kroeung, the fragrant paste of lemongrass, galangal, turmeric, kaffir lime and garlic pounded together as the base of amok, samlor korko and countless other dishes. Pounding does what no blender can: it crushes and bruises the fibres so the oils blend rather than merely chop. The Khmer word បុក (bok) means 'to pound', and beloved dishes carry the sound in their name bok l'hong, the pounded green-papaya salad, is named after the very act of making it.",
  utilities: [
    "Pounds kroeung the lemongrass–galangal–turmeric paste at the base of Khmer curries",
    "Makes bok l'hong (pounded papaya salad) 'bok' means 'to pound'",
    "Crushes prahok, dried fish, garlic, chillies and peppercorns",
    "A small tbal pounds betel for elders a gentle duty of respect",
    "Heavy by design: the mortar's weight keeps it steady under the blows",
  ],
  origin:
    "Carved from stone or turned from dense hardwood by village artisans Pursat province is famous for its stone carving.",
  model: "/models/tbal.glb",
  pois: [
    {
      id: "bowl",
      title: "The bowl",
      khmer: "មាត់ត្បាល់",
      info: "The wide, thick-walled bowl takes the blows. Its inside stays rough on purpose the coarse surface grips and tears the fibres of lemongrass and galangal so they surrender their oils.",
      target: [0, 1.05, 0],
      camera: [1.6, 2.1, 2.4],
    },
    {
      id: "foot",
      title: "The waist & foot",
      khmer: "ជើងត្បាល់",
      info: "Below the bowl the stone pinches into a waist and spreads into a heavy foot. The weight is part of the tool: a mortar must sit dead-steady and never 'walk' across the floor mid-pounding.",
      target: [0, 0.3, 0],
      camera: [2.2, 0.9, 2.8],
    },
    {
      id: "angre",
      title: "The pestle angre",
      khmer: "អង្រែ",
      info: "A club of dense hardwood, heavier at the working end. A practised cook barely swings it the pestle is lifted and dropped, and its own weight does the pounding, hour after hour without tiring the wrist.",
      target: [0.32, 2.1, 0],
      camera: [2.0, 2.5, 2.6],
    },
    {
      id: "bok",
      title: "The sound of 'bok'",
      khmer: "សូរបុក",
      info: "Bok the Khmer word for 'pound' is also the sound the tbal makes. In the villages it is the sound of supper coming: when the pounding starts in the late afternoon, the day's work is ending and the kitchen has taken over.",
      target: [0.12, 1.2, 0],
      camera: [1.3, 1.9, 2.9],
    },
  ],
});

ARTIFACTS.push({
  id: "neangkoal",
  khmer: "នង្គ័ល",
  name: "Neangkoal",
  english: "Wooden plough",
  category: "Traditional tool",
  blurb: "The ox-drawn wooden plough that opens the rice year honoured by a royal ceremony that bears its name.",
  story:
    "The នង្គ័ល (neangkoal) is the wooden plough that begins everything: when the first rains soften the paddy, a pair of oxen or water buffalo is yoked to it and the rice year opens. Its design is elegantly minimal a wooden sole that runs in the furrow, an iron share (ផាល, phal) at its nose to cut the earth, a long beam sweeping up to the neck-yoke, and a single rear handle: the ploughman steers one-handed, the free hand holding the goad, calling to the team. The whole plough is light enough to carry over one shoulder between fields. So central is it to Khmer life that the kingdom's royal calendar honours it: at the Royal Ploughing Ceremony (ព្រះរាជពិធីច្រត់ព្រះនង្គ័ល) literally 'the royal driving of the plough' sacred oxen plough a ceremonial furrow, then are offered rice, corn, beans, sesame, grass, water and wine; what they choose to eat is read as the year's harvest forecast.",
  utilities: [
    "Breaks and turns the flooded paddy soil after the first rains",
    "Pulled by a pair of oxen or water buffalo under a neck-yoke",
    "The iron share (phal) cuts; the wooden sole lifts and turns the earth",
    "Steered with one hand the other drives the team",
    "Light enough to shoulder from field to field",
    "Gives its name to the Royal Ploughing Ceremony, which forecasts the harvest",
  ],
  origin:
    "Made by village carpenters from hardwood with a forge-made iron share a design little changed since the ploughing scenes carved at Angkor. Meet it at work in the Virtual Farm's first stage.",
  // The model from camboverse-farm-tools (built by code in Blender); it replaced the simple stand-in
  // public/models/neangkoal.glb. Points are in the page's scene units (the model fitted to its display size).
  model: neangkoalNormal,
  ultraModel: neangkoalUltra,
  provenance: { method: "procedural", tool: "Built by code in Blender (camboverse-farm-tools); draft awaiting review by farmers", by: "CamboVerse Center", license: "CC-BY-4.0" },
  pois: [
    {
      id: "phal",
      title: "The iron share phal",
      khmer: "ផាល",
      info: "The one piece of metal on the plough: a forged iron point socketed onto the wooden sole's nose. It slices the soaked earth so the sole behind it can lift and turn the furrow.",
      target: [-1.05, 0.12, 0],
      camera: [1.2, 1.6, 3.4],
    },
    {
      id: "sole",
      title: "The sole",
      info: "The short wooden body that runs along the bottom of the furrow behind the share, lifting and turning the earth. Its size here is an estimate.",
      target: [-2.1, 0.16, 0],
      camera: [-0.2, 1.8, 3.8],
    },
    {
      id: "handle",
      title: "The single handle",
      khmer: "ដៃនង្គ័ល",
      info: "Khmer ploughs are steered one-handed from a single rear post. Press down and the share bites deeper; ease off and it rises. The free hand holds the goad and 'talks' the oxen along the furrow.",
      target: [-3.45, 1.9, 0],
      camera: [-1.4, 3.0, 4.6],
    },
    {
      id: "beam",
      title: "The beam",
      khmer: "ដងនង្គ័ល",
      info: "The long wooden beam sweeps forward and up from the sole to the yoke, transferring the animals' pull down into the cutting share at exactly the right angle.",
      target: [0.91, 1.53, 0],
      camera: [3.2, 3.6, 7.6],
    },
    {
      id: "depth",
      title: "The depth peg",
      info: "A peg between the beam and the sole, with a wedge, that sets how deep the share cuts. This part is an estimate: our sources do not describe it.",
      target: [-1.88, 0.7, 0],
      camera: [0.0, 1.9, 3.8],
    },
    {
      id: "nim",
      title: "The yoke nim",
      khmer: "នឹម",
      info: "The crossbar that rests on the necks of the paired oxen or buffalo, with pegs to keep it seated. Lashed to the beam with rattan, it turns two animals walking into one steady pull.",
      target: [3.31, 2.29, 0],
      camera: [5.3, 3.6, 4.2],
    },
  ],
});

ARTIFACTS.push({
  id: "tbaal",
  khmer: "ត្បាល់ក្ដឿង",
  name: "Tbaal Kdouang",
  english: "Foot-pedal rice pounder",
  category: "Traditional tool",
  blurb: "A large wooden foot-operated mortar and pestle used to husk rice in rural villages.",
  story: "The ត្បាល់ក្ដឿង (Tbaal Kdouang) is a traditional foot-operated rice pounder. Before the arrival of modern milling machines, husking harvested rice was a laborious daily task. The Tbaal Kdouang uses a simple but ingenious lever system: a person steps on one end of a long wooden beam to lift a heavy pestle, then steps off to let it drop with immense force into a wooden mortar filled with unhusked rice. The rhythmic \"thud, thud\" of the Tbaal was once the quintessential heartbeat of a Cambodian village in the early morning.",
  utilities: [
    "Used to pound and husk harvested rice grains",
    "Operated by foot using a lever system, saving upper-body energy",
    "Constructed from heavy, durable local hardwoods",
    "Often operated collectively, serving as a social gathering point in villages",
  ],
  origin: "A staple of traditional rural Khmer agriculture, built by village carpenters.",
  model: "/models/tbaal.glb",
  pois: [
    {
      id: "mortar",
      title: "The mortar",
      khmer: "ត្បាល់",
      info: "A large, hollowed-out stump of hardwood. Unhusked rice is poured into the bowl to be pounded until the husks break away from the grain.",
      target: [1.0, 0.5, 0],
      camera: [2.5, 1.0, 1.5],
    },
    {
      id: "pestle",
      title: "The pestle",
      khmer: "អង្រែ",
      info: "The heavy wooden pestle drops repeatedly into the mortar. Its weight and gravity do the hard work of separating the rice husks.",
      target: [1.0, 1.2, 0],
      camera: [2.5, 1.5, 1.5],
    },
    {
      id: "lever",
      title: "The foot lever",
      khmer: "ក្ដឿង",
      info: "A long wooden beam acts as a lever. By stepping on the far end, the operator easily lifts the heavy pestle, relying on weight rather than muscle.",
      target: [-1.0, 0.5, 0],
      camera: [-2.0, 1.5, 2.0],
    },
  ],
});

ARTIFACTS.push({
  id: "chapei",
  khmer: "ចាប៉ីដងវែង",
  name: "Chapei Dong Veng",
  english: "Long-necked lute",
  category: "Traditional instrument",
  blurb: "The two-stringed Khmer lute of sung poetry and wit inscribed by UNESCO as heritage in urgent need of safeguarding.",
  story:
    "The ចាប៉ីដងវែង (chapei dong veng 'lute with the long neck') is Cambodia's storytelling instrument. Over a round, moon-like soundbox and two plucked strings, the player performs ច្រៀងចាប៉ី (chrieng chapei): half-sung, half-spoken verses improvised on the spot proverbs and blessings, history and news, and above all wit, the sharper the better. A great chapei master answers any topic the audience throws with rhyming verse. The art nearly vanished: most of its masters died under the Khmer Rouge, and a handful of survivors among them the celebrated Kong Nay carried it forward and taught it anew. In 2016 UNESCO inscribed chapei dong veng on its List of Intangible Cultural Heritage in Need of Urgent Safeguarding, and today young players are learning it again.",
  utilities: [
    "Accompanies chrieng chapei improvised sung poetry of proverbs, blessings and satire",
    "Two strings, plucked with the fingertips; the long fretted neck lets notes bend and slide",
    "Played at weddings, festivals and storytelling evenings",
    "A solo art: one voice, one lute, and a quick mind",
    "Inscribed by UNESCO (2016) as heritage in urgent need of safeguarding",
  ],
  origin:
    "Made by luthiers from jackfruit wood and other hardwoods; the tradition survives through a handful of masters and the students they have trained.",
  model: "/models/chapei.glb",
  pois: [
    {
      id: "soundbox",
      title: "The moon-round soundbox",
      khmer: "ស្នូកចាប៉ី",
      info: "The flat, round body is the instrument's chest a hollow of jackfruit wood that catches the strings' vibration and warms it into the chapei's dry, speaking tone.",
      target: [0, 0.52, 0.1],
      camera: [1.4, 1.1, 2.6],
    },
    {
      id: "neck",
      title: "The long neck",
      khmer: "ដងវែង",
      info: "'Dong veng' means 'long neck' and it is the instrument's name and signature. The frets stand tall off the neck, so the player can press lightly and bend or slide each note like a spoken inflection.",
      target: [-0.5, 1.4, 0],
      camera: [-2.0, 1.8, 2.4],
    },
    {
      id: "strings",
      title: "The two strings",
      khmer: "ខ្សែទាំងពីរ",
      info: "Just two strings once silk, today usually nylon plucked with the fingertips. One mostly drones, one mostly speaks: enough to carry a melody underneath an improvised verse.",
      target: [-0.35, 1.2, 0.1],
      camera: [1.0, 1.6, 2.8],
    },
    {
      id: "head",
      title: "The head & pegs",
      khmer: "ក្បាលចាប៉ី",
      info: "At the top of the neck the head curves back, holding the two friction pegs that tune the strings. Makers often finish it with a carved flourish every chapei is a little different.",
      target: [-1.0, 2.25, 0],
      camera: [-2.4, 2.7, 2.0],
    },
    {
      id: "chrieng",
      title: "The singer's art",
      khmer: "ច្រៀងចាប៉ី",
      info: "The chapei is only half the performance the other half is the improvised verse it accompanies. Audiences shout topics; the master answers in rhyme, teasing, blessing and teaching. UNESCO lists the art as urgently in need of safeguarding, and a new generation is taking it up.",
      target: [0, 0.52, 0.1],
      camera: [2.6, 1.4, 3.2],
    },
  ],
});

ARTIFACTS.push({
  id: "kancheu",
  khmer: "កញ្ជើ",
  name: "Kancheu",
  english: "Woven bamboo basket",
  category: "Traditional tool",
  blurb: "A versatile, wide-mouthed woven basket central to everyday rural Khmer life.",
  story:
    "The កញ្ជើ (kancheu) is one of the most ubiquitous tools in a Cambodian village a shallow, round, woven bamboo or rattan basket with a sturdy reinforced rim. It is entirely made by hand, with the bamboo strips split, smoothed, and intricately woven to create a surprisingly durable vessel. It is used every day: for carrying harvested rice, washing vegetables at the well, measuring out grain, or carrying goods to the market on the hip or head. It represents the quiet, foundational craftsmanship of Khmer rural life.",
  utilities: [
    "Used to measure and carry harvested rice or grain",
    "Essential for washing vegetables and preparing food",
    "Carried to the market to hold produce",
  ],
  origin: "Woven by hand in villages across Cambodia using locally harvested bamboo or rattan.",
  model: "/models/kancheu.glb",
  pois: [
    {
      id: "woven-body",
      title: "Woven Bamboo Body",
      khmer: "តួអង្គកញ្ជើ",
      info: "The body is woven tightly from split bamboo or rattan strips. A master weaver can make it strong enough to carry heavy loads while keeping it light enough to handle easily.",
      target: [0, 0.3, 0.4],
      camera: [1.2, 0.8, 1.5],
    },
    {
      id: "reinforced-rim",
      title: "Reinforced Rim",
      khmer: "មាត់កញ្ជើ",
      info: "The wide mouth is bound tightly with thick rattan or bamboo strips. This rigid edge holds the basket's shape open and gives the carrier a sturdy place to grip.",
      target: [0, 0.64, -1.0],
      camera: [-0.5, 1.2, -2.5],
    },
    {
      id: "flat-base",
      title: "The Base",
      khmer: "បាតកញ្ជើ",
      info: "The base is flat, often starting from a squared weave pattern that transitions into the round body. It allows the basket to sit securely on the ground without tipping.",
      target: [0, 0.05, 0],
      camera: [-1.2, 0.5, -0.8],
    }
  ]
});

ARTIFACTS.push({
  id: "kantel",
  khmer: "កន្ទេល",
  name: "Kantel",
  english: "Woven sleeping mat",
  category: "Household item",
  blurb: "The woven sedge-grass mat rolled out across Cambodia for sleeping, eating, and gathering.",
  story:
    "The កន្ទេល (Kantel) is the foundation of Cambodian hospitality and daily life. Woven by hand from dried sedge grass (កក់) or romchek (រំចេក), these mats are kept rolled up in the corner of the house until needed. When guests arrive, when food is served, or when it is time to sleep, the kantel is rolled out across the wooden floorboards. Often dyed in vibrant stripes of red, green, and natural yellow, it defines the social space of the home.",
  utilities: [
    "Rolled out on the floor to define a clean space for eating meals together",
    "Used as a breathable, cool surface for sleeping in the tropical heat",
    "Offered to guests as a seat of respect when they visit the home",
  ],
  origin: "Woven by women in villages, especially in provinces with abundant sedge grass along the rivers.",
  model: "/models/kantel.glb",
  pois: [
    {
      id: "woven-stripes",
      title: "Dyed Stripes",
      khmer: "ពណ៌ចម្រុះ",
      info: "While many mats are left their natural pale color, the most striking kantel are woven with grass that has been dyed in deep reds and greens, creating beautiful striped patterns.",
      target: [0, 0.05, 0],
      camera: [1.2, 0.8, -0.4],
    },
    {
      id: "the-roll",
      title: "The Roll",
      khmer: "រមូរ",
      info: "When not in use, the mat is tightly rolled and tucked away, keeping the floor clear. Rolling out the mat is the first gesture of welcoming someone into the home.",
      target: [0, 0.24, -0.5],
      camera: [-1.4, 0.6, -1.0],
    },
    {
      id: "sedge-grass",
      title: "Sedge Grass",
      khmer: "ដើមកក់",
      info: "The grass must be harvested, sliced into thin strips, dried in the sun, and sometimes dyed before the slow process of weaving on a wooden loom can even begin.",
      target: [0.5, 0.05, 0.4],
      camera: [0.2, 0.6, 1.2],
    }
  ]
});

export function artifactById(id: string): Artifact | undefined {
  return ARTIFACTS.find((a) => a.id === id);
}
