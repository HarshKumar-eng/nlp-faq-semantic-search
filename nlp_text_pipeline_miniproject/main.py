"""
NLP Mini-Project: Step-by-Step Text Processing Pipeline
Flow: Extraction -> Cleaning -> Tokenization

Input:
"Hello , I am Rahul -I scored 95 marks in NLP - I love python and machine learning ."
Processed as three key sentences:
1. "Hello , I am Rahul"
2. "I scored 95 marks in NLP"
3. "I love python and machine learning ."
"""

import re
import json
from dataclasses import dataclass, asdict
from typing import List, Dict, Any


@dataclass
class ExtractedSignals:
    sentence_id: int
    raw_sentence: str
    greetings: List[str]
    names: List[str]
    numerical_metrics: List[Dict[str, Any]]
    subjects_and_topics: List[str]
    sentiment_indicators: List[str]
    skills_and_technologies: List[str]


class TextProcessingPipeline:
    def __init__(self):
        # Known patterns & lexicons for signal extraction
        self.greeting_pattern = re.compile(r'\b(hello|hi|hey|greetings)\b', re.IGNORECASE)
        self.name_pattern = re.compile(r'\b(?:i am|my name is|i\'m)\s+([A-Z][a-zA-Z]+)', re.IGNORECASE)
        self.score_pattern = re.compile(r'(\d+(?:\.\d+)?)\s*(marks|percent|%|points|score)?', re.IGNORECASE)
        self.sentiment_pattern = re.compile(r'\b(love|like|enjoy|adore|prefer)\b', re.IGNORECASE)
        
        self.known_technologies = ["python", "machine learning", "nlp", "deep learning", "ai", "data science"]
        self.subject_keywords = ["nlp", "natural language processing", "computer science", "math", "machine learning"]

    def split_into_sentences(self, raw_text: str) -> List[str]:
        """
        Splits input text by dashes and standard punctuation into the three constituent sentences.
        """
        # Split on hyphen delimiters or sentence-ending punctuation while preserving context
        segments = re.split(r'\s*-\s*|\s*\.\s*', raw_text)
        sentences = [s.strip(" .") for s in segments if s.strip(" .")]
        return sentences

    # =========================================================================
    # STEP 1: EXTRACTION (Extract useful signals from raw text)
    # =========================================================================
    def extract_signals(self, sentence: str, sentence_id: int) -> ExtractedSignals:
        """
        Extract key signals and entities before destructive cleaning:
        - Names, Greetings
        - Scores, Numbers, Metrics
        - Topics, Domains, Skills, and Sentiment
        """
        lower = sentence.lower()

        # 1. Greetings
        greetings = self.greeting_pattern.findall(sentence)

        # 2. Name extraction
        name_matches = self.name_pattern.findall(sentence)
        names = [name.capitalize() for name in name_matches]

        # 3. Numeric metrics and scores
        numerical_metrics = []
        for match in self.score_pattern.finditer(sentence):
            num, unit = match.groups()
            numerical_metrics.append({
                "value": float(num) if '.' in num else int(num),
                "unit": unit if unit else "unspecified",
                "raw_span": match.group(0).strip()
            })

        # 4. Subjects & Academic Topics
        subjects = [topic.upper() if len(topic) <= 3 else topic.title()
                    for topic in self.subject_keywords if re.search(r'\b' + re.escape(topic) + r'\b', lower)]

        # 5. Sentiments / Preferences
        sentiments = self.sentiment_pattern.findall(sentence)

        # 6. Skills & Technologies
        skills = [tech.title() for tech in self.known_technologies
                  if re.search(r'\b' + re.escape(tech) + r'\b', lower)]

        return ExtractedSignals(
            sentence_id=sentence_id,
            raw_sentence=sentence,
            greetings=greetings,
            names=names,
            numerical_metrics=numerical_metrics,
            subjects_and_topics=list(dict.fromkeys(subjects)),
            sentiment_indicators=sentiments,
            skills_and_technologies=list(dict.fromkeys(skills))
        )

    # =========================================================================
    # STEP 2: CLEANING
    # =========================================================================
    def clean_text(self, text: str) -> str:
        """
        Performs standardized text normalization and cleaning:
        - Normalize spacing before and after punctuation (e.g., 'Hello ,' -> 'Hello,')
        - Standardize dashes and symbols
        - Strip non-standard leading/trailing spaces
        - Remove unwanted special noise while preserving semantic characters
        """
        cleaned = text.strip()

        # Fix floating punctuation spacing (e.g., "word ," -> "word,")
        cleaned = re.sub(r'\s+([,.:;?!])', r'\1', cleaned)

        # Fix missing space after punctuation if any
        cleaned = re.sub(r'([,.:;?!])(?=[A-Za-z])', r'\1 ', cleaned)

        # Remove redundant hyphens/dashes
        cleaned = re.sub(r'[-–—]+', ' ', cleaned)

        # Normalize multiple spaces into single space
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()

        return cleaned

    # =========================================================================
    # STEP 3: TOKENIZATION
    # =========================================================================
    def tokenize(self, cleaned_text: str) -> Dict[str, Any]:
        """
        Tokenizes the cleaned sentence into words:
        - Word tokens (case preserved)
        - Lowercase tokens
        - Alphanumeric tokens (punctuation stripped)
        - Multi-word compound entity detection (e.g., 'machine learning')
        """
        # Punctuation-aware regex word tokenization
        raw_word_tokens = re.findall(r"\b[\w']+\b|[.,!?;]", cleaned_text)
        
        # Pure word tokens (ignoring isolated punctuation marks)
        words_only = [token for token in raw_word_tokens if re.match(r"^\w+$", token)]
        lowercase_tokens = [w.lower() for w in words_only]

        # Multi-word ngram candidate check
        compounds = []
        lower_clean = cleaned_text.lower()
        if "machine learning" in lower_clean:
            compounds.append("machine learning")

        return {
            "all_tokens_with_punctuation": raw_word_tokens,
            "word_tokens": words_only,
            "lowercase_tokens": lowercase_tokens,
            "compound_phrases": compounds,
            "token_count": len(words_only)
        }

    # =========================================================================
    # FULL PIPELINE EXECUTION
    # =========================================================================
    def process(self, raw_input: str) -> Dict[str, Any]:
        sentences = self.split_into_sentences(raw_input)
        
        pipeline_results = []
        for idx, sent in enumerate(sentences, start=1):
            # Step 1: Extraction
            signals = self.extract_signals(sent, sentence_id=idx)
            
            # Step 2: Cleaning
            cleaned = self.clean_text(sent)
            
            # Step 3: Tokenization
            tokenized = self.tokenize(cleaned)
            
            pipeline_results.append({
                "sentence_id": idx,
                "stage_0_raw": sent,
                "stage_1_extraction": asdict(signals),
                "stage_2_cleaning": cleaned,
                "stage_3_tokenization": tokenized
            })
            
        return {
            "source_text": raw_input,
            "total_sentences": len(sentences),
            "pipeline_stages": ["1. Signal Extraction", "2. Text Cleaning", "3. Word Tokenization"],
            "sentences_processed": pipeline_results
        }


