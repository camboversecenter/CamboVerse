# VR plan: every new 3D model, properly, on Meta Quest 3

Date: 2026-12-15. Status: **steps 1 and 2 built and tested in the PC simulator. Not yet tested on a real Quest 3.**

## Goal

A visitor opens a CamboVerse link in the Meta Quest 3 browser, presses **Enter VR**, and can stand next to a Khmer
house, hold an instrument, or watch Robam, at the right size, with Khmer and English information in front of them.
Quest 3 is the first device. No app install. Phone and PC visitors still get everything (project rule).

**Success means:** someone who has never used the site can put on the headset and, without help, look at an object,
pick it up, read about its parts, go to the next one, and leave.

**Not in this plan:** other headsets, multiplayer, a Meta Store app, new models.

## 1. Where we are today

I tested the running app in the project's Quest 3 emulator. An emulator is not a headset: it finds bugs, but it
cannot measure comfort or real speed.

### Problems found

| # | Problem | Evidence | Effect on the visitor |
|---|---|---|---|
| 1 | Khmer Life starts the visitor 1.6 m above the ground | Eye height read 3.2 m on all 8 objects in the table below | Floating over every object |
| 2 | Tapping a part fails in VR | The trigger gave the error `not supported`; no part lit up | Parts cannot be explored |
| 3 | Sizes are not real | The 4.02 m ox cart is drawn 8.5 m long; the 17 m Koh Dach house is limited to 8.5 m | VR loses its main value: true size |
| 4 | No information inside VR | The name, story, part list and Back button are web page elements | Visitor must leave VR to read or change object |
| 5 | Robam has no VR | No VR code in the page | Cannot be seen in the headset |
| 6 | The scenery is expensive to draw | 208–422 draw calls; the house model itself is only 26–44 pieces | Risk of a low frame rate |
| 7 | The app asks for the headset's highest frame rate | The XR library's default is the top rate, 120 on the emulated Quest 3 | Only 8.3 ms to draw each frame |

Causes, for whoever builds this:
- 1: `vrStart` in `Viewer.tsx` adds 1.6 to a floor-level origin.
- 2: `InspectModel.tsx` reads `e.delta`, which the XR pointer library does not support. `FarmView.tsx`,
  `BiologyRoom.tsx` and `PanoramaTour.tsx` read it too, so they probably fail the same way (not tested).
- 3: `displaySize()` in `khmerLife.ts`.
- 7: no `frameRate` in `IMMERSIVE_XR_OPTIONS`.

### Measured in the emulator

Totals for both eyes, including shadows.

| Scene | Draw calls | Triangles |
|---|---|---|
| House, Koh Dach (yard) | 422 | 78,068 |
| House, Phteah Khmer (yard) | 408 | 68,036 |
| Ox cart (yard) | 386 | 69,340 |
| Ansom (eating room) | 258 | 32,656 |
| Roneat Aek (music room) | 242 | 53,192 |
| Krama (under the house) | 238 | 36,880 |
| Kong Vong Thom (music room) | 218 | 73,156 |
| Changkran (kitchen) | 208 | 33,092 |

**Our models are light enough. The scenery around them is the cost.** Exceptions: some wedding attire has
6144-pixel textures (100–117 MB of graphics memory each) and up to 310,000 triangles.

### What we already have and should reuse

- A tested Enter VR button with clear error messages (`CaptureVR.tsx`).
- Walking and snap turning (`VRRig.tsx`).
- In-VR panels with Khmer text, pages and a Listen button (`VRPanel`, `VRSurface`, `LabVR.tsx`).
- Picking up, turning and two-hand resizing (`labManipulation.ts`, used in the Learning Lab).
- A PC simulator (`?vr-sim=1`), currently only for Wat Phnom and the Learning Lab.

Most of the work is **joining these to the new models**, not inventing new parts.

## 2. What other projects do

