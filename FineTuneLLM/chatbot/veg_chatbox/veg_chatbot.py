"""
veg_chatbot.py
Simple chatbot that identifies Indian fruits/vegetables from a JSON dataset
Uses TF-IDF + cosine similarity with a RapidFuzz fallback.
"""

import json
import os
#TfidfVectorizer-To convert text data into numbers with importance(Feature extraction)->TF(single docu)*IDF(all docu)
from sklearn.feature_extraction.text import TfidfVectorizer
"""
Cosine similarity is a measure of similarity between 
two non-zero vectors in an inner product space
Range: The value ranges from -1 to 1.
1 indicates identical vectors (perfect similarity).
0 indicates orthogonal vectors (no similarity).
-1 indicates opposite vectors (complete dissimilarity).
"""
from sklearn.metrics.pairwise import cosine_similarity


from rapidfuzz import fuzz, process

DATA_FILE = "data.json"
SAMPLE_JSON =[]

def ensure_datafile(): #check file path if not create one
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(SAMPLE_JSON, f, indent=2, ensure_ascii=False)

def load_data(): #convert json file into python data
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def build_model(records):
    docs = []
    for r in records:
        docs.append((r.get("context","") + " " + r.get("question","")).strip())

    #Create an instance of TfidfVectorizer
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1,2))

    #fit_transform method learns the vocabulary and idf from the documents and returns the transformed TF-IDF matrix.
    tfidf_matrix = vectorizer.fit_transform(docs)
    return vectorizer, tfidf_matrix, docs

def find_best_match(user_q, vectorizer, tfidf_matrix, records, docs, top_k=1):
    q_vec = vectorizer.transform([user_q])
    sims = cosine_similarity(q_vec, tfidf_matrix).flatten()
    best_idx = sims.argmax()
    best_score = sims[best_idx]
    return best_idx, best_score, sims

def fuzzy_fallback(user_q, records):
    choices = [ (r["answer"], (r.get("context","") + " " + r.get("question","")).strip()) for r in records ]
    combined_texts = [c for _, c in choices]
    match, score, idx = process.extractOne(user_q, combined_texts, scorer=fuzz.WRatio)
    return idx, score

# chat
def chat():
    ensure_datafile() #check for datafile
    records = load_data() #records has python object from json file
    vectorizer, tfidf_matrix, docs = build_model(records)

    print("VegBot — ask about an Indian fruit/vegetable. Type 'exit' to quit.")
    while True:
        user_q = input("\nYou: ").strip()
        if not user_q:
            continue
        if user_q.lower() in ("exit","quit"):
            print("Goodbye!")
            break

        # 1) TF-IDF similarity
        best_idx, best_score, sims = find_best_match(user_q, vectorizer, tfidf_matrix, records, docs)
        # heuristic threshold (tuneable)
        TFIDF_THRESHOLD = 0.35

        if best_score >= TFIDF_THRESHOLD:
            rec = records[best_idx]
            print(f"Bot: I think it's **{rec['answer']}**  (score={best_score:.2f})")
            print(f"     Context: {rec.get('context','')}")
        else:
            # fallback fuzzy matching
            f_idx, f_score = fuzzy_fallback(user_q, records)
            FUZZY_THRESHOLD = 60  # 0-100 RapidFuzz score
            if f_score >= FUZZY_THRESHOLD:
                rec = records[f_idx]
                print(f"Bot (fuzzy): I think it's **{rec['answer']}**  (fuzzy={f_score:.0f})")
                print(f"     Context: {rec.get('context','')}")
            else:
                # low confidence: show top 3 candidates so user can pick
                top_k = 3
                import numpy as np
                top_idxs = np.argsort(sims)[-top_k:][::-1]
                print("Bot: I'm not sure. Possible matches:")
                for i in top_idxs:
                    print(f"  - {records[i]['answer']}  (score={sims[i]:.2f})  — {records[i].get('context','')}")
                print("If none match, try a different question or add more data.")

if __name__ == "__main__":
    chat()
