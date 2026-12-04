FROM python:3.12-slim
WORKDIR /app
COPY manifest.json README.md LICENSE run.py sample.csv test_run.py serve.py deploy.py Dockerfile verification.json /app/
RUN useradd --system --uid 10001 --create-home solution
USER 10001
ENV SOLUTION_HOST=0.0.0.0 PORT=8080 PYTHONDONTWRITEBYTECODE=1
EXPOSE 8080
CMD ["python", "serve.py"]
