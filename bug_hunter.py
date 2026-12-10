
import streamlit as st
import random
import copy

from game_generator import generate_challenges
from classic_bug_hunter import CHALLENGES


MISSION_NAMES = [
    "Operation Genesis",
    "Silent Signal",
    "Phantom Protocol",
    "Zero Hour",
    "Operation Eclipse",
    "System Interference",
    "Shadow Protocol",
    "Ghost in the Machine",
    "Operation Nemesis",
    "Dark Horizon",
    "Project Sentinel",
    "Operation Phoenix"
]


CLEAN_CHALLENGES = [
    {
        "title": "Project Sentinel",
        "difficulty": "Easy",
        "xp": 100,
        "code": """def multiply(a, b):
    return a * b

print(multiply(4, 5))""",
        "options": [
            "Undefined variable",
            "Incorrect multiplication",
            "Syntax error",
            "No bug"
        ],
        "answer": 3,
        "hint": "Check the function and its arguments.",
        "explanation": (
            "The function correctly multiplies its arguments."
        ),
        "fix": """def multiply(a, b):
    return a * b

print(multiply(4, 5))""",
        "bug_free": True
    },
    {
        "title": "Dark Horizon",
        "difficulty": "Medium",
        "xp": 150,
        "code": """def average(numbers):
    if not numbers:
        return None

    return sum(numbers) / len(numbers)""",
        "options": [
            "Division by zero",
            "Invalid return statement",
            "Undefined variable",
            "No bug"
        ],
        "answer": 3,
        "hint": "Consider what happens with an empty list.",
        "explanation": (
            "The function checks for an empty list "
            "before calculating the average."
        ),
        "fix": """def average(numbers):
    if not numbers:
        return None

    return sum(numbers) / len(numbers)""",
        "bug_free": True
    }
]


