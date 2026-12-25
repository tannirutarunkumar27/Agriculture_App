# Build from the repository root:  docker build -f app/Dockerfile -t crop-advisor .
FROM python:3.12-slim
WORKDIR /srv
COPY pyproject.toml ./
COPY cropdss ./cropdss
COPY app ./app
COPY scripts/export_envelopes.py ./scripts/export_envelopes.py
RUN pip install --no-cache-dir . fastapi "uvicorn[standard]" pyreadr \
 && python scripts/export_envelopes.py /tmp/ecocrop.rds        # fetches FAO EcoCrop at build time; licence for redistributing the table is unresolved, so nothing is committed
ENV APP_ORIGINS="" ACCOUNTS_DB=/data/accounts.sqlite
# farmer accounts and fields (only after consent); mount persistent storage here. The server will not start
# without ACCOUNTS_SECRET (docker run -e ACCOUNTS_SECRET=...); ACCOUNTS_DB="" turns accounts off
RUN mkdir -p /data
VOLUME /data
EXPOSE 8000
# no access log: request lines would carry client IPs; the app itself stores and logs nothing
CMD ["uvicorn", "app.server.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
