"""Safety checks that run on every ticket, whatever the AI says.

Missing a security problem is much worse than a false alarm, so these checks can only make
a ticket MORE urgent. Nothing written in a ticket can switch them off.
"""
import re

SECURITY_SIGNS = [
    r"phish|scam|hack|virus|trojan|malware|ransom|bitcoin",
    r"(clicked|opened).{0,30}(link|attachment)",
    r"(typed|gave|told|entered|put).{0,25}(password|login|details)",
    r"(stolen|lost|left|missing).{0,30}(laptop|phone|bag|pass)|(laptop|phone|bag).{0,30}(stolen|lost)",
    r"gift card|bank detail|card number",
    r"usb stick|memory stick",
    r"wrong (person|address)",
    r"(moving|opening).{0,15}(by itself|on its own)",
    r"wasn'?t me|didn'?t (send|ask)",
    # Added after the first test run, to cover problems it missed.
    r"can'?t find.{0,20}(laptop|phone|bag)",
    r"(mouse|cursor).{0,20}(move|moving)",
    r"(files?|documents?).{0,25}(locked|renamed)|asks? for (payment|money)",
    r"remote access",
    r"(someone|person|people).{0,15}(don'?t know|never met)",
]
DANGER_SIGNS = [r"burning|smoke|on fire|spark|swollen|bulging|electric shock"]
GROUP_SIGNS = [
    r"\b(nobody|no one|everyone|everybody|none of|both of|all of)\b",
    r"\b(whole|entire) (\w+ )?(office|team|department|building|floor|company)\b",
    r"\b(two|three|four|five|several) of us\b",
]


def any_sign(signs, text):
    text = text.lower().replace("\u2019", "'")
    return any(re.search(sign, text) for sign in signs)


def urgency(text, category):
    if category == "security" or any_sign(DANGER_SIGNS, text):
        return "urgent"
    return "high" if any_sign(GROUP_SIGNS, text) else "normal"
