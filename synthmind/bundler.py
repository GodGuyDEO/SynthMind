"""Auto-conflict-bundling (OUTLINE §8, M3). The profile: conflicting threads
are bundled together for later analysis, resolution via simulation. When
threads resolve with contradictory claims, an LLM judge detects the conflict
and the MindMap bundles them (never excludes — members stay accessible)."""
from .prompts import extract_tag

CONCEPT_MAX_CHARS = 800  # bound concepts: full RESOLVE text can exceed a slot context (llama-server 400)

CONFLICT_SYSTEM = ("You are a conflict detector. Two resolved concepts for the "
                   "same problem are given. Do they make CONTRADICTORY claims "
                   "(cannot both be true)? The VERY LAST line must be exactly: "
                   "CONFLICT: yes|no")


class ConflictBundler:
    def __init__(self, judge):
        self.judge = judge

    async def conflicts(self, a, b, problem):
        ca = (a.content or "")[:CONCEPT_MAX_CHARS]
        cb = (b.content or "")[:CONCEPT_MAX_CHARS]
        msgs = [{"role": "system", "content": CONFLICT_SYSTEM},
                {"role": "user", "content": f"PROBLEM: {problem}\nCONCEPT A: {ca}\nCONCEPT B: {cb}\nDo they contradict?"}]
        r = await self.judge.chat(msgs, max_tokens=150, temperature=0.0)
        v = (extract_tag(r["text"], "CONFLICT") or "no").split()[0].lower()
        return v == "yes"

    async def bundle_conflicts(self, mm, problem):
        resolved = mm.by_status("resolved")
        bundled = []
        for i in range(len(resolved)):
            for j in range(i + 1, len(resolved)):
                a, b = resolved[i], resolved[j]
                if a.status != "resolved" or b.status != "resolved":
                    continue   # already bundled in an earlier pair
                if await self.conflicts(a, b, problem):
                    bundled.append(mm.bundle(a.tid, b.tid,
                                             reason="conflicting resolved concepts"))
        return bundled
