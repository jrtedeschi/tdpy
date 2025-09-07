# Makefile para gerenciar o projeto Spark + MinIO
# Autor: tdpy
# Descrição: Comandos para gerenciar ambiente Docker com Apache Spark e MinIO

.PHONY: help build up down restart logs status clean install-deps run-example create-bucket list-buckets test

# Variáveis
COMPOSE_FILE = docker-compose.yml
PROJECT_NAME = tdpy-spark-minio
BUCKET_NAME = dados-empresa

# Cores para output
GREEN = \033[0;32m
YELLOW = \033[1;33m
RED = \033[0;31m
NC = \033[0m # No Color

# Comando padrão
.DEFAULT_GOAL := help

## Mostra esta mensagem de ajuda
help:
	@echo "$(GREEN)🚀 Comandos disponíveis para $(PROJECT_NAME):$(NC)"
	@echo ""
	@echo "$(YELLOW)📦 Gerenciamento de Containers:$(NC)"
	@echo "  make up          - Inicia todos os serviços"
	@echo "  make down        - Para todos os serviços (pergunta sobre limpeza)"
	@echo "  make down-force  - Para todos os serviços (sem pergunta)"
	@echo "  make restart     - Reinicia todos os serviços"
	@echo "  make build       - Constrói as imagens"
	@echo "  make status      - Mostra status dos containers"
	@echo ""
	@echo "$(YELLOW)📊 Monitoramento:$(NC)"
	@echo "  make logs        - Mostra logs de todos os serviços"
	@echo "  make logs-minio  - Mostra logs do MinIO"
	@echo "  make logs-spark  - Mostra logs do Spark"
	@echo "  make logs-jupyter - Mostra logs do Jupyter"
	@echo ""
	@echo "$(YELLOW)🔧 Desenvolvimento:$(NC)"
	@echo "  make jupyter     - Abre Jupyter no navegador"
	@echo "  make spark-ui    - Abre Spark UI no navegador"
	@echo "  make minio-ui    - Abre MinIO Console no navegador"
	@echo "  make shell-spark - Acessa shell do Spark Master"
	@echo "  make shell-minio - Acessa shell do MinIO"
	@echo ""
	@echo "$(YELLOW)📁 Dados:$(NC)"
	@echo "  make create-bucket           - Cria bucket padrão 'dados-empresa'"
	@echo "  make create-bucket BUCKET=nome - Cria bucket com nome específico"
	@echo "  make list-buckets            - Lista todos os buckets existentes"
	@echo "  make run-example             - Executa script de exemplo"
	@echo "  make test                    - Executa testes básicos"
	@echo ""
	@echo "$(YELLOW)🧹 Limpeza:$(NC)"
	@echo "  make clean        - Remove containers e volumes"
	@echo "  make clean-all    - Remove tudo (containers, volumes, imagens)"
	@echo ""

## Inicia todos os serviços
up:
	@echo "$(GREEN)🚀 Iniciando serviços...$(NC)"
	docker-compose -f $(COMPOSE_FILE) up -d
	@echo "$(GREEN)✅ Serviços iniciados!$(NC)"
	@echo "$(YELLOW)📋 Acesse:$(NC)"
	@echo "  - MinIO Console: http://localhost:9001"
	@echo "  - Spark Master UI: http://localhost:8080"
	@echo "  - Jupyter Notebook: http://localhost:8888"

## Para todos os serviços (com pergunta de limpeza)
down:
	@echo "$(YELLOW)🛑 Parando serviços...$(NC)"
	docker-compose -f $(COMPOSE_FILE) down
	@echo "$(GREEN)✅ Serviços parados!$(NC)"
	@echo ""
	@echo "$(YELLOW)🧹 Deseja fazer limpeza dos volumes? (y/N)$(NC)"
	@read -p "> " cleanup; \
	if [ "$$cleanup" = "y" ] || [ "$$cleanup" = "Y" ]; then \
		echo "$(YELLOW)🧹 Removendo volumes...$(NC)"; \
		docker-compose -f $(COMPOSE_FILE) down -v; \
		docker system prune -f; \
		echo "$(GREEN)✅ Limpeza concluída!$(NC)"; \
	else \
		echo "$(GREEN)✅ Serviços parados (volumes mantidos)!$(NC)"; \
	fi

## Para todos os serviços (sem pergunta)
down-force:
	@echo "$(YELLOW)🛑 Parando serviços...$(NC)"
	docker-compose -f $(COMPOSE_FILE) down
	@echo "$(GREEN)✅ Serviços parados!$(NC)"

## Reinicia todos os serviços
restart: down up

## Constrói as imagens
build:
	@echo "$(GREEN)🔨 Construindo imagens...$(NC)"
	docker-compose -f $(COMPOSE_FILE) build
	@echo "$(GREEN)✅ Imagens construídas!$(NC)"

## Mostra status dos containers
status:
	@echo "$(GREEN)📊 Status dos containers:$(NC)"
	docker-compose -f $(COMPOSE_FILE) ps

## Mostra logs de todos os serviços
logs:
	@echo "$(GREEN)📋 Logs dos serviços:$(NC)"
	docker-compose -f $(COMPOSE_FILE) logs -f

## Mostra logs do MinIO
logs-minio:
	@echo "$(GREEN)📋 Logs do MinIO:$(NC)"
	docker-compose -f $(COMPOSE_FILE) logs -f minio

## Mostra logs do Spark
logs-spark:
	@echo "$(GREEN)📋 Logs do Spark:$(NC)"
	docker-compose -f $(COMPOSE_FILE) logs -f spark-master spark-worker-1 spark-worker-2

## Mostra logs do Jupyter
logs-jupyter:
	@echo "$(GREEN)📋 Logs do Jupyter:$(NC)"
	docker-compose -f $(COMPOSE_FILE) logs -f jupyter

## Abre Jupyter no navegador
jupyter:
	@echo "$(GREEN)🌐 Abrindo Jupyter Notebook...$(NC)"
	@echo "$(YELLOW)Token será exibido nos logs do container$(NC)"
	@command -v open >/dev/null 2>&1 && open http://localhost:8888 || echo "Acesse: http://localhost:8888"

## Abre Spark UI no navegador
spark-ui:
	@echo "$(GREEN)🌐 Abrindo Spark UI...$(NC)"
	@command -v open >/dev/null 2>&1 && open http://localhost:8080 || echo "Acesse: http://localhost:8080"

## Abre MinIO Console no navegador
minio-ui:
	@echo "$(GREEN)🌐 Abrindo MinIO Console...$(NC)"
	@command -v open >/dev/null 2>&1 && open http://localhost:9001 || echo "Acesse: http://localhost:9001"

## Acessa shell do Spark Iceberg
shell-spark:
	@echo "$(GREEN)🐚 Acessando shell do Spark Iceberg...$(NC)"
	docker exec -it spark-iceberg /bin/bash

## Acessa shell do MinIO
shell-minio:
	@echo "$(GREEN)🐚 Acessando shell do MinIO...$(NC)"
	docker exec -it minio /bin/sh

## Cria bucket no MinIO
create-bucket:
	@if [ -z "$(BUCKET)" ]; then \
		echo "$(YELLOW)📁 Criando bucket '$(BUCKET_NAME)' no MinIO...$(NC)"; \
		BUCKET_NAME=$(BUCKET_NAME); \
	else \
		echo "$(YELLOW)📁 Criando bucket '$(BUCKET)' no MinIO...$(NC)"; \
		BUCKET_NAME=$(BUCKET); \
	fi; \
	echo "$(YELLOW)Aguarde o MinIO estar pronto...$(NC)"; \
	sleep 10; \
	docker exec minio mc alias set myminio http://localhost:9000 admin password; \
	if docker exec minio mc ls myminio/$$BUCKET_NAME >/dev/null 2>&1; then \
		echo "$(YELLOW)⚠️ Bucket '$$BUCKET_NAME' já existe!$(NC)"; \
		echo "$(GREEN)✅ Bucket '$$BUCKET_NAME' está disponível.$(NC)"; \
	else \
		docker exec minio mc mb myminio/$$BUCKET_NAME; \
		echo "$(GREEN)✅ Bucket '$$BUCKET_NAME' criado com sucesso!$(NC)"; \
	fi

## Lista todos os buckets no MinIO
list-buckets:
	@echo "$(GREEN)📋 Listando buckets no MinIO...$(NC)"
	@echo "$(YELLOW)Aguarde o MinIO estar pronto...$(NC)"
	@sleep 5
	docker exec minio mc alias set myminio http://localhost:9000 admin password
	@echo "$(GREEN)📁 Buckets disponíveis:$(NC)"
	docker exec minio mc ls myminio/ || echo "$(RED)❌ Erro ao listar buckets ou MinIO não está acessível$(NC)"

## Executa script de exemplo
run-example: create-bucket
	@echo "$(GREEN)🚀 Executando script de exemplo...$(NC)"
	docker exec -it spark-iceberg spark-submit \
		--master spark://spark-iceberg:7077 \
		/opt/spark-apps/minio_spark_example.py

## Executa testes básicos
test:
	@echo "$(GREEN)🧪 Executando testes básicos...$(NC)"
	@echo "$(YELLOW)Testando conectividade...$(NC)"
	@docker exec minio mc admin info myminio || echo "$(RED)❌ MinIO não está acessível$(NC)"
	@docker exec spark-iceberg spark-submit --version || echo "$(RED)❌ Spark não está funcionando$(NC)"
	@echo "$(GREEN)✅ Testes concluídos!$(NC)"

## Remove containers e volumes
clean:
	@echo "$(YELLOW)🧹 Limpando containers e volumes...$(NC)"
	docker-compose -f $(COMPOSE_FILE) down -v
	docker system prune -f
	@echo "$(GREEN)✅ Limpeza concluída!$(NC)"

## Remove tudo (containers, volumes, imagens)
clean-all: clean
	@echo "$(YELLOW)🧹 Removendo imagens...$(NC)"
	docker-compose -f $(COMPOSE_FILE) down --rmi all
	@echo "$(GREEN)✅ Limpeza completa concluída!$(NC)"

## Instala dependências do sistema (macOS)
install-deps:
	@echo "$(GREEN)📦 Instalando dependências...$(NC)"
	@if command -v brew >/dev/null 2>&1; then \
		echo "$(YELLOW)Instalando Docker via Homebrew...$(NC)"; \
		brew install --cask docker; \
	else \
		echo "$(RED)❌ Homebrew não encontrado. Instale Docker manualmente.$(NC)"; \
	fi

## Mostra informações do ambiente
info:
	@echo "$(GREEN)📋 Informações do ambiente:$(NC)"
	@echo "$(YELLOW)Docker Version:$(NC)"
	@docker --version
	@echo "$(YELLOW)Docker Compose Version:$(NC)"
	@docker-compose --version
	@echo "$(YELLOW)Containers em execução:$(NC)"
	@docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

## Backup dos dados
backup:
	@echo "$(GREEN)💾 Criando backup dos dados...$(NC)"
	@mkdir -p backups
	docker run --rm -v tdpy-spark-minio_minio_data:/data -v $(PWD)/backups:/backup alpine tar czf /backup/minio-backup-$(shell date +%Y%m%d-%H%M%S).tar.gz -C /data .
	@echo "$(GREEN)✅ Backup criado em backups/$(NC)"

## Restaura backup dos dados
restore:
	@echo "$(GREEN)🔄 Restaurando backup...$(NC)"
	@echo "$(YELLOW)Arquivos de backup disponíveis:$(NC)"
	@ls -la backups/ 2>/dev/null || echo "Nenhum backup encontrado"
	@echo "$(YELLOW)Use: make restore-file FILE=nome-do-arquivo.tar.gz$(NC)"

## Restaura arquivo específico
restore-file:
	@if [ -z "$(FILE)" ]; then \
		echo "$(RED)❌ Especifique o arquivo: make restore-file FILE=nome-do-arquivo.tar.gz$(NC)"; \
		exit 1; \
	fi
	@echo "$(GREEN)🔄 Restaurando $(FILE)...$(NC)"
	docker run --rm -v tdpy-spark-minio_minio_data:/data -v $(PWD)/backups:/backup alpine tar xzf /backup/$(FILE) -C /data
	@echo "$(GREEN)✅ Restauração concluída!$(NC)"
