import os
os.environ['TOKENIZERS_PARALLELISM'] = 'false'

from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
import pandas as pd
import os
import pickle

_bert_model = None
_tfidf_vectorizer = None
_jobs_df = None

MODEL_NAME = 'paraphrase-multilingual-MiniLM-L12-v2'
TFIDF_PATH = 'models/tfidf_vectorizer.pkl'
JOBS_PATH = 'datasets/jobs.csv'


def get_bert_model():
    global _bert_model
    if _bert_model is None:
        print("Loading BERT model...")
        _bert_model = SentenceTransformer(MODEL_NAME)
        print("BERT model loaded.")
    return _bert_model


def get_jobs_df():
    global _jobs_df
    if _jobs_df is None:
        _jobs_df = pd.read_csv(JOBS_PATH)
        _jobs_df.dropna(subset=['cleaned_text'], inplace=True)
        _jobs_df.reset_index(drop=True, inplace=True)
    return _jobs_df


def get_tfidf_vectorizer():
    global _tfidf_vectorizer
    if _tfidf_vectorizer is None:
        if os.path.exists(TFIDF_PATH):
            with open(TFIDF_PATH, 'rb') as f:
                _tfidf_vectorizer = pickle.load(f)
        else:
            jobs_df = get_jobs_df()
            _tfidf_vectorizer = TfidfVectorizer(max_features=5000)
            _tfidf_vectorizer.fit(jobs_df['cleaned_text'].tolist())
            os.makedirs('models', exist_ok=True)
            with open(TFIDF_PATH, 'wb') as f:
                pickle.dump(_tfidf_vectorizer, f)
    return _tfidf_vectorizer
