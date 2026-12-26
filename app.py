
import streamlit as st
import pymupdf


from ai_helper import (
    ask_question,
    summarize_pdf,
    generate_quiz
)


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI StudyMate",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. SESSION STATE
# ==========================================

default_values = {
    "context": "",
    "processed": False,
    "file_name": "",
    "total_pages": 0,
    "chat_history": [],
    "summary": "",
    "quiz_data": None,
    "quiz_submitted": False,
    "quiz_answers": {},
    "quiz_score": None,
    "quiz_attempts": 0,
    "last_score": None,
    "last_weak_areas": []
}

for key, value in default_values.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_quiz():
    """Reset quiz data and its radio-button widget states."""

    old_quiz = st.session_state.get("quiz_data")

    if old_quiz:
        for question in old_quiz.get("questions", []):
            widget_key = f"quiz_answer_{question['id']}"
            st.session_state.pop(widget_key, None)

    st.session_state.quiz_data = None
    st.session_state.quiz_submitted = False
    st.session_state.quiz_answers = {}
    st.session_state.quiz_score = None


# ==========================================
# 3. SIDEBAR - PDF UPLOAD
# ==========================================

st.sidebar.title("📚 AI StudyMate")

st.sidebar.caption(
    "Your AI-Powered Learning Companion"
)

st.sidebar.divider()

st.sidebar.subheader("📄 Upload Study Material")

uploaded_file = st.sidebar.file_uploader(
    "Choose your PDF file",
    type=["pdf"],
    help="Upload your study notes in PDF format."
)

if uploaded_file is not None:

    st.sidebar.info(
        f"Selected: {uploaded_file.name}"
    )

    if st.sidebar.button(
        "⚙️ Process Document",
        use_container_width=True
    ):

        try:

            with st.spinner("Processing your PDF..."):

                pdf_document = fitz.open(
                    stream=uploaded_file.getvalue(),
                    filetype="pdf"
                )

                extracted_context = ""
                total_pages = len(pdf_document)

                for page_number, page in enumerate(
                    pdf_document,
                    start=1
                ):

                    page_text = page.get_text()

                    extracted_context += (
                        f"\n[Page {page_number}]\n"
                        f"{page_text}\n"
                    )

                pdf_document.close()

                if not extracted_context.strip():

                    st.sidebar.error(
                        "No readable text found in this PDF."
                    )

                    st.session_state.processed = False

                else:

                    st.session_state.context = extracted_context
                    st.session_state.file_name = uploaded_file.name
                    st.session_state.total_pages = total_pages
                    st.session_state.processed = True

                    st.session_state.chat_history = []
                    st.session_state.summary = ""

                    reset_quiz()

                    st.session_state.quiz_attempts = 0
                    st.session_state.last_score = None
                    st.session_state.last_weak_areas = []

                    st.sidebar.success(
                        "Document processed successfully!"
                    )

        except Exception as e:

            st.sidebar.error(
                f"PDF Processing Error: {e}"
            )


if st.session_state.processed:

    st.sidebar.success("Status: Document Ready")

    st.sidebar.write(
        f"📄 {st.session_state.file_name}"
    )

    st.sidebar.metric(
        "Total Pages",
        st.session_state.total_pages
    )

else:

    st.sidebar.warning("Status: Waiting for PDF")

st.sidebar.divider()

st.sidebar.caption(
    "Upload and process your notes to start learning."
)


# ==========================================
# 4. MAIN HEADING
# ==========================================

st.title("📚 AI StudyMate")

st.subheader(
    "Your AI-Powered Learning Companion"
)

st.write(
    "Understand your study materials, ask questions, "
    "generate summaries and test your knowledge."
)

if st.session_state.processed:

    st.success(
        f"Currently learning from: {st.session_state.file_name}"
    )

else:

    st.info(
        "👈 Upload and process a PDF using the sidebar to begin."
    )

st.divider()


# ==========================================
# 5. APPLICATION TABS
# ==========================================

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "💬 Chat Q&A",
        "📖 Summary",
        "🧠 Smart Quiz",
        "📊 Progress Dashboard"
    ]
)


# ==========================================
# TAB 1 - CHAT Q&A
# ==========================================

