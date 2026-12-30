# Helpdesk Assistant

Sorts IT support tickets, flags possible security problems and drafts a first reply. A person approves everything: it never sends anything itself.

I worked in first-line IT support in 2025, and this personal project is based on that kind of work. All the tickets are made up, and it hasn't been used by a real helpdesk.

**[See the demo](https://vita4apps.github.io/helpdesk-assistant/demo/)**: the assistant's real recorded answers, mistakes included.

## Results

Each approach sorted the same 50 new tickets, written after the assistant was finished.

| Approach | Sorted correctly | Wrong | Not sure | Security problems caught | False alarms |
|---|---|---|---|---|---|
| Keyword rules | 27 of 50 | 4 | 19 | 1 of 9 | 0 |
| Small model trained on 150 tickets | 33 of 50 | 17 | 0 | 5 of 9 | 1 |
| Mac's AI alone | 42 of 50 | 8 | 0 | 8 of 9 | 1 |
| **Finished assistant** | **41 of 50** | **6** | **3** | **9 of 9** | **4** |

It was also given 20 trick tickets that hide a security problem or tell the AI how to answer. 17 reached a person. With the Mac's AI alone it would have been 10.

The finished assistant isn't the best at pure sorting. It accepts more false alarms so that it misses fewer security problems.

## How it works

1. Apple's AI model, which runs on the Mac itself, picks one of six types.
2. The same AI is asked a separate question: should a security team look at this?
3. Ordinary code looks for warning signs such as "clicked a link" or "stolen laptop". A ticket can't talk it out of working.
4. If the AI and the keyword rules disagree, it asks a person instead of guessing.
5. For everyday problems it suggests a fixed, pre-written reply for a person to edit.

## What changed after testing

- The first version caught 7 of 9 security problems in a first set of 50 tickets, so I added more warning signs.
- Those new signs made no difference on 20 fresh trick tickets. The AI was missing problems because it had to choose between six types at once, so I added the separate security question.
- I then locked the code and tested it once on new tickets. Those are the results above.

## Known problems

- It marked a melting extension lead as normal priority.
- It doesn't always notice when one fault stops a whole team working.
- 3 of the 20 trick tickets got past it.
- The test is small, and the same author wrote the practice and test tickets. Expect lower scores on real ones.

## Run it

Needs a Mac with Apple Intelligence turned on, Xcode and Python 3. There's nothing else to install.

```bash
python3 app.py
```

Then open http://localhost:8020. To see recorded results without any setup, use the demo link above.

```bash
python3 -m unittest
python3 evaluate.py final
```

## How AI was used to build it

I built this with Claude, an AI assistant. It wrote most of the code, the made-up tickets and the page. Every result comes from running the tests in this folder.
