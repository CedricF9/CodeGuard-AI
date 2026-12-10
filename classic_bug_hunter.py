
import streamlit as st


CHALLENGES = [
    {
        "title": "The Missing Variable",
        "difficulty": "Easy",
        "xp": 100,
        "code": """def calculate_total(price, quantity):
    total = price * quantity
    return result""",
        "options": [
            "Incorrect multiplication",
            "Undefined variable",
            "Missing parameter",
            "No bug"
        ],
        "answer": 1,
        "hint": "Look at the variable being returned.",
        "explanation": (
            "The function defines total but returns result, "
            "which has not been defined."
        ),
        "fix": """def calculate_total(price, quantity):
    total = price * quantity
    return total"""
    },
    {
        "title": "The Missing Colon",
        "difficulty": "Easy",
        "xp": 100,
        "code": """def greet(name)
    print("Hello", name)""",
        "options": [
            "Incorrect print statement",
            "Missing variable",
            "Missing colon",
            "Incorrect indentation"
        ],
        "answer": 2,
        "hint": "Check the function declaration.",
        "explanation": (
            "Python requires a colon at the end "
            "of a function declaration."
        ),
        "fix": """def greet(name):
    print("Hello", name)"""
    },
    {
        "title": "The Broken Discount",
        "difficulty": "Medium",
        "xp": 150,
        "code": """def calculate_discount(price, percent):
    return price * (1 + percent / 100)""",
        "options": [
            "Incorrect discount formula",
            "Syntax error",
            "Undefined variable",
            "No bug"
        ],
        "answer": 0,
        "hint": "Should a discount increase the price?",
        "explanation": (
            "The formula increases the price instead "
            "of decreasing it."
        ),
        "fix": """def calculate_discount(price, percent):
    return price * (1 - percent / 100)"""
    },
    {
        "title": "The Empty List",
        "difficulty": "Medium",
        "xp": 150,
        "code": """def calculate_average(numbers):
    return sum(numbers) / len(numbers)

calculate_average([])""",
        "options": [
            "Invalid function name",
            "Incorrect sum",
            "Division by zero",
            "Syntax error"
        ],
        "answer": 2,
        "hint": "What is the length of an empty list?",
        "explanation": (
            "An empty list has a length of zero, "
            "causing a ZeroDivisionError."
        ),
        "fix": """def calculate_average(numbers):
    if not numbers:
        raise ValueError("List cannot be empty")
    return sum(numbers) / len(numbers)"""
    },
    {
        "title": "Beyond the Boundary",
        "difficulty": "Easy",
        "xp": 100,
        "code": """numbers = [10, 20, 30]
print(numbers[3])""",
        "options": [
            "Type error",
            "Index out of range",
            "Incorrect list syntax",
            "No bug"
        ],
        "answer": 1,
        "hint": "Python list indexes start at zero.",
        "explanation": (
            "The list has three elements with indexes "
            "0, 1, and 2."
        ),
        "fix": """numbers = [10, 20, 30]
print(numbers[2])"""
    },
    {
        "title": "The Type Collision",
        "difficulty": "Medium",
        "xp": 150,
        "code": """age = 21
message = "Age: " + age
print(message)""",
        "options": [
            "Undefined variable",
            "Syntax error",
            "Infinite loop",
            "Incompatible data types"
        ],
        "answer": 3,
        "hint": "Can Python concatenate a string and integer?",
        "explanation": (
            "Python cannot concatenate a string "
            "and an integer directly."
        ),
        "fix": """age = 21
message = "Age: " + str(age)
print(message)"""
    },
    {
        "title": "The Endless Loop",
        "difficulty": "Medium",
        "xp": 150,
        "code": """count = 0

while count < 5:
    print(count)""",
        "options": [
            "Infinite loop",
            "Invalid comparison",
            "Undefined variable",
            "Incorrect print statement"
        ],
        "answer": 0,
        "hint": "Does count ever change?",
        "explanation": (
            "The counter never increases, so the "
            "loop condition remains true."
        ),
        "fix": """count = 0

while count < 5:
    print(count)
    count += 1"""
    },
    {
        "title": "The Off-by-One Trap",
        "difficulty": "Hard",
        "xp": 200,
        "code": """# Print numbers 1 through 10

for number in range(1, 10):
    print(number)""",
        "options": [
            "Infinite loop",
            "Incorrect indentation",
            "Off-by-one error",
            "No bug"
        ],
        "answer": 2,
        "hint": "Is the ending value of range included?",
        "explanation": (
            "Python excludes the stopping value "
            "of range, so 10 is never printed."
        ),
        "fix": """for number in range(1, 11):
    print(number)"""
    },
    {
        "title": "The Shared List",
        "difficulty": "Hard",
        "xp": 200,
        "code": """def add_item(item, items=[]):
    items.append(item)
    return items

print(add_item("Apple"))
print(add_item("Banana"))""",
        "options": [
            "Incorrect append method",
            "Mutable default argument",
            "Syntax error",
            "Undefined parameter"
        ],
        "answer": 1,
        "hint": "When is the default list created?",
        "explanation": (
            "The default list is created once and "
            "shared across calls to the function."
        ),
        "fix": """def add_item(item, items=None):
    if items is None:
        items = []

    items.append(item)
    return items"""
    },
    {
        "title": "The Final Boss",
        "difficulty": "Hard",
        "xp": 200,
        "code": """# Return True when the user is at least 18

def is_adult(age):
    if age > 18:
        return True
    return False""",
        "options": [
            "Missing return statement",
            "Incorrect indentation",
            "Invalid Boolean value",
            "Incorrect boundary condition"
        ],
        "answer": 3,
        "hint": "What happens when age equals 18?",
        "explanation": (
            "The condition excludes users who are "
            "exactly 18 years old."
        ),
        "fix": """def is_adult(age):
    return age >= 18"""
    }
]


