
import os
import json
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.5-flash-lite"

client = None


def get_client():
    """Create Gemini client when needed."""
    global client

    if not API_KEY:
        raise ValueError(
            "Gemini API key not found. Check your .env file."
        )

    if client is None:
        client = genai.Client(api_key=API_KEY)

    return client


def extract_json(text):
    """Extract JSON safely from Gemini response."""

    text = text.strip()

    # Remove Markdown code fences if present
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Find JSON object inside response
    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("AI did not return valid JSON.")

    return json.loads(text[start:end + 1])


def ask_question(context, question):
    """Answer only from the uploaded PDF."""

    if not context.strip():
        raise ValueError("Please upload and process a PDF first.")

    prompt = f"""
You are AI StudyMate, a PDF-based study assistant.

STRICT RULES:
1. Answer only using the PDF content below.
2. Do not use outside knowledge.
3. If the answer is not available in the PDF, clearly say:
   "This information is not available in the uploaded PDF."
4. Mention the relevant source page number(s).
5. Do not invent page numbers.

PDF CONTENT:
{context}

STUDENT QUESTION:
{question}

Give a simple, clear answer suitable for a college student.

Use this format:

Answer:
[Your answer]

Source Page Number:
[Actual page number(s) from the PDF]
"""

    response = get_client().models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text or "No answer was generated."


def summarize_pdf(context):
    """Generate a summary using only uploaded PDF content."""

    if not context.strip():
        raise ValueError("Please upload and process a PDF first.")

    prompt = f"""
You are an academic PDF summarization assistant.

Summarize ONLY the content in the uploaded PDF.

RULES:
1. Do not add outside information.
2. Do not invent facts, names, dates or numbers.
3. Use simple English.
4. Organize the summary with clear headings.
5. Include important definitions, concepts and key points.
6. Mention page numbers wherever possible.
7. If some information is unclear, do not guess.

PDF CONTENT:
{context}

Create a student-friendly summary.
"""

    response = get_client().models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text or "No summary was generated."


