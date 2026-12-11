"""Gunicorn settings read automatically from the working directory (/app in the image).

The command line in the Dockerfile still sets bind, workers, threads and --preload.
This file only adds a hook: after each worker has started (after the fork, so
it may open database connections and run the model), fill that worker's course
encoding cache so its first /generate request is not slow (F12;
src/agent/warmup.py). The warm-up runs in a background thread, so the worker
serves at once; a request that arrives meanwhile shares the CPU and fills the
same cache. A failed warm-up is logged and changes nothing else.
"""
import threading


def post_worker_init(worker):
    from src.agent.warmup import warm_worker
    worker.log.info("worker %s: warming course encodings in the background", worker.pid)
    threading.Thread(target=warm_worker, args=(worker.wsgi,), name="course-warmup", daemon=True).start()
