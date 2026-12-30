"""The finished assistant: the Mac's AI, a second opinion, safety checks, and a person.

Practice tests showed two things:
- the AI was much better than the keyword rules or a model trained on 150 tickets
- when the AI and the keyword rules disagreed, the AI was often the one that was wrong
So the assistant only sorts a ticket by itself when the two don't disagree.

The first test showed the AI missing security problems when it had to choose between six
types at once. Now it also gets a separate yes/no question about security.
"""
from helpdesk.replies import draft_reply
from helpdesk.rules import sort_with_rules
from helpdesk.safety import DANGER_SIGNS, SECURITY_SIGNS, any_sign, urgency


def handle(text, ai_says, ai_worried=False):
    """ai_says is the AI's category, or None if it couldn't answer.
    ai_worried is its answer to: should a security team look at this?
    """
    rules_say = sort_with_rules(text)
    danger = any_sign(DANGER_SIGNS, text)
    if any_sign(SECURITY_SIGNS, text):
        category, why = "security", "It matched a safety check for security problems."
    elif ai_says == "security" or ai_worried:
        category, why = "security", "The AI thinks it could be a security problem."
    elif ai_says is None:
        category, why = "unsure", "The AI couldn't answer."
    elif rules_say not in (None, ai_says):
        category, why = "unsure", "The AI and the keyword rules disagree."
    elif rules_say is None:
        category, why = ai_says, "The AI chose this, and no keyword pointed anywhere else."
    else:
        category, why = ai_says, "The AI and the keyword rules agree."
    needs_person = danger or category in ("security", "unsure")
    return {
        "category": category,
        "urgency": urgency(text, category),
        "why": why,
        "ai_says": ai_says,
        "rules_say": rules_say,
        "needs_person": needs_person,
        "draft": None if needs_person else draft_reply(category),
    }
