"""Approach 1: simple keyword rules. This is the baseline the AI has to beat."""
from helpdesk.text import words

KEYWORDS = {
    "security": "phishing virus hacked stolen spam trojan leaked scam suspicious antivirus".split(),
    "account": "password login username locked account access permission pin".split(),
    "microsoft365": "outlook teams team email excel word onedrive sharepoint powerpoint calendar mailbox".split(),
    "network": "wifi internet vpn network connection server drive".split(),
    "hardware": "printer laptop monitor screen keyboard mouse battery charger headset webcam".split(),
    "software": "install app program licence update crash software browser".split(),
}


def sort_with_rules(text):
    """Pick the category with the most keyword matches, or None if nothing matches."""
    found = words(text)
    scores = {name: sum(word in keywords for word in found) for name, keywords in KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else None
