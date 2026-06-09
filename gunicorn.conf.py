import multiprocessing
import os

bind = "0.0.0.0:5000"

# 1 worker on small machines (model is memory-heavy); scale up via env var
workers = int(os.getenv("GUNICORN_WORKERS", max(2, multiprocessing.cpu_count())))
worker_class = "sync"
worker_connections = 1000

# Allow plenty of time for the ML model to load on startup
timeout = 180
graceful_timeout = 30
keepalive = 5

# Logging
errorlog = "-"
accesslog = "-"
access_log_format = '%(h)s "%(r)s" %(s)s %(b)s %(D)sµs'
capture_output = True
enable_stdio_inheritance = True

# Reload on code change in dev (set via env)
reload = os.getenv("FLASK_ENV", "production") == "development"
