#!/usr/bin/env python3
"""M4 style-fidelity eval sheet. Renders the run's per-thread reasoning
(SEED idea -> WIREFRAME model -> SIMULATE verdict/reason -> RESOLVE concept)
into an HTML scoring sheet for GodGuy, with a 1-5 rubric on the profile's
dimensions: divergent breadth, cross-domain analogy, simulative rigor,
convergence discipline, and overall voice."""
import json, os, re, sys, html
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=sys.argv[1] if len(sys.argv)>1 else os.path.join(ROOT,"results/native-map.json")
problem=sys.argv[2] if len(sys.argv)>2 else ("A multirotor drone vibrates at hover throttle, "
    "blurring the camera feed. Diagnose the cause and propose a fix via cross-domain analogy.")
d=json.load(open(src))
def tag(text, name):
    m=re.findall(re.escape(name)+r"\s*:\s*(.*)", text.replace("*",""), re.IGNORECASE)
    return m[-1].strip() if m else ""
def esc(s): return html.escape(s or "")
threads=d["threads"]
rows=[]
for t in threads:
    c=t.get("content") or ""
    rows.append({"tid":t["tid"],"status":t["status"],"hist":t.get("history") or [],
        "idea":tag(c,"IDEA"),"model":tag(c,"MODEL"),"verdict":tag(c,"VERDICT"),
        "reason":tag(c,"REASON"),"concept":tag(c,"CONCEPT"),"tokens":t.get("tokens",0)})
res=[r for r in rows if r["status"]=="resolved"]; pr=[r for r in rows if r["status"]=="pruned"]
def card(r):
    v=r["verdict"].split()[0].lower() if r["verdict"] else ""
    return f"""<div class="card {r['status']}">
<div class="ch"><b>{r['tid']}</b> <span class="st {r['status']}">{r['status']}</span>
<span class="tk">{r['tokens']} tok</span></div>
<div class="ph"><span class="k">SEED</span> {esc(r['idea'])}</div>
<div class="ph"><span class="k">WIREFRAME</span> {esc(r['model'])}</div>
<div class="ph"><span class="k">SIM</span> <b>{esc(v)}</b> — {esc(r['reason'])}</div>
<div class="ph"><span class="k">RESOLVE</span> {esc(r['concept'])}</div>
</div>"""
doc=f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>SynthMind M4 — fidelity eval</title>
<style>body{{background:#0d1117;color:#c9d1d9;font:14px/1.45 system-ui;margin:0;padding:20px}}
h1{{color:#58a6ff;font-size:20px}} .prob{{background:#161b22;border:1px solid #30363d;padding:12px;border-radius:8px;margin:10px 0 18px}}
.card{{background:#161b22;border:1px solid #30363d;border-left:4px solid #58a6ff;padding:9px 12px;border-radius:6px;margin:8px 0}}
.card.resolved{{border-left-color:#3fb950}} .card.pruned{{border-left-color:#f85149}}
.ch{{font-size:13px;margin-bottom:4px}} .st{{font-size:11px;padding:1px 7px;border-radius:9px;margin-left:6px}}
.st.resolved{{background:#1b3a28;color:#3fb950}} .st.pruned{{background:#3a1d1d;color:#f85149}}
.tk{{color:#8b949e;font-size:11px;float:right}} .ph{{margin:3px 0;font-size:13px}} .k{{color:#58a6ff;font-size:10.5px;display:inline-block;width:78px}}
.rubric{{background:#161b22;border:1px solid #30363d;padding:12px;border-radius:8px;margin-top:20px}}
.rubric h2{{color:#58a6ff;font-size:15px;margin:0 0 8px}} .rubric li{{margin:5px 0}}
</style></head><body>
<h1>SynthMind — M4 style-fidelity eval</h1>
<div class="prob"><b>Problem:</b> {esc(problem)}</div>
<p><b>{len(threads)} threads · {len(res)} resolved · {len(pr)} pruned.</b> Score each dimension 1–5 (5 = reads exactly like GodGuy).</p>
{''.join(card(r) for r in rows)}
<div class="rubric"><h2>Scoring rubric — GodGuy's profile</h2><ol>
<li><b>Divergent breadth</b> — genuinely distinct angles, not 24 near-duplicates.</li>
<li><b>Cross-domain analogy</b> — bridges fields (engine↔motor, structure↔physics).</li>
<li><b>Simulative rigor</b> — SIMULATE tests against real physics, not hand-waves.</li>
<li><b>Convergence discipline</b> — leads with the standard viable fix, prunes exotics.</li>
<li><b>Overall voice</b> — physics-bridged, precise, no fluff; sounds like you.</li>
</ol><p>Reply with five numbers (e.g. "4 5 3 4 5") + any notes.</p></div>
</body></html>"""
out=os.path.join(ROOT,"results/eval-sheet.html")
open(out,"w").write(doc)
print("WROTE",out,"threads",len(threads),"resolved",len(res),"pruned",len(pr))
