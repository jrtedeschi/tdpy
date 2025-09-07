# Comandos Avançados - Spark + MinIO

Este documento contém comandos avançados e dicas para trabalhar com o ambiente Spark + MinIO.

## 🚀 Início Rápido

```bash
# 1. Iniciar ambiente
make up

# 2. Aguardar serviços ficarem prontos
make status

# 3. Criar bucket no MinIO
make create-bucket

# 4. Executar exemplo
make run-example

# 5. Parar ambiente (com pergunta de limpeza)
make down
```

## 📊 Monitoramento Avançado

### Logs em Tempo Real
```bash
# Todos os serviços
make logs

# Serviço específico
make logs-minio
make logs-spark
make logs-jupyter

# Com filtro
docker-compose logs -f | grep ERROR
```

### Métricas de Performance
```bash
# Uso de CPU e memória
docker stats

# Informações detalhadas dos containers
docker inspect spark-master
docker inspect minio
```

## 🔧 Desenvolvimento

### Acessar Containers
```bash
# Shell do Spark Master
make shell-spark

# Shell do MinIO
make shell-minio

# Shell do Jupyter
docker exec -it jupyter /bin/bash
```

### Executar Scripts Personalizados
```bash
# Script Python personalizado
docker exec -it spark-master spark-submit \
  --master spark://spark-master:7077 \
  --py-files /opt/spark-apps/dependencies.py \
  /opt/spark-apps/meu_script.py

# Com configurações específicas
docker exec -it spark-master spark-submit \
  --master spark://spark-master:7077 \
  --driver-memory 2g \
  --executor-memory 4g \
  --executor-cores 2 \
  /opt/spark-apps/meu_script.py
```

### Debugging
```bash
# Ver logs detalhados do Spark
docker exec spark-master cat /opt/bitnami/spark/logs/spark-*.out

# Ver configurações do Spark
docker exec spark-master cat /opt/bitnami/spark/conf/spark-defaults.conf

# Ver logs do MinIO
docker exec minio cat /var/log/minio.log
```

## 📁 Gerenciamento de Dados

### Backup e Restore
```bash
# Criar backup
make backup

# Listar backups
ls -la backups/

# Restaurar backup
make restore-file FILE=minio-backup-20241201-143022.tar.gz
```

### Gerenciar Buckets no MinIO
```bash
# Listar buckets
docker exec minio mc ls myminio/

# Criar bucket
docker exec minio mc mb myminio/meu-bucket

# Remover bucket
docker exec minio mc rb myminio/meu-bucket

# Listar objetos
docker exec minio mc ls myminio/dados-empresa/
```

### Limpeza de Dados
```bash
# Limpar dados específicos
docker exec minio mc rm --recursive --force myminio/dados-empresa/

# Limpar logs antigos
docker exec spark-master find /opt/bitnami/spark/logs -name "*.out" -mtime +7 -delete
```

## 🔍 Troubleshooting

### Problemas Comuns

#### MinIO não está acessível
```bash
# Verificar se está rodando
make logs-minio

# Verificar conectividade
docker exec minio mc admin info myminio
```

#### Spark não consegue conectar no MinIO
```bash
# Verificar configurações
docker exec spark-master cat /opt/bitnami/spark/conf/spark-defaults.conf | grep s3a

# Testar conectividade
docker exec spark-master curl -I http://minio:9000
```

#### Jupyter não carrega
```bash
# Verificar logs
make logs-jupyter

# Reiniciar apenas o Jupyter
docker-compose restart jupyter
```

### Reset Completo
```bash
# Parar tudo e limpar
make clean-all

# Reconstruir e iniciar
make build
make up
```

### Comandos de Parada
```bash
# Parar com pergunta sobre limpeza (recomendado)
make down

# Parar sem perguntas (volumes mantidos)
make down-force

# Parar e limpar volumes
make clean
```

## 📈 Otimização de Performance

### Configurações do Spark
```bash
# Aumentar memória dos workers
# Editar docker-compose.yml:
# SPARK_WORKER_MEMORY=4G

# Aumentar número de cores
# SPARK_WORKER_CORES=4

# Reiniciar workers
docker-compose restart spark-worker-1 spark-worker-2
```

### Configurações do MinIO
```bash
# Aumentar cache do MinIO
# Adicionar no docker-compose.yml:
# MINIO_CACHE_DRIVES=/tmp/cache
# MINIO_CACHE_EXCLUDE="*.pdf,*.mp4"
```

## 🔐 Segurança

### Alterar Credenciais
```bash
# 1. Parar serviços
make down

# 2. Editar docker-compose.yml
# MINIO_ROOT_USER=novo_usuario
# MINIO_ROOT_PASSWORD=nova_senha

# 3. Reiniciar
make up
```

### Configurar SSL/TLS
```bash
# Adicionar certificados no docker-compose.yml
# volumes:
#   - ./certs:/root/.minio/certs
```

## 📝 Logs e Debugging

### Níveis de Log
```bash
# Spark - Logs detalhados
docker exec spark-master spark-submit \
  --conf "spark.eventLog.enabled=true" \
  --conf "spark.eventLog.dir=/tmp/spark-events" \
  /opt/spark-apps/meu_script.py

# MinIO - Debug mode
# Adicionar no docker-compose.yml:
# MINIO_LOG_LEVEL=DEBUG
```

### Coletar Informações para Suporte
```bash
# Informações do sistema
make info

# Logs completos
make logs > logs-completos.txt

# Configurações
docker exec spark-master cat /opt/bitnami/spark/conf/spark-defaults.conf > spark-config.txt
```

## 🚀 Deploy em Produção

### Variáveis de Ambiente
```bash
# Criar arquivo .env
cp config.env.example .env

# Editar configurações
nano .env

# Usar no docker-compose
docker-compose --env-file .env up -d
```

### Monitoramento Contínuo
```bash
# Script de monitoramento
#!/bin/bash
while true; do
  make status
  sleep 30
done
```

### Backup Automático
```bash
# Adicionar ao crontab
# 0 2 * * * cd /path/to/tdpy && make backup
```
