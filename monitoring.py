from collections import deque
from threading import Lock

import numpy as np


class MetricsCollector:

    def __init__(self, window_size=1000):
        self.records = deque(maxlen=window_size)
        self.lock = Lock()

    def record(self, latency_ms, status_code):
        with self.lock:
            self.records.append({
                'latency_ms': latency_ms,
                'status_code': status_code
            })

    def snapshot(self):
        with self.lock:
            records = list(self.records)

        total = len(records)

        latencies = [
            item['latency_ms'] for item in records
        ]

        errors = sum(
            item['status_code'] >= 400
            for item in records
        )

        server_errors = sum(
            item['status_code'] >= 500
            for item in records
        )

        return {
            'total_requests': total,
            'successful_requests': total - errors,
            'error_requests': errors,
            'server_errors': server_errors,
            'error_rate': round(errors / total, 4) if total else 0.0,
            'server_error_rate': round(server_errors / total, 4) if total else 0.0,
            'mean_latency_ms': round(float(np.mean(latencies)), 2) if total else 0.0,
            'p95_latency_ms': round(float(np.percentile(latencies, 95)), 2) if total else 0.0
        }


metrics = MetricsCollector()
