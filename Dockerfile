FROM python:3.12-slim-bookworm
WORKDIR /srv/furrow
ENV PYTHONDONTWRITEBYTECODE=1 FURROW_HOST=0.0.0.0
COPY serve.py examples.py load.py ./
COPY furrow ./furrow
COPY public ./public
USER 65534:65534
EXPOSE 8721
CMD ["python","serve.py"]
