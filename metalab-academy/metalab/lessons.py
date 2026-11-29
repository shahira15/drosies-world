import importlib, pkgutil
from pathlib import Path
from . import curriculum

_CACHE = {}
def load():
    if _CACHE:
        return _CACHE
    cdir = Path(__file__).resolve().parent.parent / "content"
    for m in pkgutil.iter_modules([str(cdir)]):
        if m.name.startswith("lesson_"):
            L = importlib.import_module(f"content.{m.name}").LESSON
            _CACHE[L["id"]] = L
        elif m.name.startswith("lessons_"):           # multi-lesson modules: LESSONS = [dict, ...]
            for L in importlib.import_module(f"content.{m.name}").LESSONS:
                if L["id"] in _CACHE: raise ValueError(f"duplicate lesson id {L['id']}")
                _CACHE[L["id"]] = L
    _apply_extensions(_CACHE)
    _apply_quiz_feedback(_CACHE)
    _balance_answers(_CACHE)
    curriculum.mark_drafted(_CACHE.keys())
    return _CACHE


_LIST_FIELDS = ("mistakes", "misconceptions", "exercises", "checklist", "controversies", "assumptions", "decision_tree", "examples", "quiz", "further")
def _apply_extensions(cache):
    """content/extensions.py: deepening paragraphs/items appended to existing lessons (never replaces)."""
    try: from content.extensions import EXT
    except ImportError: return
    try: from content.extensions_v05 import EXT05
    except ImportError: EXT05 = {}
    for n, e in [*EXT.items(), *EXT05.items()]:
        L = cache[n]
        for k, v in e.items():
            if k.endswith("_add"):
                f = k[:-4]
                if f in ("plain", "intermediate", "advanced", "worked_example"): L[f] = L[f] + "\n\n" + v
                elif f in _LIST_FIELDS: L[f] = list(L[f]) + list(v)
                else: raise ValueError(f"unknown extension field {k}")
            else: L[k] = v


def _apply_quiz_feedback(cache):
    """content/qf_*.py: FB = {lesson_id: [explanation or None per quiz item]} - teaching explanations (why right, why tempting wrong answers fail).
    None keeps the original text. Length must match the quiz (checked by tests)."""
    for m in pkgutil.iter_modules([str(Path(__file__).resolve().parent.parent / "content")]):
        if not m.name.startswith("qf_"): continue
        for n, ex in importlib.import_module(f"content.{m.name}").FB.items():
            if len(ex) != len(cache[n]["quiz"]): raise ValueError(f"quiz feedback length mismatch for lesson {n}")
            for q, e in zip(cache[n]["quiz"], ex):
                if e: q["why"] = e


def _balance_answers(cache):
    """v0.5: 393 of 477 authored quiz answers were option A, which a learner can exploit. The correct option is moved to a deterministic position
    (lesson id + item index) rotating through A-D; other options keep their relative order. Content is unchanged."""
    for n, L in cache.items():
        for i, q in enumerate(L["quiz"]):
            if q.get("_balanced"): continue
            k = len(q["opts"]); tgt = (n + i) % k; correct = q["opts"][q["ans"]]; rest = [o for j, o in enumerate(q["opts"]) if j != q["ans"]]
            q["opts"] = rest[:tgt] + [correct] + rest[tgt:]; q["ans"] = tgt; q["_balanced"] = True
