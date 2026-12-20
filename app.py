from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import os
import json
from werkzeug.utils import secure_filename
from preprocessing import preprocess_cv
from recommendation_engine import get_recommendations, get_score_distribution
from ranking import enrich_results, get_summary_stats

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY') or os.urandom(24)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}
os.makedirs('uploads', exist_ok=True)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload():
    if 'cv_file' not in request.files:
        flash('No file selected.', 'error')
        return redirect(url_for('index'))

    file = request.files['cv_file']
    if file.filename == '':
        flash('No file selected.', 'error')
        return redirect(url_for('index'))

    if not allowed_file(file.filename):
        flash('Unsupported file type. Use PDF, DOCX, or TXT.', 'error')
        return redirect(url_for('index'))

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    cv_data = preprocess_cv(filepath)

    if not cv_data['cleaned_text']:
        flash('Could not extract text from file.', 'error')
        return redirect(url_for('index'))

    top_n = int(request.form.get('top_n', 10))
    results = get_recommendations(cv_data['cleaned_text'], top_n=top_n)
    results = enrich_results(results)

    distribution = get_score_distribution(cv_data['cleaned_text'])
    stats = get_summary_stats(results)

    # Store in session for API access
    session['last_results'] = json.dumps(results)
    session['last_distribution'] = json.dumps(distribution)

    # Clean up
    try:
        os.remove(filepath)
    except:
        pass

    return render_template(
        'results.html',
        results=results,
        cv_data=cv_data,
        stats=stats,
        distribution=distribution,
        filename=filename
    )


@app.route('/api/results')
def api_results():
    results = session.get('last_results', '[]')
    return jsonify(json.loads(results))


@app.route('/demo')
def demo():
    # Demo with a sample CV text
    sample_cv = """
    python machine learning deep learning tensorflow keras
    data science nlp natural language processing
    scikit-learn pandas numpy sql data analysis
    computer vision pytorch transformers bert
    """
    from preprocessing import clean_text
    cleaned = clean_text(sample_cv)
    results = get_recommendations(cleaned, top_n=10)
    results = enrich_results(results)
    distribution = get_score_distribution(cleaned)
    stats = get_summary_stats(results)
    cv_data = {
        'raw_text': sample_cv,
        'cleaned_text': cleaned,
        'language': 'english',
        'word_count': len(sample_cv.split())
    }
    return render_template(
        'results.html',
        results=results,
        cv_data=cv_data,
        stats=stats,
        distribution=distribution,
        filename='demo_cv.txt'
    )


import os
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)