| Project | Licence | What we learn | Use it? |
|---|---|---|---|
| [Project Flowerbed](https://github.com/meta-quest/ProjectFlowerbed) (Meta) | MIT code | Holds 72 fps on Quest 3 by merging still scenery and drawing repeated things together. Teleport, turning and dimmed edges for comfort | Copy the methods |
| [Sketchfab VR](https://help.sketchfab.com/en/articles/16152687-vr-navigation) | Closed | Point at the floor to teleport; annotations are places you jump to | Copy the idea |
| [ATON](https://github.com/phoenixbf/aton) | GPL-3.0 | Closest to us: heritage, three.js, VR labels. | Study only. Its licence conflicts with our Apache-2.0 code |
| [Smithsonian Voyager](https://github.com/Smithsonian/dpo-voyager) | Apache-2.0 | Good museum storytelling. I found no headset VR in the pages I read | Ideas for text only |
| [model-viewer](https://modelviewer.dev) (Google) | Apache-2.0 | View in your room (AR). No VR mode found | Not needed |
| [Immersive Web SDK](https://github.com/meta/immersive-web-sdk) (Meta) | MIT | Grab, movement and panels ready-made | No: it needs its own renderer and a different three.js, so it means a rewrite |
| [react-three/xr](https://pmndrs.github.io/xr/docs/tutorials/teleport) | (our current library) | Already includes teleport, grab handles and hand tracking | **Yes, keep it** |
| [IWER](https://github.com/meta-quest/immersive-web-emulation-runtime) (Meta) | MIT | Quest emulator for PC | Already installed; use on every page |

### Skills for AI-assisted work

| Skill | Licence | Fit |
|---|---|---|
| [webxr-dev-skill](https://github.com/danielcanton/webxr-dev-skill) | MIT | **Best match**: written for our library and Quest. Small and by one author, so review before installing |
| [meta-quest/agentic-tools](https://github.com/meta-quest/agentic-tools) | Apache-2.0 | Official. Useful for headset debugging and comfort review; its WebXR skill is for Meta's own SDK |

The project rule is not to install outside skills without review. My proposal: write our own short
`skills/camboverse-vr/SKILL.md` with our rules, credit these two, and install neither for now.

## 3. Three ways to do it

| | A. Extend what we have | B. Move to Meta's SDK | C. A separate VR museum |
|---|---|---|---|
| What | One shared VR layer used by every model page | Rebuild the VR pages on the Immersive Web SDK | A new virtual hall holding all the models |
| Good | Fixes every page; reuses tested parts; phone and VR stay together | Strong ready-made interactions | Impressive for events |
| Bad | We build teleport and tidy the scenery ourselves | Second engine to maintain, large rewrite | Pages stay broken; all models in one scene is heavy |

**I recommend A.** C can come later on top of A, because it would use the same layer.

## 4. What the visitor will get

```
        [ នង្គ័ល  Neangkoal · Wooden plough ]
        [ text in Khmer / English   ◀ 1/2 ▶ ]
        [ Parts: share · handle · beam ...  ]
        [ Listen | Real size / Bigger | Reset ]
        [ ◀ Previous   Next ▶      Exit VR  ]
                     (panel)
     object
   ~~~~~~~~~      you, standing on the ground, 1.5–2 m away
```

| Action | Controller | Hands |
|---|---|---|
| Select a part or button | Point + trigger | Point + pinch |
| Pick up, turn | Grip | Pinch and hold |
| Make bigger or smaller | Both grips | Both hands |
| Move | Left stick, or right stick forward to teleport | Pinch at the ground |
| Turn | Right stick, 30° steps | Turn your body |
| Open or close the panel | Y | Name marker above the object |

**By type of model:**
- **Small objects and instruments:** real size at table height, ready to pick up. "Bigger" enlarges them for study.
- **Plough, ox cart, boat:** real size on the ground. Walk around them; tap parts.
- **Houses:** real size. Walk under the house, teleport up the stairs, go inside. The models have floors, walls and
  stairs, but the inside was never checked at eye level. Houses 4–8 have estimated sizes, so the panel says so.
- **Robam:** two life-size dancers on a stage. Walk around them; play, pause, and jump to the dance's 4 parts. The
  panel names the current step from `dance.json`. The dance stays marked as a silent draft, not yet reviewed by a
  Khmer dance teacher.

## 5. Steps

Each step ends with something you can try locally. The times are my rough estimate of my own working time, not your
review or headset time.

| Step | What | You can check | My time |
|---|---|---|---|
| **0. Headset link** | Get the local site onto your Quest 3 (section 7) | The page opens in the headset | 10 min |
| **1. Fix what is broken** | Ground height; part tapping on all 4 pages; request 72 fps; simulator on Khmer Life | Stand on the ground, tap the plough's share | 30 min |
| **2. Pilot: plough** | Shared VR layer: real size, panel, pick up, teleport, next/previous | The whole experience on one object | 1–2 h |
| **3. All of Khmer Life** | The same layer on all 55 entries; adjust tables and beds to real size | Any object, any scene | 1–2 h |
| **4. Houses and Robam** | Walk-in houses; Robam stage and controls | Climb into the Koh Dach house; walk around the dancers | 1–2 h |
| **5. Speed** | Merge still scenery; fewer shadows; compress large textures | Steady frame rate on your headset | 1–2 h |
| **6. Other pages** | Fashion first, then Village, Ceremonies, Alphabet, Farm. Kite and boat need a page first: the gallery that showed them was removed | Same controls everywhere | Estimate after step 4 |
| **7. See it in your room** | Passthrough: place an instrument on your own table | Optional | Estimate later |

**Stop after step 2 for your headset review.** If the pilot feels wrong, we change one object, not 55.

### Targets

| Measure | Target | Today |
|---|---|---|
| Frame rate | Steady 72 fps on the real Quest 3 | Not measured |
| Draw calls, both eyes | 150 or fewer | 208–422 |
| Largest texture | 2048 pixels | 6144 (attire) |
| Eye height | Your real height | Real height + 1.6 m |

The frame rate is the real target. Meta publishes frame-time budgets (13.7 ms at 72 fps) and recommends
[KTX2 textures](https://developers.meta.com/horizon/documentation/web/webxr-perf-bp/), but I found no official
draw-call limit for Quest 3. The 150 comes from the two skills above, which suggest 100–150.

### Progress (2026-12-15)

Section 1 describes the app before this work.

| Step | Simulator | Real Quest 3 |
|---|---|---|
| 1. Fixes: ground height, part tapping, 72 fps request, simulator on Khmer Life | Done | Not tested |
| 2. Pilot: true size, panel, pick up, two-hand resize, teleport, next/previous, hands | Done | Not tested |

- **Two pilot objects:** plough and ox cart. Next/Previous needs a second object, and both are new models in metres.
- **Teleport:** push the right stick forward, then let go. With bare hands, pinch at the ground.
- **The ox cart cannot be picked up**, only explored and made bigger.
- **Panel stories are in English** with Khmer names. No Khmer story text exists yet; it needs a Khmer writer.
- **Still open:** draw calls are 364 (plough) and 344 (cart), against a target of 150. That is step 5.
- Part tapping on the farm, biology and panorama pages was fixed in code and by a unit test, not tried in the simulator.
- Code: `src/lifeVR.ts`, `src/components/LifeVRKit.tsx`, `src/components/VRTeleport.tsx`. Add an object to VR in `LIFE_VR`.
- Try it on this PC: `http://localhost:5173/?life=neangkoal&vr-sim=1`
- **The simulator is for local testing only.** The live site offers real headsets only. `scripts/live-vr-only.ts` keeps simulator code out of every build and stops a build that contains any.

## 6. Risks

- **Scenery was made for enlarged objects.** At real size a small pot may look lost, and some tables will be too tall.
  Step 3 includes adjusting them.
- **VR always uses Ultra detail** (project rule). Step 5 makes scenery cheaper to draw without making it look simpler.
- **Motion sickness.** Teleport and step turning are the defaults; smooth walking stays available.
- **Khmer text** on new panels needs a native reader before publishing.

## 7. Testing on your Quest 3 without deploying

VR only starts on a secure address, and a plain `http://` Wi-Fi address is not one. Two local options:

1. **USB cable (recommended).** The headset then opens `http://localhost:5173`, which counts as secure. Needs developer
   mode on the headset and Google's free Android platform tools on this PC (not found on it today). You turn on
   developer mode and allow the PC yourself.
2. **Wi-Fi with a local certificate.** No cable, but the headset shows a security warning.

Every step is checked in three places, and the results are reported separately: automatic tests, the PC simulator,
and your real headset. "Works on Quest 3" is only written after the third.

### Headset checklist

- [ ] Enter, exit and enter again
- [ ] Feet on the ground, sitting and standing
- [ ] Tap every part; pick up with either hand
- [ ] Panel readable from 1.5 m, in Khmer and English
- [ ] Teleport, walk, turn; no stuck movement
- [ ] 10 minutes without discomfort
- [ ] Frame rate noted for the heaviest scene

## 8. Decisions for you

1. **Approach A**, extending what we have? (recommended)
2. **Real size first**, with a "Bigger" button? (recommended) The other choice is to keep objects enlarged.
3. **Plough as the pilot?** (recommended: small, 6 parts, new model) A house would be more impressive but slower.
4. **USB or Wi-Fi** for the headset test?

## Sources

- Meta: [performance best practices](https://developers.meta.com/horizon/documentation/web/webxr-perf-bp/),
  [performance workflow](https://developers.meta.com/horizon/documentation/web/webxr-perf-workflow/),
  [frame rate](https://developers.meta.com/horizon/documentation/web/webxr-frames/),
  [foveation](https://developers.meta.com/horizon/documentation/web/webxr-ffr/)
- react-three/xr: [teleport](https://pmndrs.github.io/xr/docs/tutorials/teleport),
  [handles](https://pmndrs.github.io/xr/docs/handles/introduction),
  [performance](https://pmndrs.github.io/xr/docs/advanced/performance)
- The projects and skills linked in section 2
