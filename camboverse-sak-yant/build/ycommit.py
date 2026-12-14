"""ycommit.py <nn> <name> <book_page> <use note> : copy one finished yantra into the CamboVerse repo, add its row to the
README table, commit + push to main, and back the same files up to R2. Body GLBs and videos are never saved."""
import sys, os, re, shutil, subprocess
N, NAME, PAGE, USE = sys.argv[1:5]
S = "/tmp/claude-0/-home-user/19a39da9-75be-5ce7-9e24-9382f07ce5d4/scratchpad"; Y = S + "/yant"; D = f"{Y}/y{N}"
R = "/home/user/camboverse"; Q = R + "/camboverse-sak-yant"; P = "komsan-3d/sak-yant/latest-2026-12-13"
def run(*a, **k): return subprocess.run(a, check=True, **k)
run("git", "-C", R, "pull", "-q", "--ff-only", "origin", "main")
files = {f"yantras/{N}/{f}": f"{D}/{f}" for f in ("yantra.svg", "yantra_ink.png", "yantra_lines.png")}
files.update({f"glb/yantra{N}_lines.glb": f"{D}/glb/yantra{N}_lines.glb",
              f"glb/yantra{N}_tattoo_only.glb": f"{D}/glb/yantra{N}_tattoo_only.glb",
              f"previews/yantra{N}-glb-views.jpg": f"{D}/glb/views.jpg"})
for f in ("trace.py", "ydemo.py", "yscene.py", "glbview.py", "ymake.sh", "ycommit.py", "params.txt"):
    files[f"build/{f}"] = f"{Y}/{f}"
for dst, src in files.items():
    os.makedirs(os.path.dirname(f"{Q}/{dst}"), exist_ok=True); shutil.copy(src, f"{Q}/{dst}")
# README: one row per yantra, kept in number order
rd = open(Q + "/README.md").read()
head, rest = rd.split("| # | Yantra | Book page | Status |\n|---|---|---|---|\n", 1)
rows, tail = [], rest
while tail.startswith("|"):
    line, tail = tail.split("\n", 1); rows.append(line)
rows = [r for r in rows if not r.startswith(f"| {int(N)} |")]
rows.append(f"| {int(N)} | {NAME} | {PAGE} | traced, GLB (lines, tattoo alone); {USE} (name to be confirmed) |")
rows.sort(key=lambda r: int(r.split("|")[1]))
rd = head + "| # | Yantra | Book page | Status |\n|---|---|---|---|\n" + "\n".join(rows) + "\n" + tail
rd = re.sub(r"The book has 22 yantra drawings[.;].*\n", f"The book has 22 yantra drawings; {len(rows)} are done.\n", rd)
open(Q + "/README.md", "w").write(rd)
run("git", "-C", R, "add", "camboverse-sak-yant")
an = subprocess.run(["git", "-C", R, "log", "-1", "--format=%an"], capture_output=True, text=True).stdout.strip()
ae = subprocess.run(["git", "-C", R, "log", "-1", "--format=%ae"], capture_output=True, text=True).stdout.strip()
msg = (f"Sak yant: yantra {N} {NAME} (book p.{PAGE}) traced, with GLBs\n\n"
       "Traced from វេទមន្តខ្មែរ / KHMER MAGIC; flat-lines and tattoo-alone GLBs (no body GLB).\n\n"
       "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
       "Claude-Session: https://claude.ai/code/session_01PhrEb5dAeW8aVeE3qBMV83\n")
run("git", "-C", R, "-c", f"user.name={an}", "-c", f"user.email={ae}", "commit", "-q", "-F", "-", input=msg.encode())
for i in range(4):
    if subprocess.run(["git", "-C", R, "push", "-q", "origin", "main"]).returncode == 0: break
else: sys.exit("push failed")
print(subprocess.run(["git", "-C", R, "log", "-1", "--oneline"], capture_output=True, text=True).stdout.strip())
for dst in list(files) + ["README.md"]:
    subprocess.run(["python3", "-I", "r2.py", "put", f"{Q}/{dst}", f"{P}/{dst}"], cwd=S + "/tools", check=True,
                   capture_output=True)
print("r2 ok", len(files) + 1)
