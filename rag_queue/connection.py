from redis import Redis
from rq import Queue
import os

redis_host = os.getenv("REDIS_HOST", "localhost")
queue = Queue(connection=Redis(host=redis_host))
