import os

bind = "0.0.0.0:5000"
workers = int(os.getenv("GUNICORN_WORKERS", "1"))
worker_class = "sync"
timeout = 180
graceful_timeout = 30
keepalive = 5

errorlog = "-"
accesslog = "-"
capture_output = True
enable_stdio_inheritance = True
