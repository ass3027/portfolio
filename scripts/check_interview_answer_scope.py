"""Reject staged edits to user-written interview answers unless explicitly scoped."""

import argparse
from pathlib import PurePosixPath
import re
import subprocess
import sys


def git(*args):
    return subprocess.run(
        ["git", *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False
    )


def protected_answers(text):
    questions = list(re.finditer(r"(?m)^## (Q\d+)\b", text))
    answers = {}
    for index, question in enumerate(questions):
        end = questions[index + 1].start() if index + 1 < len(questions) else len(text)
        block = text[question.end():end]
        answer = re.search(
            r"(?ms)^### 내 답변[ \t]*\n(.*?)(?=^#{1,3}[ \t]|^<a id=|\Z)",
            block,
        )
        if answer:
            answers[question.group(1)] = answer.group(1).strip("\n")
    return answers


def read_revision(revision, path):
    result = git("show", f"{revision}:{path}")
    if result.returncode:
        raise RuntimeError(f"Cannot read {revision}:{path}")
    return result.stdout.decode("utf-8-sig").replace("\r\n", "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--allow-my-answer", action="append", default=[], metavar="PATH#QNUMBER",
        help="Allow only an explicitly user-authorized answer change; repeat if needed.",
    )
    args = parser.parse_args()
    allowed = set(args.allow_my_answer)
    for scope in allowed:
        if not re.fullmatch(r"interview/(?:[^/#]+/)+answers\.md#Q\d+", scope):
            parser.error(f"Invalid answer scope: {scope}")

    changes = git("diff", "--cached", "--name-status", "--no-renames", "-z")
    if changes.returncode:
        print("Cannot inspect staged changes.", file=sys.stderr)
        return 2
    fields = changes.stdout.decode("utf-8").split("\0")
    blocked = []
    for index in range(0, len(fields) - 1, 2):
        status, path = fields[index:index + 2]
        file = PurePosixPath(path)
        if file.name != "answers.md" or file.parts[0] != "interview":
            continue
        before = {} if status == "A" else protected_answers(read_revision("HEAD", path))
        after = {} if status == "D" else protected_answers(read_revision("", path))
        for question in sorted(before.keys() | after.keys()):
            scope = f"{path}#{question}"
            if before.get(question) != after.get(question) and scope not in allowed:
                blocked.append(scope)

    if blocked:
        print("Blocked: staged changes modify user-written '내 답변' sections:", file=sys.stderr)
        for scope in blocked:
            print(f"  {scope}", file=sys.stderr)
        print("Unstage those edits. Exceptions require explicit user authorization.", file=sys.stderr)
        return 1
    print("Interview answer scope check passed.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, UnicodeDecodeError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
