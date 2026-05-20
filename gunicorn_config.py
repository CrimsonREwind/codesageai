"""
Gunicorn configuration file for CodeSage project
Place this file in the project root directory
"""

import multiprocessing

# Server socket
bind = "127.0.0.1:8000"  # Bind to localhost only, Nginx will proxy
backlog = 2048

# Worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2

# Logging
accesslog = "/var/log/gunicorn/access.log"
errorlog = "/var/log/gunicorn/error.log"
loglevel = "info"

# Process naming
proc_name = "codesage"

# Server mechanics
daemon = False
pidfile = "/var/run/gunicorn.pid"
umask = 0
user = None
group = None
tmp_upload_dir = None

# SSL - uncomment if using SSL
# keyfile = "/etc/ssl/private/codesage.key"
# certfile = "/etc/ssl/certs/codesage.crt"

# Server hooks
def on_starting(server):
    print("Gunicorn server is starting...")

def when_ready(server):
    print("Gunicorn server is ready. Spawning workers")

def on_exit(server):
    print("Gunicorn server is exiting")
