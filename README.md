# Going Seventeen – YouTube Comment Topic Modeling 

## Introduction
This project applies topic modeling to English YouTube comments from *Going Seventeen*, with a focus on detecting **wish comments** (viewer requests, suggestions, and expectations for future episodes).

The pipeline includes EDA, wish comment detection (regex + Snorkel + DistilBERT), preprocessing, topic modeling (LDA, NMF, BERTopic), and comparative evaluation.

---

## Dataset
- 729,879 comments collected via YouTube Data API v3  
- Fields: `video_id`, `text`, `likes`, `date`, `video_title`

---

## Methodology

### Exploratory Data Analysis (EDA)
- Avg. comment length: ~17 words  
- ~12.1M tokens, TTR ≈ 0.008  
- Frequency analysis + word cloud

---

### Wish Comment Detection
Three-stage pipeline:

1. **Regex filtering** (e.g. *I wish, they should, can’t wait*)  
2. **Snorkel weak supervision** (7 labeling functions)  
3. **DistilBERT classifier** (fine-tuned on Snorkel labels)

Outputs:
- Regex set: 45,359 comments (6.2%)  
- DistilBERT set: 41,745 comments (5.7%)

---

### Preprocessing
- Lowercasing, cleaning, tokenization  
- Stopword removal (general + domain-specific)  
- Lemmatization  
- Removal of short comments (<3 tokens)

---

### Topic Modeling
Models trained on both datasets:
- LDA (Bag-of-Words)
- NMF (TF-IDF)
- BERTopic (Sentence Transformers)
- BERTopic (Word2Vec)

Optimal topic numbers:
- LDA: k = 8  
- NMF: k = 7  

---

## Results

| Dataset | Model | Topics | Coherence | Diversity | Noise |
|----------|------|--------|------------|-----------|-------|
| Regex | BERTopic (ST) | 19 | 0.425 | 0.800 | 34.5% |
| Regex | BERTopic (W2V) | 3 | 0.518 | 1.000 | 0.3% |
| Regex | LDA | 8 | 0.593 | 0.938 | – |
| Regex | NMF | 7 | 0.627 | 0.857 | – |
| DistilBERT | BERTopic (ST) | 19 | 0.522 | 0.811 | 37.3% |
| DistilBERT | BERTopic (W2V) | 4 | 0.359 | 0.900 | 0.6% |
| DistilBERT | LDA | 8 | 0.526 | 0.900 | – |
| DistilBERT | NMF | 7 | 0.553 | 0.886 | – |

---

## Key Findings
- **NMF** achieved the best coherence and stable topics  
- **BERTopic (Sentence Transformers)** produced the most interpretable clusters but with higher noise  
- **BERTopic (Word2Vec)** collapsed into overly generic topics  
- **LDA** underperformed compared to NMF on short informal text  

---

## Limitations
- English-only dataset (excludes multilingual fan base)  
- BERTopic sensitive to HDBSCAN parameters  
- Word2Vec limited by small domain-specific corpus  