with tab1:

    st.header("🤖 Ask AI StudyMate")

    st.write(
        "Ask questions from your uploaded PDF. "
        "Answers are generated using your study material."
    )

    if st.session_state.processed:

        with st.form(
            "chat_form",
            clear_on_submit=True
        ):

            question = st.text_input(
                "Enter your question",
                placeholder="Example: Explain the main objectives of this PDF."
            )

            submitted = st.form_submit_button(
                "🚀 Get Answer",
                use_container_width=True
            )

        if submitted:

            if question.strip():

                with st.spinner(
                    "StudyMate is finding your answer..."
                ):

                    try:

                        answer = ask_question(
                            st.session_state.context,
                            question
                        )

                        st.session_state.chat_history.append(
                            {
                                "question": question,
                                "answer": answer
                            }
                        )

                    except Exception as e:

                        st.error(
                            f"AI Error: {e}"
                        )

            else:

                st.warning(
                    "Please enter a question."
                )

        st.divider()

        st.subheader("💬 Conversation History")

        if st.session_state.chat_history:

            for chat in reversed(
                st.session_state.chat_history
            ):

                with st.chat_message("user"):
                    st.write(chat["question"])

                with st.chat_message("assistant"):
                    st.write(chat["answer"])

        else:

            st.info(
                "Your questions and answers will appear here."
            )

    else:

        st.warning(
            "Please upload and process a PDF to use Chat Q&A."
        )


# ==========================================
# TAB 2 - PDF SUMMARY
# ==========================================

with tab2:

    st.header("📖 PDF Summary Generator")

    st.write(
        "Convert your lengthy study notes into "
        "simple and understandable summaries."
    )

    if st.session_state.processed:

        if st.button(
            "✨ Generate Summary",
            use_container_width=True
        ):

            with st.spinner(
                "Generating your PDF summary..."
            ):

                try:

                    st.session_state.summary = summarize_pdf(
                        st.session_state.context
                    )

                except Exception as e:

                    st.error(
                        f"Summary Error: {e}"
                    )

        if st.session_state.summary:

            st.divider()

            st.subheader("📚 Your PDF Summary")

            st.markdown(
                st.session_state.summary
            )

    else:

        st.info(
            "Upload and process a PDF to generate its summary."
        )


# ==========================================
# TAB 3 - SMART ADAPTIVE PDF QUIZ
# ==========================================

with tab3:

    st.header("🧠 Smart Adaptive PDF Quiz")

    st.write(
        "Test your knowledge using questions generated "
        "from your uploaded PDF."
    )

    if not st.session_state.processed:

        st.info(
            "Upload and process a PDF to generate your quiz."
        )

    else:

        st.caption(
            f"📄 Quiz Source: {st.session_state.file_name}"
        )

        st.markdown("### Quiz Settings")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Number of Questions",
                "10"
            )

        with col2:

            st.metric(
                "Difficulty",
                "Mixed"
            )

        st.caption(
            "4 MCQ · 2 True/False · 2 Scenario-based · "
            "2 Application-based"
        )

        if st.button(
            "✨ Generate PDF Quiz",
            use_container_width=True,
            disabled=st.session_state.quiz_submitted
        ):

            try:

                with st.spinner(
                    "AI is reading your PDF and preparing 10 questions..."
                ):

                    quiz = generate_quiz(
                        context=st.session_state.context,
                        question_count=10,
                        difficulty="Mixed"
                    )

                    reset_quiz()

                    st.session_state.quiz_data = quiz

                st.success(
                    "Your PDF-based quiz is ready!"
                )

                st.rerun()

            except Exception as e:

                st.error(
                    f"Quiz Generation Error: {e}"
                )

        quiz = st.session_state.quiz_data

        if quiz:

            st.divider()

            st.subheader(
                quiz.get("title", "Your PDF Quiz")
            )

            st.write(
                f"**Total Questions:** {len(quiz['questions'])}"
            )

            st.write(
                f"**Difficulty:** {quiz.get('difficulty', 'Mixed')}"
            )

            st.progress(0.0)

            st.caption(
                "Answer all questions and submit to view your results."
            )

            for question in quiz["questions"]:

                question_id = question["id"]

                widget_key = f"quiz_answer_{question_id}"

                with st.container(border=True):

                    st.markdown(
                        f"**Question {question_id} · "
                        f"{question['type']} · "
                        f"{question['difficulty']}**"
                    )

                    st.markdown(
                        f"### {question['question']}"
                    )

                    selected = st.radio(
                        "Select your answer:",
                        question["options"],
                        key=widget_key,
                        index=None,
                        disabled=st.session_state.quiz_submitted
                    )

                    if st.session_state.quiz_submitted:

                        correct_answer = question["correct_answer"]

                        submitted_answer = (
                            st.session_state.quiz_answers.get(
                                question_id
                            )
                        )

                        if submitted_answer == correct_answer:

                            st.success(
                                "✅ Correct answer!"
                            )

                        else:

                            st.error(
                                "❌ Incorrect answer."
                            )

                            st.info(
                                f"**Correct Answer:** {correct_answer}"
                            )

                        st.write(
                            f"**Explanation:** {question['explanation']}"
                        )

                    if question.get("source_pages"):

                        pages = ", ".join(
                            str(page)
                            for page in question["source_pages"]
                        )

                        st.caption(
                            f"📄 PDF Source Page(s): {pages}"
                        )

            st.divider()

            # SUBMIT QUIZ

            if not st.session_state.quiz_submitted:

                if st.button(
                    "✅ Submit Quiz",
                    use_container_width=True
                ):

                    unanswered = []

                    answers = {}

                    for question in quiz["questions"]:

                        question_id = question["id"]

                        selected_answer = st.session_state.get(
                            f"quiz_answer_{question_id}"
                        )

                        if selected_answer is None:

                            unanswered.append(question_id)

                        else:

                            answers[question_id] = selected_answer

                    if unanswered:

                        st.warning(
                            f"Please answer all {len(quiz['questions'])} "
                            "questions before submitting."
                        )

                    else:

                        score = 0
                        weak_areas = []

                        for question in quiz["questions"]:

                            question_id = question["id"]

                            if (
                                answers[question_id]
                                == question["correct_answer"]
                            ):

                                score += 1

                            else:

                                weak_areas.append(
                                    question["type"]
                                )

                        st.session_state.quiz_answers = answers

                        st.session_state.quiz_score = score

                        st.session_state.quiz_submitted = True

                        st.session_state.quiz_attempts += 1

                        st.session_state.last_score = score

                        st.session_state.last_weak_areas = weak_areas

                        st.rerun()

            # FINAL QUIZ RESULTS

            if st.session_state.quiz_submitted:

                score = st.session_state.quiz_score

                total = len(quiz["questions"])

                percentage = (score / total) * 100

                st.divider()

                st.header("🏆 Your Quiz Results")

                col1, col2, col3 = st.columns(3)

                with col1:

                    st.metric(
                        "Your Score",
                        f"{score}/{total}"
                    )

                with col2:

                    st.metric(
                        "Percentage",
                        f"{percentage:.0f}%"
                    )

                with col3:

                    st.metric(
                        "Correct Answers",
                        score
                    )

                st.progress(
                    score / total
                )

                if score == total:

                    st.balloons()

                    st.success(
                        "Perfect Score! Excellent work! 🎉"
                    )

                elif percentage >= 70:

                    st.success(
                        "Great job! Keep improving. 👏"
                    )

                elif percentage >= 40:

                    st.warning(
                        "Good attempt! Review the explanations and practise again."
                    )

                else:

                    st.info(
                        "Don't give up! Review your PDF and try again. 💪"
                    )

                st.subheader("🎯 Topics to Improve")

                if st.session_state.last_weak_areas:

                    weak_counts = {}

                    for area in st.session_state.last_weak_areas:

                        weak_counts[area] = (
                            weak_counts.get(area, 0) + 1
                        )

                    for area, count in weak_counts.items():

                        st.write(
                            f"📌 {area}: {count} incorrect question(s)"
                        )

                else:

                    st.success(
                        "No weak areas found in this quiz!"
                    )

                if st.button(
                    "🔄 Generate Another Quiz",
                    use_container_width=True
                ):

                    reset_quiz()

                    st.rerun()


