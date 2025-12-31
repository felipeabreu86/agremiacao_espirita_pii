#!/bin/sh
# Script de inicialização do container Docker para aplicação Django
# Prepara o ambiente, configura cron jobs e inicia o servidor Gunicorn

# Interrompe a execução se qualquer comando falhar
set -e

# ============================================================================
# PREPARAÇÃO DO AMBIENTE
# ============================================================================

# Criar diretório de logs e garantir permissões completas (rwx para todos)
# Necessário porque o Django e o cron job precisam escrever logs
mkdir -p /app/logs
touch /app/logs/debug.log
chmod 777 /app/logs /app/logs/debug.log

# ============================================================================
# INICIALIZAÇÃO DO DJANGO
# ============================================================================

echo "Aplicando migrações do Django..."
# Aplica todas as migrações pendentes do banco de dados
# --noinput: executa sem interação do usuário
python /app/src/aepedroii/manage.py migrate --noinput

echo "Coletando os arquivos estáticos do Django..."
# Coleta todos os arquivos estáticos (CSS, JS, imagens) em um único diretório
# Necessário para servir assets em produção via WhiteNoise
# --noinput: sobrescreve arquivos existentes sem confirmação
python /app/src/aepedroii/manage.py collectstatic --noinput

# ============================================================================
# CONFIGURAÇÃO DO CRON JOB
# ============================================================================

echo "Criando script wrapper para o cron job..."
# Cria um script shell que será executado pelo cron
# O wrapper é necessário para garantir que as variáveis de ambiente
# estejam configuradas corretamente quando o cron executar
cat > /app/docker/run-atualizar-avisos.sh << 'EOF'
#!/bin/sh
# Define variáveis de ambiente necessárias para o Django
export PYTHONPATH=/app/src/
export PATH=/app/.venv/bin:/usr/local/bin:/usr/bin:/bin
# Navega para o diretório do projeto Django
cd /app/src/aepedroii
# Executa o comando de management customizado
python manage.py atualizar_avisos
EOF

# Torna o script executável
chmod +x /app/docker/run-atualizar-avisos.sh

echo "Configurando dcron..."
# Cria o diretório necessário para os crontabs do dcron
mkdir -p /var/spool/cron/crontabs

# Cria o arquivo de configuração do cron job
# Formato: minuto hora dia mês dia_da_semana comando
# * * * * * = executa a cada minuto (para testes)
# 0 3 * * * = executa todo dia às 03:00 (para produção)
cat > /tmp/cronjob << 'EOF'
0 3 * * * /app/docker/run-atualizar-avisos.sh >> /app/logs/cron.log 2>&1
EOF

# Instala o cron job para o usuário appuser
# -u appuser: define que o job será executado como usuário não-root
crontab -u appuser /tmp/cronjob

# Remove o arquivo temporário
rm /tmp/cronjob

# ============================================================================
# INICIALIZAÇÃO DOS SERVIÇOS
# ============================================================================

echo "Iniciando dcron..."
# Inicia o daemon do cron em background
# -b: modo background
# -L: define o arquivo de log do daemon
crond -b -L /app/logs/crond.log

echo "Iniciando Gunicorn..."
# Inicia o servidor de aplicação Gunicorn
# exec: substitui o processo atual pelo Gunicorn (PID 1)
# --bind: endereço e porta para escutar
# --user/--group: executa workers como usuário não-root (segurança)
# --workers: número de processos workers (recomendado: 2-4 x núcleos de CPU)
# --timeout: tempo máximo de resposta antes de reiniciar worker
# --log-level: nível de detalhamento dos logs
# --preload: carrega o código da aplicação antes de criar workers (economia de memória)
exec gunicorn aepedroii.setup.wsgi:application \
    --bind 0.0.0.0:8000 \
    --user appuser \
    --group appuser \
    --workers 3 \
    --timeout 120 \
    --log-level debug \
    --preload