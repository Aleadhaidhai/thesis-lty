FROM mcr.microsoft.com/devcontainers/java:1-21-bookworm

ARG PANDOC_VERSION=3.14

RUN apt-get update && apt-get install -y --no-install-recommends \
        libreoffice-writer-nogui \
        fonts-noto-cjk \
        fonts-wqy-zenhei \
        fonts-arphic-ukai \
        fonts-liberation2 \
        fontconfig \
        default-mysql-client \
        redis-tools \
        netcat-openbsd \
        curl \
        jq \
        unzip \
    && ARCH="$(dpkg --print-architecture)" \
    && curl -fsSL "https://github.com/jgm/pandoc/releases/download/${PANDOC_VERSION}/pandoc-${PANDOC_VERSION}-1-${ARCH}.deb" -o /tmp/pandoc.deb \
    && dpkg -i /tmp/pandoc.deb \
    && rm -f /tmp/pandoc.deb \
    && fc-cache -f \
    && rm -rf /var/lib/apt/lists/*
