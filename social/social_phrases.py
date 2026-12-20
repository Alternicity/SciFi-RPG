#social.social_phrases.py
ORGANIZATIONAL_PHRASES = {
    # (observer_class, subject_class): phrase
    ("Boss", "Captain"):      "I run their crew",
    ("Boss", "GangMember"):   "I am their boss",
    ("Captain", "GangMember"):"I am their captain",
    ("Captain", "Boss"):      "they are my boss",
    ("GangMember", "Captain"):"they are my captain",
    ("GangMember", "Boss"):   "they are my boss",

}


""" Removed from above
("Boss", "Boss"):         "we are peers in command",
("Captain", "Captain"):   "we are peers in command",
("GangMember", "GangMember"): "we are peers", """

from social.kinship import children_of, parents_of, siblings_of

def phrase_for_relation(observer, subject):
    """
    Return a short human-readable phrase describing how `observer`
    relates to `subject`, based on observer.social_memory only.

    Pure: no side effects, no writes. Safe for terminal + GUI.

    Returns None if no relation exists or phrase is unavailable.
    """
    if observer is None or subject is None:
        return None
    if not hasattr(observer, "social_memory") or observer.social_memory is None:
        return None

    rel = observer.social_memory.peek_relation(subject)  # read-only, no ghost rows
    if rel is None:
        return None

    # Kinship takes precedence over organizational / generic phrases.
    if subject in getattr(observer, "children", []):
        return "my son" if subject.sex == "male" else "my daughter"
    if subject in getattr(observer, "parents", []):
        return "my father" if subject.sex == "male" else "my mother"
    if subject in siblings_of(observer):
        return "my brother" if subject.sex == "male" else "my sister"

    """ if rel.current_type == "enemy":
        return "they are my enemy"
    if rel.current_type == "family":
        return "they are family"
    if rel.current_type == "partner":
        return "they are my partner" """

    key = (type(observer).__name__, type(subject).__name__)
    if key in ORGANIZATIONAL_PHRASES:
        return ORGANIZATIONAL_PHRASES[key]
    # Better: use subject's relation to observer for perspective
    subj_rel = subject.social_memory.peek_relation(observer) if hasattr(subject, "social_memory") else None
    subj_type = subj_rel.current_type if subj_rel is not None else None

    if rel.current_type == "leader" and subj_type == "subordinate":
        return "I am their leader"
    if rel.current_type == "subordinate" and subj_type == "leader":
        return "they are my leader"
    if rel.current_type == "leader" and subj_type == "leader":
        return "we are peers in command"
    if rel.current_type == "subordinate" and subj_type == "subordinate":
        return "we are peers"
    if rel.current_type == "coworker" and subj_type == "coworker":
        return "we are coworkers"
    if rel.current_type == "enemy":
        return "they are my enemy"
    if rel.current_type == "family":
        return "they are family"
    if rel.current_type == "partner":
        return "they are my partner"
    if rel.current_type == "acquaintance":
        return None  # too generic to phrase
    return None