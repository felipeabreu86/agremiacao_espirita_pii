# ---------------------------
# Estágio 1: Build Image
# ---------------------------
FROM python:3.13-alpine3.22 AS builder

# Variáveis de ambiente
ENV POETRY_VERSION=2.2.1 \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=1 \
    POETRY_VIRTUALENVS_CREATE=1 \
    PATH="/root/.local/bin:$PATH"

# Definir o diretório para build
WORKDIR /app

# Copiar apenas arquivos necessários para instalação
COPY pyproject.toml poetry.lock ./

RUN set -ex \
    # Instalar dependências de build
    && apk add --no-cache --virtual .build-deps gcc musl-dev libffi-dev python3-dev openssl-dev \
    # Instalar Poetry
    && pip install --no-cache-dir "poetry==$POETRY_VERSION" && poetry lock \
    # Instalar dependências da aplicação
    && poetry install --only main --no-root --no-interaction --no-ansi \
    # Remover dependências de build
    && pip uninstall poetry -y \
    && apk del .build-deps \
    && rm -rf /root/.cache/

# Copia todo o código-fonte (exceto o que está no .dockerignore)
COPY . .

# ---------------------------
# Estágio 2: Runtime Image
# ---------------------------
FROM python:3.13-alpine3.22

# Variáveis de ambiente
ENV PYTHONPATH=/app/src/ \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH" \
    NLS_LANG=AMERICAN_AMERICA.AL32UTF8

# Definir o diretório de trabalho no container
WORKDIR /app

# Copiar app (código fonte) e libs instaladas no estágio builder (.venv)
COPY --from=builder /app /app

# Instalar dcron para tarefas agendadas
RUN apk add --no-cache dcron tzdata

# Criar usuário não-root
RUN addgroup -g 1000 appuser && \
    adduser -D -u 1000 -G appuser appuser

# Criar diretórios e dar permissões ao appuser
RUN mkdir -p /var/spool/cron/crontabs && \
    chown -R appuser:appuser /app && \
    chown -R appuser:appuser /var/spool/cron/crontabs && \
    chmod +x /app/docker/docker-entrypoint.sh

# Expor a porta
EXPOSE 8000

# Definir entrypoint
ENTRYPOINT ["/app/docker/docker-entrypoint.sh"]