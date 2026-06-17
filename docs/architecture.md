# Architecture

Synchronous path: UI -> FastAPI -> feature builder -> model-serving -> decision engine -> response. Kafka is asynchronous for audit, replay, persistence, and downstream processing.
