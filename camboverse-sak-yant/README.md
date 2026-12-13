# CamboVerse សាក់យ័ន្ត: Khmer yantra in 3D, and on the body

Khmer yantra (យ័ន្ត) drawings, traced into clean vector lines, shown in 3D and applied as a tattoo (សាក់យ័ន្ត) on a 3D
human body. The demo video puts the yantra on the left and the body on the right.

> ⚠️ **Draft.** The only source is the book **វេទមន្តខ្មែរ / KHMER MAGIC**, compiled by អគ្គទត្តោ គល់-សុភាព
> (ខេត្តកំពង់ឆ្នាំង, 2015). The lines are the book's: traced from the scan, only cleaned and smoothed. No letters
> were added or redrawn. No Thai or other non-Khmer designs are used. The CamboVerse Center checks the names and letters.

| # | Yantra | Book page | Status |
|---|---|---|---|
| 5 | យ័ន្តទិព្វចក្រ | 45 | traced, 3D demo v2 (name to be confirmed) |

The book has 22 yantra drawings. The others will follow.

![Yantra 5: on cloth (left), as a tattoo on the upper back (right)](previews/yantra05-demo-v2.jpg)

## Files
- `yantras/05/yantra.svg`: the traced vector lines.
- `yantras/05/yantra_ink.png`: black ink on a transparent background (4096 px), used as the tattoo texture.
- `yantras/05/yantra_lines.png`: black on white, for printing and checking.
- `build/trace.py`: scan → vector (potrace) and the 4096 px ink image.
- `build/yscene.py`: Blender scene. `left` is the yantra as raised ink on cloth with a red border; `right` is the
  MakeHuman base body (CC0, from the MPFB 2 add-on) with the yantra on the upper back, 23 cm wide, and a dark red
  សំពត់. The tattoo is projected from behind onto the back. Both sway slowly; the back always faces the camera.
- `build/ycut.py`: joins the two panels side by side and adds the Khmer and English labels and the source line.

## Rebuild
The video is not in the repository (`.mp4` is ignored). Needs Blender 5 (`bpy`), Pillow, OpenCV, `potracer`, ffmpeg,
Noto Sans Khmer (set `KH_FONT`), and MPFB 2 unzipped (for `data/3dobjs/base.obj`).
```bash
python trace.py page46.png 45,28,665,612 ../yantras/05
python yscene.py -- left 1-300 out/L/f 960 1080 32 ../yantras/05 /path/to/mpfb
python yscene.py -- right 1-300 out/R/f 960 1080 32 ../yantras/05 /path/to/mpfb
python ycut.py out/L out/R yantra05_demo.mp4
```