def get_rank(xp):

    if xp >= 1400:
        return "Legendary Code Guardian"

    if xp >= 1000:
        return "Elite Bug Slayer"

    if xp >= 600:
        return "Code Guardian"

    if xp >= 300:
        return "Bug Hunter"

    return "Recruit"


def reset_game():

    st.session_state["bh_index"] = 0
    st.session_state["bh_xp"] = 0
    st.session_state["bh_correct"] = 0
    st.session_state["bh_streak"] = 0
    st.session_state["bh_best_streak"] = 0
    st.session_state["bh_answered"] = False
    st.session_state["bh_selected"] = None


def show_bug_hunter():

    if "bh_index" not in st.session_state:
        reset_game()

    st.markdown(
        '<div class="hero-banner">'
        '<h1>🐛 Bug Hunter</h1>'
        '<p>Find bugs. Earn XP. Become a Code Guardian.</p>'
        '</div>',
        unsafe_allow_html=True
    )

    index = st.session_state["bh_index"]
    xp = st.session_state["bh_xp"]

    total_xp = sum(
        challenge["xp"] for challenge in CHALLENGES
    )

    # Player statistics
    col1, col2, col3 = st.columns(3)

    col1.metric("🏆 Total XP", xp)

    col2.metric(
        "🎯 Mission",
        f"{min(index + 1, len(CHALLENGES))}"
        f"/{len(CHALLENGES)}"
    )

    col3.metric(
        "🔥 Streak",
        st.session_state["bh_streak"]
    )

    st.info(f"🛡️ Current Rank: {get_rank(xp)}")

    completed = index + int(
        st.session_state["bh_answered"]
        and index < len(CHALLENGES)
    )

    st.progress(
        completed / len(CHALLENGES)
    )

    st.divider()

    # Final results screen
    if index >= len(CHALLENGES):

        correct = st.session_state["bh_correct"]

        accuracy = (
                           correct / len(CHALLENGES)
                   ) * 100

        st.title("🏆 Mission Complete!")

        st.subheader(get_rank(xp))

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Final Score",
            f"{xp}/{total_xp}"
        )

        col2.metric(
            "Accuracy",
            f"{accuracy:.0f}%"
        )

        col3.metric(
            "Best Streak",
            st.session_state["bh_best_streak"]
        )

        if correct == len(CHALLENGES):
            st.success("Perfect score! All bugs eliminated!")

        elif accuracy >= 70:
            st.success("Excellent work, Bug Hunter!")

        else:
            st.info("Keep practicing to improve your skills.")

        if st.button(
                "Play Again",
                type="primary",
                use_container_width=True
        ):
            reset_game()
            st.rerun()

        return

    challenge = CHALLENGES[index]

    difficulty = challenge["difficulty"]

    difficulty_icons = {
        "Easy": "🟢",
        "Medium": "🟡",
        "Hard": "🔴"
    }

    st.caption(f"MISSION {index + 1}")

    st.header(challenge["title"])

    st.write(
        f'{difficulty_icons[difficulty]} '
        f'{difficulty} | '
        f'{challenge["xp"]} XP'
    )

    st.code(
        challenge["code"],
        language="python",
        line_numbers=True
    )

    st.subheader("Identify the bug")

    answered = st.session_state["bh_answered"]

    selected = st.radio(
        "Choose your answer:",
        options=range(len(challenge["options"])),
        format_func=lambda option:
        challenge["options"][option],
        index=None,
        disabled=answered,
        key=f"bh_question_{index}"
    )

    if not answered:

        with st.expander("💡 Need a hint?"):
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
                f'Bug eliminated! '
                f'+{challenge["xp"]} XP'
            )

        else:

            st.error(
                "Bug escaped! The correct answer was: "
                + challenge["options"][challenge["answer"]]
            )

        st.markdown("### Explanation")

        st.write(challenge["explanation"])

        st.markdown("### Corrected Code")

        st.code(
            challenge["fix"],
            language="python",
            line_numbers=True
        )

        if st.button(
                "Next Mission"
                if index < len(CHALLENGES) - 1
                else "View Final Results",
                type="primary",
                use_container_width=True
        ):

            st.session_state["bh_index"] += 1
            st.session_state["bh_answered"] = False
            st.session_state["bh_selected"] = None

            st.rerun()

    st.divider()

    if st.button("Restart Game"):

        reset_game()
        st.rerun()
