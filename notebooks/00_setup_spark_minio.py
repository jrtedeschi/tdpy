#!/usr/bin/env python3
"""
Script de inicialização para Jupyter Notebook
Configura automaticamente o ambiente Spark + MinIO
"""

import sys
import os

# Adicionar o diretório spark-apps ao path
sys.path.append('/opt/spark-apps')

# Importar o helper
from spark_minio_helper import SparkMinIOHelper, create_spark_minio_session

# Configurações padrão
MINIO_ENDPOINT = "http://minio:9000"
MINIO_ACCESS_KEY = "admin"
MINIO_SECRET_KEY = "password"
SPARK_MASTER = "spark://spark-iceberg:7077"

print("🚀 Configurando ambiente Spark + MinIO...")
print(f"📊 MinIO Endpoint: {MINIO_ENDPOINT}")
print(f"🔗 Spark Master: {SPARK_MASTER}")

# Criar helper global
spark_helper = None

def get_spark_helper(enable_iceberg=True):
    """Retorna o helper Spark-MinIO configurado"""
    global spark_helper
    if spark_helper is None:
        spark_helper = create_spark_minio_session(
            app_name="Jupyter-Notebook",
            minio_endpoint=MINIO_ENDPOINT,
            minio_access_key=MINIO_ACCESS_KEY,
            minio_secret_key=MINIO_SECRET_KEY,
            enable_iceberg=enable_iceberg
        )
    return spark_helper

def quick_start(enable_iceberg=True):
    """Inicia rapidamente uma sessão Spark com MinIO"""
    return get_spark_helper(enable_iceberg)

# Criar funções de conveniência
def read_csv(bucket, path, **kwargs):
    """Lê CSV do MinIO"""
    return get_spark_helper().read_csv_from_minio(bucket, path, **kwargs)

def write_csv(df, bucket, path, **kwargs):
    """Escreve CSV no MinIO"""
    return get_spark_helper().write_csv_to_minio(df, bucket, path, **kwargs)

def read_parquet(bucket, path):
    """Lê Parquet do MinIO"""
    return get_spark_helper().read_parquet_from_minio(bucket, path)

def write_parquet(df, bucket, path, **kwargs):
    """Escreve Parquet no MinIO"""
    return get_spark_helper().write_parquet_to_minio(df, bucket, path, **kwargs)

def list_bucket(bucket, prefix=""):
    """Lista conteúdo de um bucket"""
    return get_spark_helper().list_bucket_contents(bucket, prefix)

# Funções específicas para Iceberg
def create_iceberg_table(table_name, df, partition_by=None):
    """Cria tabela Iceberg"""
    return get_spark_helper(enable_iceberg=True).create_iceberg_table(table_name, df, partition_by)

def read_iceberg_table(table_name):
    """Lê tabela Iceberg"""
    return get_spark_helper(enable_iceberg=True).read_iceberg_table(table_name)

def append_to_iceberg_table(table_name, df):
    """Adiciona dados a tabela Iceberg"""
    return get_spark_helper(enable_iceberg=True).append_to_iceberg_table(table_name, df)

def list_iceberg_tables(catalog="local", database="default"):
    """Lista tabelas Iceberg"""
    return get_spark_helper(enable_iceberg=True).list_iceberg_tables(catalog, database)

def describe_iceberg_table(table_name):
    """Descreve tabela Iceberg"""
    return get_spark_helper(enable_iceberg=True).describe_iceberg_table(table_name)

def optimize_iceberg_table(table_name):
    """Otimiza tabela Iceberg"""
    return get_spark_helper(enable_iceberg=True).optimize_iceberg_table(table_name)

print("✅ Ambiente configurado! Use 'quick_start()' para começar.")
print("📚 Funções disponíveis:")
print("  - CSV/Parquet: read_csv, write_csv, read_parquet, write_parquet, list_bucket")
print("  - Iceberg: create_iceberg_table, read_iceberg_table, append_to_iceberg_table")
print("  - Iceberg: list_iceberg_tables, describe_iceberg_table, optimize_iceberg_table")
