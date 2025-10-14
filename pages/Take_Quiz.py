from difflib import SequenceMatcher

import streamlit as st

from core.quizAgent import QuizAgent

from core import is_domain_allowed

resp = is_domain_allowed()
if not resp[0]:
    st.error("This app is not allowed on this domain.")
    st.stop()


# --- Helper Functions ---
def calculate_similarity(a: str, b: str) -> float:
    """Return a similarity ratio between 0 and 1."""
    return SequenceMatcher(None, a.lower().strip(), b.lower().strip()).ratio()


def calculate_score(quiz_questions, user_answers):
    """Calculate total score based on MCQs and text similarity."""
    score = 0
    total = len(quiz_questions)

    for i, q in enumerate(quiz_questions):
        correct = q.get("answer")

        if q["type"] == "mcq":
            if i in user_answers and user_answers[i] == correct:
                score += 1

        elif q["type"] == "text":
            user_ans = user_answers.get(i, "").strip()
            if not user_ans:
                continue
            similarity = calculate_similarity(user_ans, correct)
            if similarity >= 0.5:  # 50% similarity threshold
                score += 1

    return score, total


# --- Streamlit UI ---
st.set_page_config(page_title="Take Quiz", layout="wide")
st.title("Take Quiz")
st.caption("Prepare yourself for the quiz! Answer the questions from the uploaded PDF.")

msg_container = st.container()

try:
    # Load the previously uploaded/summarized text
    with open("./user_upload.txt", "r", encoding="utf-8") as f:
        content = f.read()

    if not content or len(content.strip()) == 0:
        raise ValueError("No text found in the Uploaded PDF.")

    agent = QuizAgent()

    # --- Cache quiz generation in session_state ---
    if "quiz_questions" not in st.session_state:
        msg_container.info("Generating Quiz...")
        quiz_questions = agent.generate_quiz(content)

        if isinstance(quiz_questions, dict) and "questions" in quiz_questions:
            quiz_questions = quiz_questions["questions"]

        st.session_state.quiz_questions = quiz_questions
    else:
        quiz_questions = st.session_state.quiz_questions

    msg_container.empty()

    # --- Display Questions ---
    st.markdown("---")
    st.header("Answer the Questions")

    user_answers = {}

    for i, q in enumerate(quiz_questions):
        st.subheader(f"Q{i + 1}: {q['question']}")

        if q["type"] == "mcq":
            options = q.get("options", [])
            user_ans = st.radio(
                "Select one:",
                options,
                key=f"q_{i}",
                index=None,  # ✅ No pre-selection
            )
            if user_ans:
                user_answers[i] = options.index(user_ans)

        elif q["type"] == "text":
            user_ans = st.text_area("Your Answer:", key=f"q_{i}")
            if user_ans:
                user_answers[i] = user_ans

        st.markdown("---")

    # --- Submit Quiz ---
    if st.button("Submit Quiz"):
        if not user_answers:
            st.warning("Please answer at least one question before submitting.")
        else:
            score, total = calculate_score(quiz_questions, user_answers)
            st.success(f"🎯 Your Score: {score} / {total}")

            # Show correct answers
            with st.expander("View Correct Answers"):
                for i, q in enumerate(quiz_questions):
                    st.markdown(f"**Q{i + 1}: {q['question']}**")

                    if q["type"] == "mcq":
                        correct_index = q.get("answer")
                        options = q.get("options", [])
                        correct_text = options[correct_index] if options else "N/A"
                        st.markdown(f"{correct_text}")

                    elif q["type"] == "text":
                        st.markdown(f"{q.get('answer', 'N/A')}")
                    st.markdown("---")

except FileNotFoundError:
    st.error("File Not Found! Go to [Upload](/Upload) to upload your PDF first.")
except ValueError as e:
    st.error(e)
    st.error("Empty PDF! Go to [Upload](/Upload) to upload correct PDF first.")
except Exception as e:
    st.error(f"An error occurred: {str(e)}")
finally:
    content = ""
