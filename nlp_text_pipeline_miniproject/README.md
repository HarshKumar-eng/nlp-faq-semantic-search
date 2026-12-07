# NLP Step-by-Step Processing Pipeline Mini-Project

## Overview
This mini-project demonstrates a modular Natural Language Processing (NLP) pipeline following the strict processing flow requested:
**Extraction $\rightarrow$ Cleaning $\rightarrow$ Tokenization**

Applied to the input:
> *"Hello , I am Rahul -I scored 95 marks in NLP - I love python and machine learning ."*

Divided into three constituent sentences:
1. `Hello , I am Rahul`
2. `I scored 95 marks in NLP`
3. `I love python and machine learning .`

---

## Processing Flow

```
[Raw Input Text]
       │
       ▼
1. Extraction (Signal & Entity Harvesting)
   ├── Greetings ("Hello")
   ├── Proper Names ("Rahul")
   ├── Numerical Scores & Metrics (95 "marks")
   ├── Academic Topics / Domains ("NLP")
   ├── Sentiment Indicators ("love")
   └── Skills & Technologies ("Python", "Machine Learning")
       │
       ▼
2. Cleaning (Text Normalization)
   ├── Space-punctuation repair ("Hello ," -> "Hello,")
   ├── Hyphen / dash cleanup
   ├── Trailing dot / delimiter normalization
   └── Whitespace compression
       │
       ▼
3. Tokenization (Word Segmentation)
   ├── Sentence-level boundary segmentation
   ├── Punctuation-separated word tokens
   ├── Case-normalized (lowercase) vocabulary tokens
   └── Compound phrase recognition ("machine learning")
```

---

## File Structure
- `main.py`: The complete executable pipeline script.
- `pipeline_results.json`: Output results saved in structured JSON format.
- `README.md`: Documentation and walkthrough.

---

## Running the Project

Run with Python 3:
```bash
python main.py
```
