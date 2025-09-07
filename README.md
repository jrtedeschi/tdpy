# Apache Spark + MinIO Docker Compose

Este projeto configura um ambiente standalone com Apache Spark e MinIO para processamento de big data.

## 🚀 Serviços Incluídos

- **MinIO**: Object storage compatível com S3 (porta 9000)
- **Spark Master**: Nó principal do cluster Spark (porta 8080)
- **Spark Workers**: 2 workers para processamento distribuído (portas 8081, 8082)
- **Jupyter Notebook**: Ambiente de desenvolvimento (porta 8888)

## 📋 Pré-requisitos

- Docker
- Docker Compose
- 4GB+ de RAM disponível

## 🛠️ Como Usar

### Opção 1: Usando Makefile (Recomendado)

```bash
# Ver todos os comandos disponíveis
make help

# Iniciar todos os serviços
make up

# Ver status dos containers
make status

# Criar bucket no MinIO
make create-bucket

# Executar exemplo
make run-example
```

### Opção 2: Usando Docker Compose

```bash
# Iniciar os serviços
docker-compose up -d
```

### 2. Acessar as Interfaces

- **MinIO Console**: http://localhost:9001
  - Usuário: `admin`
  - Senha: `password`

- **Spark UI**: http://localhost:8080

- **Jupyter Notebook**: http://localhost:8888
  - Token será exibido nos logs do container

- **Iceberg REST API**: http://localhost:8181

### 3. Gerenciamento de Buckets

```bash
# Criar bucket padrão
make create-bucket

# Criar bucket com nome específico
make create-bucket BUCKET=meu-bucket

# Listar todos os buckets
make list-buckets
```

### 4. Comandos Úteis do Makefile

```bash
# Gerenciamento de containers
make up          # Inicia todos os serviços
make down        # Para todos os serviços (pergunta sobre limpeza)
make down-force  # Para todos os serviços (sem pergunta)
make restart     # Reinicia todos os serviços
make status      # Mostra status dos containers

# Monitoramento
make logs        # Mostra logs de todos os serviços
make logs-minio  # Logs específicos do MinIO
make logs-spark  # Logs específicos do Spark

# Desenvolvimento
make jupyter     # Abre Jupyter no navegador
make spark-ui    # Abre Spark UI no navegador
make minio-ui    # Abre MinIO Console no navegador
make shell-spark # Acessa shell do Spark Master

# Dados
make create-bucket           # Cria bucket padrão 'dados-empresa'
make create-bucket BUCKET=nome # Cria bucket com nome específico
make list-buckets            # Lista todos os buckets existentes
make run-example             # Executa script de exemplo
make test                    # Executa testes básicos

# Limpeza
make clean        # Remove containers e volumes
make clean-all    # Remove tudo (containers, volumes, imagens)
```

### 5. Executar Exemplos

#### Usando Makefile (Recomendado)
```bash
# Criar bucket e executar exemplo
make run-example
```

#### Usando Docker Compose
```bash
# Executar o script de exemplo
docker exec -it spark-master spark-submit \
  --master spark://spark-master:7077 \
  /opt/spark-apps/minio_spark_example.py
```

#### Jupyter Notebook
1. Acesse http://localhost:8888
2. Abra o notebook `spark_minio_demo.ipynb`
3. Execute as células sequencialmente

## 📁 Estrutura do Projeto

```
tdpy/
├── docker-compose.yml           # Configuração Docker Compose
├── Makefile                     # Comandos para gerenciar o projeto
├── warehouse/                   # Warehouse do Iceberg
├── notebooks/                   # Jupyter notebooks
│   ├── spark_minio_demo.ipynb
│   ├── spark_minio_helper_demo.ipynb
│   ├── iceberg_demo.ipynb       # Demo do Apache Iceberg
│   ├── 00_setup_spark_minio.py  # Setup automático
│   └── startup.py               # Inicialização Jupyter
├── spark-apps/                  # Scripts Python
│   ├── minio_spark_example.py
│   ├── spark_minio_helper.py    # Módulo helper personalizado
│   └── spark-iceberg.conf       # Configurações do Iceberg
└── README.md                    # Documentação
```

## 🔧 Configurações

### MinIO
- **Endpoint**: `http://minio:9000`
- **Access Key**: `admin`
- **Secret Key**: `password`

### Spark + Iceberg
- **Container**: `spark-iceberg`
- **Master URL**: `spark://spark-iceberg:7077`
- **Warehouse**: `s3a://warehouse/` (MinIO)
- **REST API**: `http://iceberg-rest:8181`

