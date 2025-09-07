#!/usr/bin/env python3
"""
Exemplo de script para conectar Apache Spark com MinIO
Este script demonstra como ler e escrever dados do MinIO usando Spark
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, count, avg
import os

def create_spark_session():
    """Cria uma sessão Spark configurada para trabalhar com MinIO"""
    
    # Configurações do MinIO
    minio_endpoint = "http://minio:9000"
    minio_access_key = "minioadmin"
    minio_secret_key = "minioadmin123"
    
    spark = SparkSession.builder \
        .appName("MinIO-Spark-Integration") \
        .config("spark.jars.packages", "org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.262") \
        .config("spark.hadoop.fs.s3a.endpoint", minio_endpoint) \
        .config("spark.hadoop.fs.s3a.access.key", minio_access_key) \
        .config("spark.hadoop.fs.s3a.secret.key", minio_secret_key) \
        .config("spark.hadoop.fs.s3a.path.style.access", "true") \
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
        .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false") \
        .getOrCreate()
    
    return spark

def create_sample_data(spark):
    """Cria dados de exemplo e salva no MinIO"""
    
    # Criar DataFrame de exemplo
    data = [
        ("João", "TI", 5000, "São Paulo"),
        ("Maria", "Marketing", 4500, "Rio de Janeiro"),
        ("Pedro", "TI", 6000, "Belo Horizonte"),
        ("Ana", "Vendas", 4000, "São Paulo"),
        ("Carlos", "TI", 5500, "Porto Alegre"),
        ("Lucia", "Marketing", 4800, "Brasília"),
        ("Roberto", "Vendas", 4200, "Salvador"),
        ("Fernanda", "TI", 6500, "São Paulo")
    ]
    
    columns = ["nome", "departamento", "salario", "cidade"]
    df = spark.createDataFrame(data, columns)
    
    # Salvar no MinIO (bucket: dados-empresa)
    df.write \
        .mode("overwrite") \
        .option("header", "true") \
        .csv("s3a://dados-empresa/funcionarios/")
    
    print("✅ Dados salvos no MinIO com sucesso!")
    return df

def read_from_minio(spark):
    """Lê dados do MinIO"""
    
    # Ler dados do MinIO
    df = spark.read \
        .option("header", "true") \
        .csv("s3a://dados-empresa/funcionarios/")
    
    print("📊 Dados lidos do MinIO:")
    df.show()
    
    return df

def analyze_data(df):
    """Realiza análises nos dados"""
    
    print("\n📈 Análises dos dados:")
    
    # Estatísticas por departamento
    print("\n1. Salário médio por departamento:")
    df.groupBy("departamento") \
      .agg(avg("salario").alias("salario_medio")) \
      .orderBy("salario_medio", ascending=False) \
      .show()
    
    # Contagem por cidade
    print("\n2. Número de funcionários por cidade:")
    df.groupBy("cidade") \
      .agg(count("*").alias("total_funcionarios")) \
      .orderBy("total_funcionarios", ascending=False) \
      .show()
    
    # Funcionários com salário acima da média
    print("\n3. Funcionários com salário acima de 5000:")
    df.filter(col("salario") > 5000) \
      .select("nome", "departamento", "salario", "cidade") \
      .orderBy("salario", ascending=False) \
      .show()

def save_analysis_results(spark, df):
    """Salva resultados da análise no MinIO"""
    
    # Análise por departamento
    dept_analysis = df.groupBy("departamento") \
                     .agg(avg("salario").alias("salario_medio"),
                          count("*").alias("total_funcionarios"))
    
    # Salvar análise no MinIO
    dept_analysis.write \
        .mode("overwrite") \
        .option("header", "true") \
        .csv("s3a://dados-empresa/analises/por_departamento/")
    
    print("✅ Resultados da análise salvos no MinIO!")

def main():
    """Função principal"""
    
    print("🚀 Iniciando integração Spark + MinIO...")
    
    # Criar sessão Spark
    spark = create_spark_session()
    
    try:
        # Criar e salvar dados de exemplo
        df = create_sample_data(spark)
        
        # Ler dados do MinIO
        df_read = read_from_minio(spark)
        
        # Realizar análises
        analyze_data(df_read)
        
        # Salvar resultados
        save_analysis_results(spark, df_read)
        
        print("\n✅ Processo concluído com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro durante a execução: {str(e)}")
    
    finally:
        # Fechar sessão Spark
        spark.stop()
        print("🔚 Sessão Spark encerrada.")

if __name__ == "__main__":
    main()
