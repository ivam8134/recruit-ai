def get_match_label(score):
    if score >= 75:
        return {'label': 'Excellent Match', 'color': '#00d4aa', 'badge': 'success'}
    elif score >= 55:
        return {'label': 'Good Match', 'color': '#4a9eff', 'badge': 'primary'}
    elif score >= 35:
        return {'label': 'Fair Match', 'color': '#ffd166', 'badge': 'warning'}
    else:
        return {'label': 'Low Match', 'color': '#ff6b6b', 'badge': 'danger'}


def enrich_results(results):
    for r in results:
        meta = get_match_label(r['combined_score'])
        r['match_label'] = meta['label']
        r['match_color'] = meta['color']
        r['match_badge'] = meta['badge']
    return results


def get_summary_stats(results):
    if not results:
        return {}
    scores = [r['combined_score'] for r in results]
    return {
        'top_score': scores[0],
        'avg_score': round(sum(scores) / len(scores), 1),
        'excellent_count': sum(1 for s in scores if s >= 75),
        'good_count': sum(1 for s in scores if 55 <= s < 75),
    }
