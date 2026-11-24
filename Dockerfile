FROM python:3.13-alpine
RUN adduser -D -u 1000 app
COPY app.py /app/app.py
USER 1000
ENV APP_PORT=8080
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import os,urllib.request as u;u.urlopen('http://127.0.0.1:'+os.environ.get('APP_PORT','8080')+'/healthz',timeout=3)" || exit 1
CMD ["python", "-u", "/app/app.py"]
