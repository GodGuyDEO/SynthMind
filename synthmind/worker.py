"""Phase worker: drives ONE phase of a thread through the backend.
Resource decisions (budget, transition) belong to code; the model makes
the intellectual content decision. Reuses the neuroweaver backend surface
(chat -> {text, eval_count, cancelled})."""
from .prompts import phase_messages, extract_tag, TAGS
from .phases import budget


async def run_phase(thread, backend, problem, seed=0, temperature=0.7):
    phase = thread.phase
    msgs = phase_messages(phase, problem, thread.content)
    res = await backend.chat(msgs, seed=seed, temperature=temperature,
                             max_tokens=budget(phase))
    text = res.get("text", "")
    tag = extract_tag(text, TAGS[phase])
    thread.content = (thread.content + "\n" + text).strip()
    tokens = res.get("eval_count", 0)
    thread.tokens_spent += tokens
    return {"phase": phase, "text": text, "tag": tag, "tokens": tokens,
            "cancelled": res.get("cancelled", False)}
