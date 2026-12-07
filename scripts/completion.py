"""ollama routes a THINKING model's output to `reasoning`, not `content`.

Every reader of an ollama response must accept both fields. A reader that
checks only `content` sees an empty string for a thinking model, which
condemns a good model as a runaway or as an evaluator that "accepts every
flawed design". This has now caused a false result twice - keep one helper.
"""


def completion_text(message):
    """A model's answer, from either field, with content preferred."""
    return ((message.get("content") or message.get("reasoning") or "")
            .strip())
