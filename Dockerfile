FROM python:3.12-slim
WORKDIR /app
COPY . .
ENV PORT=8000
EXPOSE 8000
RUN useradd -m app && mkdir -p data && chown -R app data
USER app
CMD ["python", "-m", "app.serve2"]
