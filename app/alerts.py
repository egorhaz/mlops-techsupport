import json

from app.config import ROOT


def check_metrics(stats):
    config = json.loads(
        (ROOT / 'configs/monitoring.json').read_text()
    )

    if stats['total_requests'] < config['min_requests']:
        return {
            'status': 'INSUFFICIENT_DATA',
            'alerts': []
        }

    alerts = []

    thresholds = {
        'p95_latency_ms': config['max_p95_latency_ms'],
        'error_rate': config['max_error_rate'],
        'server_error_rate': config['max_server_error_rate']
    }

    for metric, threshold in thresholds.items():
        if stats[metric] > threshold:
            alerts.append({
                'metric': metric,
                'value': stats[metric],
                'threshold': threshold
            })

    return {
        'status': 'DEGRADED' if alerts else 'HEALTHY',
        'alerts': alerts
    }
