"""Approach 2: a small machine learning model (Naive Bayes), written from scratch.

It learns from labelled tickets. For each category it works out how common each word is,
then asks: "which category makes the words in this new ticket most likely?"
"""
import json
import math
from collections import Counter

from helpdesk.text import features


class TicketModel:
    def __init__(self, smoothing=0.3):
        # Smoothing stops a word the model has never seen from ruling a category out completely.
        self.smoothing = smoothing

    def train(self, texts, categories):
        self.categories = sorted(set(categories))
        self.tickets = Counter(categories)
        self.counts = {name: Counter() for name in self.categories}
        for text, category in zip(texts, categories):
            self.counts[category].update(features(text))
        self.known = set().union(*self.counts.values())
        self.totals = {name: sum(self.counts[name].values()) for name in self.categories}
        return self

    def word_score(self, word, category):
        """How strongly this word points to this category (a log probability)."""
        top = self.counts[category][word] + self.smoothing
        return math.log(top / (self.totals[category] + self.smoothing * len(self.known)))

    def probabilities(self, text):
        found = [word for word in features(text) if word in self.known]
        everything = sum(self.tickets.values())
        scores = {
            name: math.log(self.tickets[name] / everything) + sum(self.word_score(w, name) for w in found)
            for name in self.categories
        }
        highest = max(scores.values())
        share = {name: math.exp(score - highest) for name, score in scores.items()}
        total = sum(share.values())
        return {name: value / total for name, value in share.items()}

    def reasons(self, text, category, limit=4):
        """The words that pushed the model towards this category, strongest first."""
        others = [name for name in self.categories if name != category]
        found = []
        for word in features(text):
            if self.counts[category][word] == 0:
                continue
            average = sum(self.word_score(word, name) for name in others) / len(others)
            found.append((self.word_score(word, category) - average, word))
        return [word for strength, word in sorted(found, reverse=True)[:limit] if strength > 0]

    def save(self, path):
        data = {
            "smoothing": self.smoothing,
            "categories": self.categories,
            "tickets": dict(self.tickets),
            "counts": {name: dict(sorted(self.counts[name].items())) for name in self.categories},
        }
        with open(path, "w") as file:
            json.dump(data, file, indent=1)

    @classmethod
    def load(cls, path):
        with open(path) as file:
            data = json.load(file)
        model = cls(data["smoothing"])
        model.categories = data["categories"]
        model.tickets = Counter(data["tickets"])
        model.counts = {name: Counter(words) for name, words in data["counts"].items()}
        model.known = set().union(*model.counts.values())
        model.totals = {name: sum(model.counts[name].values()) for name in model.categories}
        return model
