
import os
import json
import random
import ast

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


XP_VALUES = {
    "Easy": 100,
    "Medium": 150,
    "Hard": 200
}


def validate_challenges(challenges, count, difficulty, include_clean):

    if not isinstance(challenges, list):
        raise ValueError("Invalid challenge format.")

    if len(challenges) != count:
        raise ValueError("Incorrect number of challenges.")

    required_fields = {
        "title", "difficulty", "code", "options",
        "answer", "hint", "explanation", "fix",
        "bug_free"
    }

    clean_count = 0
    titles = set()

    for challenge in challenges:

        if not isinstance(challenge, dict):
            raise ValueError("Invalid challenge.")

        if not required_fields.issubset(challenge):
            raise ValueError("Incomplete challenge.")

        for field in [
            "title", "code", "hint", "explanation", "fix"
        ]:
            if not isinstance(challenge[field], str):
                raise ValueError("Invalid text field.")

            if not challenge[field].strip():
                raise ValueError("Empty challenge field.")

        title = challenge["title"].strip().lower()

        if title in titles:
            raise ValueError("Duplicate mission name.")

        titles.add(title)

        if challenge["difficulty"] not in XP_VALUES:
            raise ValueError("Invalid difficulty.")

        if difficulty != "Mixed":
            if challenge["difficulty"] != difficulty:
                raise ValueError("Incorrect difficulty.")

        options = challenge["options"]

        if not isinstance(options, list) or len(options) != 4:
            raise ValueError("Expected four answer choices.")

        if not all(
                isinstance(option, str) and option.strip()
                for option in options
        ):
            raise ValueError("Invalid answer choices.")

        if len(set(option.strip().lower()
                   for option in options)) != 4:
            raise ValueError("Duplicate answer choices.")

        answer = challenge["answer"]

        if type(answer) is not int or not 0 <= answer < 4:
            raise ValueError("Invalid answer index.")

        if type(challenge["bug_free"]) is not bool:
            raise ValueError("Invalid bug-free indicator.")

        correct_option = options[answer].strip().lower()

        if challenge["bug_free"]:

            clean_count += 1

            if correct_option != "no bug":
                raise ValueError("Incorrect clean-code answer.")

            ast.parse(challenge["code"])

        elif correct_option == "no bug":
            raise ValueError("Inconsistent answer key.")

        # Verify corrected code has valid Python syntax.
        # This does not execute the code.
        ast.parse(challenge["fix"])

        challenge["xp"] = XP_VALUES[
            challenge["difficulty"]
        ]

        # Randomize answer positions while preserving
        # the correct answer.
        indexed_options = list(enumerate(options))

        random.shuffle(indexed_options)

        challenge["options"] = [
            option for _, option in indexed_options
        ]

        challenge["answer"] = next(
            index
            for index, (original_index, _) in
            enumerate(indexed_options)
            if original_index == answer
        )

    if include_clean and clean_count != max(1, count // 5):
        raise ValueError("Incorrect number of clean missions.")

    if not include_clean and clean_count:
        raise ValueError("Unexpected clean-code mission.")

    if difficulty == "Mixed":

        levels = {
            challenge["difficulty"]
            for challenge in challenges
        }

        if levels != set(XP_VALUES):
            raise ValueError("Expected mixed difficulty.")

        difficulty_order = {
            "Easy": 0,
            "Medium": 1,
            "Hard": 2
        }

        challenges.sort(
            key=lambda challenge:
            difficulty_order[challenge["difficulty"]]
        )

    return challenges


def generate_challenges(
        count=10,
        difficulty="Mixed",
        topic="All Topics",
        include_clean=True
):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return {
            "success": False,
            "challenges": [],
            "error": "Groq API key was not found."
        }

    clean_count = max(1, count // 5) if include_clean else 0

    try:

        client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
            timeout=120.0,
            max_retries=1
        )

        prompt = f"""
You are a Python programming instructor creating
challenges for a game called Bug Hunter.

Generate exactly {count} multiple-choice Python
debugging challenges.

Difficulty: {difficulty}
Programming topic: {topic}
Bug-free challenges: exactly {clean_count}

Requirements:

1. Give every mission a creative, mysterious name.
2. Never reveal the bug in the mission title.
3. Use names such as Operation Eclipse,
   Phantom Protocol, or Silent Signal.
4. Generate short Python examples.
5. Include exactly four distinct answer choices.
6. Provide exactly one correct answer.
7. Use a zero-based answer index from 0 to 3.
8. Include a helpful hint.
9. Explain why the answer is correct.
10. Provide syntactically valid corrected Python code.
11. Include "No bug" as an answer choice in every mission.
12. For bug-free missions, the correct answer must
    be "No bug" and the fix must be the original code.
13. Make the intended behavior clear where necessary.
14. Do not introduce unrelated bugs.
15. For Mixed difficulty, include Easy, Medium,
    and Hard challenges.
16. Avoid destructive code and real credentials.
17. Do not execute any code.
18. Do not use Markdown code fences inside JSON fields.

Return only a JSON object with this structure:

{{
    "challenges": [
        {{
            "title": "Operation Eclipse",
            "difficulty": "Easy",
            "code": "Python source code",
            "options": [
                "Answer A",
                "Answer B",
                "Answer C",
                "No bug"
            ],
            "answer": 0,
            "hint": "A helpful clue",
            "explanation": "Explanation of the answer",
            "fix": "Corrected Python source code",
            "bug_free": false
        }}
    ]
}}
"""

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": prompt
                },
                {
                    "role": "user",
                    "content": (
                        "Generate a new Bug Hunter campaign."
                    )
                }
            ],
            response_format={"type": "json_object"},
            temperature=0.8,
            max_completion_tokens=12000
        )

        content = response.choices[0].message.content

        data = json.loads(content)

        challenges = validate_challenges(
            data["challenges"],
            count,
            difficulty,
            include_clean
        )

        return {
            "success": True,
            "challenges": challenges,
            "error": None
        }

    except Exception as error:

        return {
            "success": False,
            "challenges": [],
            "error": (
                f"Mission generation failed: "
                f"{type(error).__name__}"
            )
        }
