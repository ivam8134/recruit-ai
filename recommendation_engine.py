import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from model_loader import get_bert_model, get_jobs_df, get_tfidf_vectorizer
from preprocessing import clean_text

_job_embeddings_cache = None


def get_job_embeddings():
    global _job_embeddings_cache
    if _job_embeddings_cache is None:
        model = get_bert_model()
        jobs_df = get_jobs_df()
        print("Encoding job descriptions...")
        _job_embeddings_cache = model.encode(
            jobs_df['cleaned_text'].tolist(),
            show_progress_bar=False
        )
        print("Job embeddings ready.")
    return _job_embeddings_cache


def compute_bert_similarity(cv_text):
    model = get_bert_model()
    cv_embedding = model.encode([cv_text])
    job_embeddings = get_job_embeddings()
    scores = cosine_similarity(cv_embedding, job_embeddings)[0]
    return scores


def compute_tfidf_similarity(cv_text):
    vectorizer = get_tfidf_vectorizer()
    jobs_df = get_jobs_df()
    cv_vec = vectorizer.transform([cv_text])
    job_vecs = vectorizer.transform(jobs_df['cleaned_text'].tolist())
    scores = cosine_similarity(cv_vec, job_vecs)[0]
    return scores


def get_recommendations(cv_cleaned_text, top_n=10):
    jobs_df = get_jobs_df()

    bert_scores = compute_bert_similarity(cv_cleaned_text)
    tfidf_scores = compute_tfidf_similarity(cv_cleaned_text)

    # Combine scores (70% BERT + 30% TF-IDF)
    combined = 0.7 * bert_scores + 0.3 * tfidf_scores

    top_indices = combined.argsort()[::-1][:top_n]

    results = []
    for rank, idx in enumerate(top_indices):
        job = jobs_df.iloc[idx]
        results.append({
            'rank': rank + 1,
            'job_title': job.get('Job Title', 'N/A'),
            'company': job.get('Company', 'N/A'),
            'location': job.get('Location', 'N/A'),
            'bert_score': round(float(bert_scores[idx]) * 100, 1),
            'tfidf_score': round(float(tfidf_scores[idx]) * 100, 1),
            'combined_score': round(float(combined[idx]) * 100, 1),
            'job_preview': job.get('cleaned_text', '')[:150] + '...'
        })

    return results


def get_score_distribution(cv_cleaned_text):
    bert_scores = compute_bert_similarity(cv_cleaned_text)
    bins = [0, 20, 40, 60, 80, 100]
    labels = ['0-20%', '20-40%', '40-60%', '60-80%', '80-100%']
    counts = np.histogram(bert_scores * 100, bins=bins)[0].tolist()
    return {'labels': labels, 'counts': counts}