def generate_quiz(context, question_count=10, difficulty="Mixed"):
    """
    Generate an adaptive quiz strictly from uploaded PDF.

    Question distribution for 10 questions:
    4 MCQ
    2 True/False
    2 Scenario-based MCQ
    2 Application-based MCQ
    """

    if not context.strip():
        raise ValueError("Please upload and process a PDF first.")

    page_numbers = re.findall(
        r"\[Page\s+(\d+)\]",
        context,
        re.IGNORECASE
    )

    available_pages = sorted(
        set(int(page) for page in page_numbers)
    )

    if not available_pages:
        raise ValueError(
            "No page-number information found in the PDF."
        )

    distribution = {
        "MCQ": 4,
        "True/False": 2,
        "Scenario-based": 2,
        "Application-based": 2
    }

    if question_count != 10:
        raise ValueError(
            "This quiz configuration currently supports 10 questions."
        )

    prompt = f"""
You are the Smart Adaptive Quiz Generator of AI StudyMate.

Your task is to generate exactly 10 questions using ONLY
the uploaded PDF content.

IMPORTANT SOURCE RULES:
1. Use only facts, concepts, examples and information present in the PDF.
2. Never use outside knowledge.
3. Never invent facts or examples that are not supported by the PDF.
4. Every question must be answerable from the PDF.
5. Every question must have a valid source page number.
6. Source page numbers must be selected from the available pages.
7. If the PDF does not contain enough information for a question type,
   create a different question from another supported PDF concept.
8. Do not repeat the same concept unnecessarily.

QUESTION COUNT:
Exactly 10 questions.

DIFFICULTY:
{difficulty}

QUESTION DISTRIBUTION:
- 4 MCQ
- 2 True/False
- 2 Scenario-based
- 2 Application-based

QUESTION TYPE INSTRUCTIONS:

1. MCQ:
   - Four options: A, B, C, D.
   - Exactly one correct answer.

2. True/False:
   - Exactly two options: True and False.
   - One correct answer.

3. Scenario-based:
   - Create a short practical situation based on a concept
     or example explained in the PDF.
   - Ask the learner to identify the appropriate answer.
   - Four options.
   - Exactly one correct answer.
   - Do not invent unsupported scenario facts.

4. Application-based:
   - Ask how a concept, method or process from the PDF
     can be applied in a situation supported by the PDF.
   - Four options.
   - Exactly one correct answer.
   - The correct answer must be supported by the PDF.

MIXED DIFFICULTY:
- Include easy, medium and hard questions.
- Easy: basic understanding and recall.
- Medium: concept understanding and interpretation.
- Hard: application and reasoning based on PDF content.

OUTPUT:
Return ONLY valid JSON.
Do not use Markdown code fences.
Do not write any introduction or conclusion outside JSON.

Use this exact structure:

{{
  "title": "Smart PDF Quiz",
  "total_questions": 10,
  "difficulty": "{difficulty}",
  "questions": [
    {{
      "id": 1,
      "type": "MCQ",
      "difficulty": "Easy",
      "question": "Question text",
      "options": [
        "A. Option one",
        "B. Option two",
        "C. Option three",
        "D. Option four"
      ],
      "correct_answer": "A. Option one",
      "explanation": "Explain why this answer is correct using PDF information.",
      "source_pages": [1]
    }},
    {{
      "id": 2,
      "type": "True/False",
      "difficulty": "Medium",
      "question": "A statement based on the PDF.",
      "options": ["True", "False"],
      "correct_answer": "True",
      "explanation": "Explain the statement using PDF information.",
      "source_pages": [2]
    }}
  ]
}}

The example above shows the structure only.
Generate all 10 actual questions.

For every question:
- Include all required fields.
- correct_answer must exactly match one option.
- explanation must be based on the PDF.
- source_pages must contain actual available page numbers.
- Use different PDF concepts wherever possible.

AVAILABLE PDF PAGE NUMBERS:
{available_pages}

UPLOADED PDF CONTENT:
{context}
"""

    response = get_client().models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.3
        )
    )

    result = extract_json(response.text or "")

    questions = result.get("questions", [])

    if len(questions) != 10:
        raise ValueError(
            f"AI generated {len(questions)} questions instead of 10. "
            "Please generate the quiz again."
        )

    # Validate question structure and source references
    valid_types = {
        "MCQ",
        "True/False",
        "Scenario-based",
        "Application-based"
    }

    for index, question in enumerate(questions, start=1):

        required_fields = [
            "type",
            "difficulty",
            "question",
            "options",
            "correct_answer",
            "explanation",
            "source_pages"
        ]

        for field in required_fields:
            if field not in question:
                raise ValueError(
                    f"Question {index} is missing {field}."
                )

        if question["type"] not in valid_types:
            raise ValueError(
                f"Question {index} has an invalid question type."
            )

        if question["correct_answer"] not in question["options"]:
            raise ValueError(
                f"Question {index} has an invalid correct answer."
            )

        if not question["source_pages"]:
            raise ValueError(
                f"Question {index} has no source page reference."
            )

        for page in question["source_pages"]:
            if page not in available_pages:
                raise ValueError(
                    f"Question {index} refers to unavailable PDF page {page}."
                )

        expected_options = (
            2 if question["type"] == "True/False" else 4
        )

        if len(question["options"]) != expected_options:
            raise ValueError(
                f"Question {index} has an incorrect number of options."
            )

    # Check requested question distribution
    actual_distribution = {}

    for question in questions:
        question_type = question["type"]
        actual_distribution[question_type] = (
            actual_distribution.get(question_type, 0) + 1
        )

    if actual_distribution != distribution:
        raise ValueError(
            "AI generated an incorrect question-type distribution. "
            "Please generate the quiz again."
        )

    result["questions"] = questions

    return result
