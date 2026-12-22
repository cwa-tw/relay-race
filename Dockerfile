FROM python:3.12-slim
COPY relay-race.py /relay-race.py
USER 1000
ENTRYPOINT ["python", "/relay-race.py"]