def classic_campaign(count, difficulty, include_clean):

    pool = copy.deepcopy(CHALLENGES)

    if difficulty != "Mixed":
        pool = [
            challenge for challenge in pool
            if challenge["difficulty"] == difficulty
        ]

    clean_pool = copy.deepcopy(CLEAN_CHALLENGES)

    if difficulty != "Mixed":
        clean_pool = [
            challenge for challenge in clean_pool
            if challenge["difficulty"] == difficulty
        ]

    random.shuffle(pool)
    random.shuffle(clean_pool)

    clean_count = (
        min(max(1, count // 5), len(clean_pool))
        if include_clean else 0
    )

    missions = (
            pool[:count - clean_count]
            + clean_pool[:clean_count]
    )

    random.shuffle(missions)

    names = random.sample(
        MISSION_NAMES,
        len(missions)
    )

    for index, challenge in enumerate(missions):

        challenge["title"] = names[index]

        challenge.setdefault("bug_free", False)

        correct = challenge["options"][
            challenge["answer"]
        ]

        if "No bug" not in challenge["options"]:

            wrong_index = next(
                i for i in range(4)
                if i != challenge["answer"]
            )

            challenge["options"][wrong_index] = "No bug"

        random.shuffle(challenge["options"])

        challenge["answer"] = (
            challenge["options"].index(correct)
        )

    if difficulty == "Mixed":

        order = {
            "Easy": 0,
            "Medium": 1,
            "Hard": 2
        }

        missions.sort(
            key=lambda challenge:
            order[challenge["difficulty"]]
        )

    return missions


def get_rank(xp, maximum):

    ratio = xp / maximum if maximum else 0

    if ratio >= 0.90:
        return "Legendary Code Guardian"

    if ratio >= 0.70:
        return "Elite Bug Slayer"

    if ratio >= 0.45:
        return "Code Guardian"

    if ratio >= 0.20:
        return "Bug Hunter"

    return "Recruit"


def start_campaign(missions, hints, source):

    st.session_state["bh_missions"] = missions
    st.session_state["bh_index"] = 0
    st.session_state["bh_xp"] = 0
    st.session_state["bh_correct"] = 0
    st.session_state["bh_streak"] = 0
    st.session_state["bh_best_streak"] = 0
    st.session_state["bh_answered"] = False
    st.session_state["bh_selected"] = None
    st.session_state["bh_hints"] = hints
    st.session_state["bh_source"] = source

    st.session_state["bh_campaign_id"] = (
            st.session_state.get("bh_campaign_id", 0) + 1
    )


def return_to_menu():

    st.session_state.pop("bh_missions", None)


def show_game_setup():

    st.subheader("Configure Your Campaign")

    mode = st.radio(
        "Game Mode",
        ["AI Generated", "Classic"],
        index=0,
        horizontal=True
    )

    col1, col2 = st.columns(2)

    with col1:

        difficulty = st.selectbox(
            "Difficulty",
            ["Easy", "Medium", "Hard", "Mixed"],
            index=3
        )

    with col2:

        count = st.selectbox(
            "Number of Missions",
            [5, 10, 15, 20],
            index=1
        )

    topic = st.selectbox(
        "Programming Topic",
        [
            "All Topics",
            "Syntax Errors",
            "Logic Errors",
            "Runtime Errors",
            "Security Vulnerabilities",
            "Object-Oriented Programming",
            "Data Structures",
            "Algorithms"
        ],
        index=0,
        disabled=mode == "Classic"
    )

    hints = st.checkbox(
        "Enable Hints",
        value=True
    )

    include_clean = st.checkbox(
        "Include Bug-Free Challenges",
        value=True
    )

    if mode == "AI Generated":

        st.info(
            "AI will generate a new campaign using "
            "your selected settings."
        )

        st.caption(
            "AI-generated answer keys may be incorrect. "
            "Challenges are not executed automatically."
        )

    else:

        st.info(
            "Classic Mode uses predefined challenges. "
            "The available mission count may be smaller."
        )

    if st.button(
            "⚔️ Start Campaign",
            type="primary",
            use_container_width=True
    ):

        if mode == "AI Generated":

            with st.spinner(
                    "AI is generating your secret missions..."
            ):

                result = generate_challenges(
                    count=count,
                    difficulty=difficulty,
                    topic=topic,
                    include_clean=include_clean
                )

            if result["success"]:

                start_campaign(
                    result["challenges"],
                    hints,
                    "AI Generated"
                )

                st.rerun()

            else:

                st.error(result["error"])

                st.warning(
                    "AI generation was unsuccessful. "
                    "Try again or select Classic Mode."
                )

        else:

            missions = classic_campaign(
                count,
                difficulty,
                include_clean
            )

            if missions:

                start_campaign(
                    missions,
                    hints,
                    "Classic"
                )

                st.rerun()

            else:

                st.error(
                    "No matching classic missions."
                )


def show_bug_hunter():

    st.markdown(
        '<div class="hero-banner">'
        '<h1>🐛 Bug Hunter</h1>'
        '<p>AI-Powered Training Arena</p>'
        '</div>',
        unsafe_allow_html=True
    )

    if "bh_missions" not in st.session_state:

        show_game_setup()
        return

    missions = st.session_state["bh_missions"]
    index = st.session_state["bh_index"]
    xp = st.session_state["bh_xp"]

    maximum = sum(
        mission["xp"] for mission in missions
    )

    total = len(missions)

    st.caption(
        f'Campaign: {st.session_state["bh_source"]}'
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("🏆 Total XP", xp)

    col2.metric(
        "🎯 Mission",
        f"{min(index + 1, total)}/{total}"
    )

    col3.metric(
        "🔥 Streak",
        st.session_state["bh_streak"]
    )

    st.info(
        f"🛡️ Rank: {get_rank(xp, maximum)}"
    )

    completed = index + int(
        st.session_state["bh_answered"]
        and index < total
    )

    st.progress(completed / total)

    st.divider()

    # Final results
    if index >= total:

        accuracy = (
                           st.session_state["bh_correct"] / total
                   ) * 100

        st.title("🏆 Campaign Complete!")

        st.subheader(get_rank(xp, maximum))

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Final XP",
            f"{xp}/{maximum}"
        )

        col2.metric(
            "Accuracy",
            f"{accuracy:.0f}%"
        )

        col3.metric(
            "Best Streak",
            st.session_state["bh_best_streak"]
        )

        if accuracy == 100:

            st.success(
                "Perfect campaign! Every answer was correct."
            )

        elif accuracy >= 70:

            st.success("Excellent work, Code Guardian!")

        else:

            st.info("Keep training to improve your skills.")

        if st.button(
                "Generate New Campaign",
                type="primary",
                use_container_width=True
        ):

            return_to_menu()
            st.rerun()

        return

    # Current mission
    challenge = missions[index]

    icons = {
        "Easy": "🟢",
        "Medium": "🟡",
        "Hard": "🔴"
    }

    st.caption(f"MISSION {index + 1:02d}")

    st.header(challenge["title"])

    st.write(
        f'{icons[challenge["difficulty"]]} '
        f'{challenge["difficulty"]} | '
        f'{challenge["xp"]} XP'
    )

    st.code(
        challenge["code"],
        language="python",
        line_numbers=True
    )

    st.subheader("Analyze the code")

    st.write(
        "Identify the defect, if one exists."
    )

    answered = st.session_state["bh_answered"]

    campaign_id = st.session_state["bh_campaign_id"]

    selected = st.radio(
        "Choose your answer:",
        options=range(len(challenge["options"])),
        format_func=lambda option:
        challenge["options"][option],
        index=(
            st.session_state["bh_selected"]
            if answered else None
        ),
        disabled=answered,
        key=f"bh_{campaign_id}_{index}"
    )

    if not answered:

        if st.session_state["bh_hints"]:

            with st.expander("💡 Request Hint"):

                st.write(challenge["hint"])

        if st.button(
                "Submit Answer",
                type="primary",
                use_container_width=True,
                disabled=selected is None
        ):

            st.session_state["bh_answered"] = True
            st.session_state["bh_selected"] = selected

            if selected == challenge["answer"]:

                st.session_state["bh_xp"] += (
                    challenge["xp"]
                )

                st.session_state["bh_correct"] += 1
                st.session_state["bh_streak"] += 1

                st.session_state["bh_best_streak"] = max(
                    st.session_state["bh_best_streak"],
                    st.session_state["bh_streak"]
                )

            else:

                st.session_state["bh_streak"] = 0

            st.rerun()

    else:

        if (
                st.session_state["bh_selected"]
                == challenge["answer"]
        ):

            st.success(
                f'Correct! +{challenge["xp"]} XP'
            )

        else:

            st.error(
                "Incorrect! Correct answer: "
                + challenge["options"][challenge["answer"]]
            )

        st.markdown("### Mission Debrief")

        st.write(challenge["explanation"])

        if challenge.get("bug_free", False):

            st.success(
                "This challenge contains no intended bug."
            )

        else:

            st.markdown("### Suggested Corrected Code")

        st.code(
            challenge["fix"],
            language="python",
            line_numbers=True
        )

        if st.session_state["bh_source"] == "AI Generated":

            st.caption(
                "AI-generated solution. "
                "Review for correctness."
            )

        if st.button(
                "Next Mission"
                if index < total - 1
                else "View Final Results",
                type="primary",
                use_container_width=True
        ):

            st.session_state["bh_index"] += 1
            st.session_state["bh_answered"] = False
            st.session_state["bh_selected"] = None

            st.rerun()

    st.divider()

    if st.button("Abandon Campaign"):

        return_to_menu()
        st.rerun()
