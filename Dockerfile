FROM apify/actor-python:3.12
RUN pip install --no-cache-dir apify~=2.0
COPY regf_guard.py actor_main.py ./
CMD ["python3", "actor_main.py"]
