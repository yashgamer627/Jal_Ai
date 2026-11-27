FROM python:3.11-slim AS model-build
WORKDIR /src/ml-service
COPY ml-service/requirements-hosted.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY ml-service/training ./training
RUN python training/generate_dataset.py \
    && cd training && python train_all.py

FROM maven:3.9-eclipse-temurin-17 AS java-build
WORKDIR /src/backend
COPY backend/pom.xml ./pom.xml
COPY backend/src ./src
RUN mvn -q -DskipTests package

FROM python:3.11-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/ml-service \
    JAVA_TOOL_OPTIONS="-Xms48m -Xmx160m -XX:MaxMetaspaceSize=96m -XX:ReservedCodeCacheSize=32m"
RUN apt-get update \
    && apt-get install -y --no-install-recommends openjdk-17-jre-headless \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY ml-service/requirements-hosted.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
    && rm /tmp/requirements.txt
COPY ml-service/app /app/ml-service/app
COPY --from=model-build /src/ml-service/models /app/ml-service/models
COPY --from=model-build /src/ml-service/reports /app/ml-service/reports
COPY --from=java-build /src/backend/target/jalai-backend-1.0.0.jar /app/backend.jar
COPY scripts/start-hosted.sh /app/start-hosted.sh
EXPOSE 8080
CMD ["sh", "/app/start-hosted.sh"]
