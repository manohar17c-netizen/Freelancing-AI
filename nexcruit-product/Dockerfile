FROM python:3.13-slim
WORKDIR /app
COPY nexcruit-product/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY hrms-ai-demo/ ./hrms-ai-demo/
COPY nexcruit-product/ ./nexcruit-product/
ENV PORT=10000 NEXCRUIT_DB=/data/workspace.sqlite3
EXPOSE 10000
CMD ["sh", "-c", "exec uvicorn server:app --app-dir nexcruit-product --host 0.0.0.0 --port \"$PORT\" --proxy-headers --forwarded-allow-ips='*'"]
