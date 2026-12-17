FROM node:22-slim@sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb AS web
WORKDIR /source/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7
WORKDIR /app
COPY requirements-runtime.lock ./
RUN pip install --no-cache-dir -r requirements-runtime.lock
COPY tourismo ./tourismo
COPY data ./data
COPY configs ./configs
COPY artifacts/vision.onnx artifacts/vision.json ./artifacts/
COPY docs/licences/clip-mit.txt ./artifacts/NOTICE-CLIP.txt
COPY scripts/__init__.py scripts/verify_delivery.py scripts/load_postgis.py ./scripts/
RUN python -m scripts.verify_delivery
COPY --from=web /source/frontend/dist ./frontend/dist
ENV PORT=8000
CMD ["sh", "-c", "exec uvicorn tourismo.api:app --host 0.0.0.0 --port ${PORT} --workers 1"]
