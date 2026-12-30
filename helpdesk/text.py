"""Turns a ticket into simple pieces ("features") that the model can count."""
import re

# Very common words that say nothing about the type of problem.
COMMON = set("a an and are as at be but by can for from has have hi i in is it its me my of on or please so that the this to was we with you your".split())


def words(text):
    """'My printers are jammed!' -> ['printer', 'jammed']"""
    text = text.lower().replace("\u2019", "'").replace("wi-fi", "wifi").replace("'", "")
    found = []
    for word in re.findall(r"[a-z0-9]+", text):
        if word in COMMON:
            continue
        # Treat 'printers' and 'printer' as the same word.
        if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        found.append(word)
    return found


def features(text):
    """Single words plus neighbouring pairs, each counted once per ticket."""
    single = words(text)
    pairs = [first + " " + second for first, second in zip(single, single[1:])]
    return sorted(set(single + pairs))
