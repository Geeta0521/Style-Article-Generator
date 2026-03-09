# ==========================
# Multi-Language Article Style Generator
# ==========================

import re
import os
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from langdetect import detect
import openai

# download tokenizer if not already installed
nltk.download("punkt")

# use environment variable for API key
openai.api_key = os.getenv("OPENAI_API_KEY")


# ----------------------------
# 1. Style Analysis
# ----------------------------
def basic_stats(text):

    sentences = sent_tokenize(text)

    avg_sent_len = sum(len(word_tokenize(s)) for s in sentences) / len(sentences)

    exclam = text.count("!")
    quest = text.count("?")

    contractions = len(re.findall(r"\b(?:can't|won't|n't|'re|'ve|'ll|'d|'s)\b", text))

    tone = "informal" if contractions / (len(sentences) + 1) > 0.1 else "formal"

    return {
        "avg_sentence_length": round(avg_sent_len, 1),
        "exclamations": exclam,
        "questions": quest,
        "tone": tone
    }


# ----------------------------
# 2. Prompt Builder
# ----------------------------
def build_prompt(ref_text, topic, lang_choice):

    stats = basic_stats(ref_text)

    lang_map = {
        1: "Hindi",
        2: "Marathi",
        3: "English"
    }

    lang_name = lang_map.get(lang_choice, "English")

    prompt = f"""
You are a writing assistant.

Mimic the writing style of the reference text.

Style features:
Average sentence length ≈ {stats['avg_sentence_length']} words
Tone: {stats['tone']}
Exclamation marks: {stats['exclamations']}
Questions: {stats['questions']}

Reference text:
{ref_text}

Write a new 400 word article about "{topic}" in {lang_name}.

Keep the tone and writing style similar but do not copy sentences.
"""

    return prompt


# ----------------------------
# 3. Article Generation
# ----------------------------
def generate_article(reference, topic, lang_choice):

    prompt = build_prompt(reference, topic, lang_choice)

    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=800
    )

    return response.choices[0].message.content.strip()


# ----------------------------
# 4. Main Program
# ----------------------------
def main():

    print("🌐 Choose your language")
    print("1. Hindi")
    print("2. Marathi")
    print("3. English")

    try:
        lang_choice = int(input("> "))
    except:
        print("Invalid input. Defaulting to English.")
        lang_choice = 3

    if lang_choice == 1:
        print("\nEnter reference text (Hindi):")
    elif lang_choice == 2:
        print("\nEnter reference text (Marathi):")
    else:
        print("\nEnter reference text (English):")

    reference_text = input("> ")

    print("\nEnter topic for the article:")
    topic = input("> ")

    print("\nGenerating article...\n")

    article = generate_article(reference_text, topic, lang_choice)

    print("----- Generated Article -----\n")
    print(article)

