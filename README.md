# Recruit.ai

A web app that reads a CV and recommends the best matching jobs. It works with English and Arabic CVs.

Upload a CV (PDF, DOCX or TXT) and Recruit.ai extracts the text, cleans it, and ranks job offers by how well they match.
Each result shows the job, the company, the location, a match score and a match label.

## How the matching works

1. **Text extraction:** PyPDF2 for PDF, python-docx for DOCX, plain read for TXT (`preprocessing.py`).
2. **Cleaning:** language detection (Arabic or English), lowercasing, punctuation and stopword removal with NLTK.
3. **Two similarity scores** against every job description (`recommendation_engine.py`):
   - **Semantic:** sentence embeddings from `paraphrase-multilingual-MiniLM-L12-v2` (sentence-transformers) and cosine similarity.
   - **Lexical:** TF-IDF vectors and cosine similarity (scikit-learn).
4. **Ranking:** final score = 0.7 × semantic + 0.3 × TF-IDF. The top 10 jobs are returned with a label and summary statistics (`ranking.py`).

## Project structure

```
app.py                     Flask routes: upload, results, demo, JSON API
preprocessing.py           text extraction and cleaning
model_loader.py            loads the embedding model, TF-IDF vectorizer and job data
recommendation_engine.py   similarity scores and top-N recommendations
ranking.py                 match labels and summary statistics
datasets/jobs.csv          job offers (title, company, location, cleaned text)
templates/, static/        web interface
```

## Run it

Python 3.9+.

```bash
pip install -r requirements.txt
export SECRET_KEY="any-long-random-string"   # optional, used to sign Flask sessions
python app.py
```

Open http://localhost:5000. The `/demo` page shows results for a sample CV without uploading anything.
The first run downloads the embedding model (about 470 MB).

The `Procfile` lets you deploy it as is on Heroku-style platforms (`web: python app.py`, port from `$PORT`).

## Routes

| Route | What it does |
|---|---|
| `GET /` | Upload page |
| `POST /upload` | Analyses the uploaded CV and shows the ranked jobs |
| `GET /demo` | Results for a built-in sample CV |
| `GET /api/results` | Last results as JSON |

## Tech stack

Python, Flask, sentence-transformers, scikit-learn, NLTK, pandas, NumPy, PyPDF2, python-docx.

## License

MIT, see [LICENSE](LICENSE).
