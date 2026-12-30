"""Draft first replies. A person always checks these before anything is sent.

They are fixed wording rather than AI writing, so the assistant can't invent advice.
"""
REPLIES = {
    "account": "Thanks for getting in touch. I'll look at your account now. So I can confirm it's you, I'll call you on the number we hold. Please don't send your password in a reply. What message do you see when you try to sign in?",
    "microsoft365": "Thanks for letting us know. Could you tell me which app it is, and whether the same thing happens at office.com in your browser? If you see an error message, a screenshot would help.",
    "hardware": "Sorry about that. Which device is it, and where are you sitting? If you can, turn it off, wait ten seconds and turn it on again, then tell me whether anything changes.",
    "network": "Thanks for reporting this. Is it only you, or are people near you affected too? Please also tell me whether you're on wifi, a cable or the VPN, and roughly when it started.",
    "software": "Thanks for getting in touch. Which program is it, and what were you doing when the problem started? If you're asking for something new to be installed, please say what you need it for.",
}


def draft_reply(category):
    """Security and unsure tickets get no draft: a person should answer those themselves."""
    return REPLIES.get(category)