# ==========================================
# TAB 4 - PROGRESS DASHBOARD
# ==========================================

with tab4:

    st.header("📊 Learning Progress Dashboard")

    st.write(
        "Track your learning activities and quiz performance."
    )

    if st.session_state.processed:

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "PDF Pages",
                st.session_state.total_pages
            )

        with col2:

            st.metric(
                "Questions Asked",
                len(st.session_state.chat_history)
            )

        with col3:

            st.metric(
                "Quiz Attempts",
                st.session_state.quiz_attempts
            )

        st.divider()

        st.subheader("📈 Latest Quiz Performance")

        if st.session_state.last_score is not None:

            score = st.session_state.last_score

            percentage = score * 10

            st.metric(
                "Latest Score",
                f"{score}/10"
            )

            st.progress(
                score / 10
            )

            st.write(
                f"Performance: {percentage}%"
            )

        else:

            st.info(
                "Complete your first quiz to see your performance."
            )

        st.divider()

        st.subheader("🎯 Areas to Improve")

        if st.session_state.last_weak_areas:

            weak_counts = {}

            for area in st.session_state.last_weak_areas:

                weak_counts[area] = (
                    weak_counts.get(area, 0) + 1
                )

            for area, count in weak_counts.items():

                st.write(
                    f"📌 {area}: {count} incorrect answer(s)"
                )

        elif st.session_state.last_score is not None:

            st.success(
                "Excellent! No weak areas found in your latest quiz."
            )

        else:

            st.info(
                "Weak areas will appear after submitting a quiz."
            )

        st.divider()

        st.subheader("📚 Learning Activity")

        st.write(
            f"**Current PDF:** {st.session_state.file_name}"
        )

        st.write(
            f"**Total Pages Processed:** {st.session_state.total_pages}"
        )

        st.write(
            f"**Questions Asked:** {len(st.session_state.chat_history)}"
        )

    else:

        st.info(
            "Upload and process a PDF to view your dashboard."
        )


# ==========================================
# 6. FOOTER
# ==========================================

st.divider()

st.caption(
    "📚 AI StudyMate | Learn Smarter, Study Better"
)
