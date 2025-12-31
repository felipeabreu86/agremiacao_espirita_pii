# Agremiação Espírita Pedro II

## Gerar uma imagem Docker

Diretamente da raiz do projeto, crie uma nova imagem atualizando a tag conforme a versão desejada (exemplo: `1.0.0`):

```bash
docker build -f ./docker/Dockerfile -t aepedroii:1.0.0 .
```

```bash
docker-compose -f ./docker/docker-compose.yml --env-file .env up -d
```

## Backup do Banco de Dados

```bash
# Linux
python manage.py dumpdata > backup_$(date +%Y%m%d).json

# Windows
python manage.py dumpdata > "backup_$(Get-Date -Format 'yyyyMMdd').json"
```