### Apache Iceberg
- **Catálogo Local**: `local` (Hadoop-based)
- **Catálogo Spark**: `spark_catalog` (Hive-based)
- **Warehouse**: `s3a://warehouse/` (MinIO)
- **Versão**: 1.9.2

## 🧊 Apache Iceberg

O projeto inclui suporte completo ao [Apache Iceberg](https://iceberg.apache.org/), uma especificação de tabela de dados moderna que oferece:

### ✨ Principais Benefícios
- **Schema Evolution**: Evolução de schema sem quebrar compatibilidade
- **Time Travel**: Acesso a versões históricas dos dados
- **Hidden Partitioning**: Particionamento automático e otimizado
- **ACID Transactions**: Transações atômicas e consistentes
- **Optimistic Concurrency**: Concorrência otimista para múltiplos writers
- **Advanced Filtering**: Filtros otimizados para melhor performance

### 📊 Exemplos de Uso
```python
# Criar tabela Iceberg
with create_spark_minio_session("MinhaApp", enable_iceberg=True) as helper:
    # Criar tabela particionada
    helper.create_iceberg_table("local.empresa.funcionarios", df, partition_by="departamento")
    
    # Schema evolution
    helper.get_session().sql("ALTER TABLE local.empresa.funcionarios ADD COLUMN email STRING")
    
    # Time travel
    df_historical = helper.get_session().sql("SELECT * FROM local.empresa.funcionarios VERSION AS OF 1")
    
    # Otimização
    helper.optimize_iceberg_table("local.empresa.funcionarios")
```

## 🚀 Módulo SparkMinIOHelper

O projeto inclui um módulo Python personalizado que facilita o trabalho com Spark, MinIO e Apache Iceberg:

### Funcionalidades
- ✅ Configuração automática do Spark para MinIO
- ✅ Suporte completo ao Apache Iceberg
- ✅ Funções de conveniência para leitura/escrita
- ✅ Suporte a CSV, Parquet e tabelas Iceberg
- ✅ Context manager para gerenciamento de sessões
- ✅ Configurações otimizadas para MinIO
- ✅ Schema Evolution e Time Travel

### Uso Básico
```python
# Importar o módulo
from spark_minio_helper import create_spark_minio_session

# Usar com context manager (recomendado)
with create_spark_minio_session("MinhaApp", enable_iceberg=True) as helper:
    # Criar tabela Iceberg
    helper.create_iceberg_table("local.empresa.funcionarios", df, partition_by="departamento")
    
    # Ler dados
    df = helper.read_iceberg_table("local.empresa.funcionarios")
    
    # Processar dados
    df_processed = df.filter(df.salario > 5000)
    
    # Adicionar dados à tabela
    helper.append_to_iceberg_table("local.empresa.funcionarios", df_processed)
```

### Funções Rápidas
```python
from spark_minio_helper import quick_read_csv, quick_write_csv

# Leitura rápida
df = quick_read_csv("dados-empresa", "funcionarios.csv")

# Escrita rápida
quick_write_csv(df, "dados-empresa", "resultados.csv")
```

## 📊 Exemplos de Uso

### Leitura de Dados (Método Tradicional)
```python
df = spark.read \
    .option("header", "true") \
    .csv("s3a://dados-empresa/funcionarios/")
```

### Escrita de Dados (Método Tradicional)
```python
df.write \
    .mode("overwrite") \
    .option("header", "true") \
    .csv("s3a://dados-empresa/resultados/")
```

## 🛑 Parar os Serviços

### Usando Makefile
```bash
make down        # Para os serviços
make clean       # Para e remove volumes
make clean-all   # Remove tudo
```

### Usando Docker Compose
```bash
docker-compose down
```

Para remover também os volumes:
```bash
docker-compose down -v
```

## 🔍 Monitoramento

- **Spark Master UI**: Monitora jobs e workers
- **MinIO Console**: Gerencia buckets e objetos
- **Docker Logs**: `docker-compose logs -f [service_name]`

## 📝 Notas Importantes

1. O primeiro acesso ao MinIO pode demorar alguns segundos
2. Certifique-se de criar o bucket `dados-empresa` antes de executar os exemplos
3. Os dados são persistidos em volumes Docker
4. Para desenvolvimento, use o Jupyter Notebook
5. Para produção, use os scripts Python diretamente