def print_formatted_report(results: Dict[str, Any]):
    print("=" * 80)
    print(" NLP TEXT PROCESSING MINI-PROJECT ")
    print(" Pipeline Flow: Extraction -> Cleaning -> Tokenization ")
    print("=" * 80)
    print(f"\n[RAW INPUT TEXT]:\n\"{results['source_text']}\"\n")
    print(f"Total Sentences Identified: {results['total_sentences']}\n")

    for item in results["sentences_processed"]:
        sid = item["sentence_id"]
        raw = item["stage_0_raw"]
        ext = item["stage_1_extraction"]
        clean = item["stage_2_cleaning"]
        tok = item["stage_3_tokenization"]

        print("-" * 80)
        print(f"SENTENCE {sid}: \"{raw}\"")
        print("-" * 80)

        # STAGE 1
        print(" [STAGE 1: SIGNAL EXTRACTION]")
        print(f"   • Greetings Identified : {ext['greetings'] or 'None'}")
        print(f"   • Person Name          : {ext['names'] or 'None'}")
        print(f"   • Scores & Metrics     : {ext['numerical_metrics'] or 'None'}")
        print(f"   • Domain / Subjects    : {ext['subjects_and_topics'] or 'None'}")
        print(f"   • Sentiment / Action   : {ext['sentiment_indicators'] or 'None'}")
        print(f"   • Skills & Tech        : {ext['skills_and_technologies'] or 'None'}")

        # STAGE 2
        print("\n [STAGE 2: CLEANING]")
        print(f"   • Before : \"{raw}\"")
        print(f"   • After  : \"{clean}\"")

        # STAGE 3
        print("\n [STAGE 3: TOKENIZATION]")
        print(f"   • Word Tokens (Raw)    : {tok['word_tokens']}")
        print(f"   • Lowercase Tokens     : {tok['lowercase_tokens']}")
        print(f"   • Compound Phrases     : {tok['compound_phrases'] or 'None'}")
        print(f"   • Word Count           : {tok['token_count']}")
        print()

    print("=" * 80)
    print(" PIPELINE EXECUTION SUMMARY")
    print("=" * 80)
    all_names = [name for s in results["sentences_processed"] for name in s["stage_1_extraction"]["names"]]
    all_scores = [metric for s in results["sentences_processed"] for metric in s["stage_1_extraction"]["numerical_metrics"]]
    all_skills = [skill for s in results["sentences_processed"] for skill in s["stage_1_extraction"]["skills_and_technologies"]]
    all_tokens = [tok for s in results["sentences_processed"] for tok in s["stage_3_tokenization"]["word_tokens"]]

    print(f" • Extracted User Profile:")
    print(f"     - Name: {all_names[0] if all_names else 'N/A'}")
    print(f"     - Score: {all_scores[0]['value'] if all_scores else 'N/A'} {all_scores[0]['unit'] if all_scores else ''}")
    print(f"     - Skills / Interests: {', '.join(all_skills)}")
    print(f" • Total Vocabulary Size (Unique Lowercase Tokens): {len(set(t.lower() for t in all_tokens))}")
    print(f" • Total Words Across All Sentences: {len(all_tokens)}")
    print("=" * 80)


if __name__ == "__main__":
    raw_input_text = "Hello , I am Rahul -I scored 95 marks in NLP - I love python and machine learning ."
    pipeline = TextProcessingPipeline()
    results = pipeline.process(raw_input_text)
    
    # Save structured results to JSON
    with open("pipeline_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    # Print terminal output
    print_formatted_report(results)
