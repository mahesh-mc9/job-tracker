FROM python:3.12-slim
WORKDIR /app
RUN useradd --create-home scout && mkdir /data && chown scout:scout /data
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY scout/ scout/
COPY job_tracker/ job_tracker/
COPY scout_app.py LICENSE ./
USER scout
VOLUME /data
EXPOSE 8765
HEALTHCHECK --interval=10s --timeout=4s --start-period=5s --retries=3 CMD ["python", "-m", "scout.launch_url", "--check"]
CMD ["python", "-u", "scout_app.py", "--container", "--headless", "--home", "/data"]
