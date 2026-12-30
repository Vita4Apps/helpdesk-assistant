"""Approach 3: asks the language model built into the Mac (Apple Intelligence).

It runs on the computer itself, so tickets are never sent to another company.
"""
import subprocess
from pathlib import Path

FOLDER = Path(__file__).parent.parent / "apple_ai"


class AppleAI:
    def __init__(self):
        program, source = FOLDER / "sort", FOLDER / "sort.swift"
        if not program.exists() or program.stat().st_mtime < source.stat().st_mtime:
            subprocess.run(["xcrun", "-sdk", "macosx", "swiftc", "-parse-as-library", str(source), "-o", str(program)], check=True)
        self.running = subprocess.Popen([str(program)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)

    def ask(self, text):
        """Returns (category, could this be a security problem?). Both are None if the AI refused."""
        try:
            self.running.stdin.write(" ".join(text.split()) + "\n")
            answer = self.running.stdout.readline().strip()
        except (BrokenPipeError, ValueError):
            return None, None
        if not answer or answer.startswith("refused"):
            return None, None
        category, security = answer.split("|")
        return category, security == "true"

    def close(self):
        self.running.stdin.close()
        self.running.wait(timeout=10)
        self.running.stdout.close()
