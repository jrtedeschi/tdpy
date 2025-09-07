#!/usr/bin/env python3
"""
Módulo helper para criar sessões Spark configuradas para MinIO
Facilita a configuração e uso do Spark com MinIO
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import *
import os
from typing import Optional, Dict, Any


class SparkMinIOHelper:
    """
    Classe helper para configurar e gerenciar sessões Spark com MinIO
    """
    
    def __init__(self, 
                 minio_endpoint: str = "http://minio:9000",
                 minio_access_key: str = "minioadmin", 
                 minio_secret_key: str = "minioadmin123",
                 app_name: str = "Spark-MinIO-App"):
        """
        Inicializa o helper com configurações do MinIO
        
        Args:
            minio_endpoint: Endpoint do MinIO (default: http://minio:9000)
            minio_access_key: Chave de acesso do MinIO
            minio_secret_key: Chave secreta do MinIO
            app_name: Nome da aplicação Spark
        """
        self.minio_endpoint = minio_endpoint
        self.minio_access_key = minio_access_key
        self.minio_secret_key = minio_secret_key
        self.app_name = app_name
        self.spark = None
    
    def create_session(self, 
                      master: str = "spark://spark-master:7077",
                      additional_configs: Optional[Dict[str, Any]] = None,
                      enable_iceberg: bool = True) -> SparkSession:
        """
        Cria uma sessão Spark configurada para MinIO e Iceberg
        
        Args:
            master: URL do Spark Master
            additional_configs: Configurações adicionais do Spark
            enable_iceberg: Se deve habilitar suporte ao Iceberg
            
        Returns:
            SparkSession configurada
        """
        # Configurações base para MinIO
        configs = {
            "spark.jars.packages": "org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.262",
            "spark.hadoop.fs.s3a.endpoint": self.minio_endpoint,
            "spark.hadoop.fs.s3a.access.key": self.minio_access_key,
            "spark.hadoop.fs.s3a.secret.key": self.minio_secret_key,
            "spark.hadoop.fs.s3a.path.style.access": "true",
            "spark.hadoop.fs.s3a.impl": "org.apache.hadoop.fs.s3a.S3AFileSystem",
            "spark.hadoop.fs.s3a.connection.ssl.enabled": "false",
            "spark.hadoop.fs.s3a.connection.timeout": "10000",
            "spark.hadoop.fs.s3a.connection.establish.timeout": "5000",
            "spark.hadoop.fs.s3a.attempts.maximum": "3",
            "spark.hadoop.fs.s3a.retry.interval": "1000",
            "spark.hadoop.fs.s3a.multipart.size": "104857600",
            "spark.hadoop.fs.s3a.fast.upload": "true",
            "spark.hadoop.fs.s3a.block.size": "134217728"
        }
        
        # Adicionar configurações do Iceberg se habilitado
        if enable_iceberg:
            iceberg_configs = {
                "spark.jars.packages": configs["spark.jars.packages"] + ",org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.9.2",
                "spark.sql.extensions": "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions",
                "spark.sql.catalog.spark_catalog": "org.apache.iceberg.spark.SparkSessionCatalog",
                "spark.sql.catalog.spark_catalog.type": "hive",
                "spark.sql.catalog.spark_catalog.warehouse": "s3a://warehouse/",
                "spark.sql.catalog.local": "org.apache.iceberg.spark.SparkCatalog",
                "spark.sql.catalog.local.type": "hadoop",
                "spark.sql.catalog.local.warehouse": "s3a://warehouse/",
                "spark.sql.catalog.local.io-impl": "org.apache.iceberg.aws.s3.S3FileIO",
                "spark.sql.catalog.local.s3.endpoint": self.minio_endpoint,
                "spark.sql.catalog.local.s3.access-key-id": self.minio_access_key,
                "spark.sql.catalog.local.s3.secret-access-key": self.minio_secret_key,
                "spark.sql.catalog.local.s3.path-style-access": "true",
                "spark.sql.defaultCatalog": "local",
                "spark.sql.adaptive.enabled": "true",
                "spark.sql.adaptive.coalescePartitions.enabled": "true",
                "spark.sql.adaptive.skewJoin.enabled": "true"
            }
            configs.update(iceberg_configs)
        
        # Adicionar configurações extras se fornecidas
        if additional_configs:
            configs.update(additional_configs)
        
        # Criar builder
        builder = SparkSession.builder \
            .appName(self.app_name) \
            .master(master)
        
        # Aplicar configurações
        for key, value in configs.items():
            builder = builder.config(key, value)
        
        # Criar sessão
        self.spark = builder.getOrCreate()
        
        print(f"✅ Sessão Spark '{self.app_name}' criada com sucesso!")
        print(f"📊 MinIO Endpoint: {self.minio_endpoint}")
        print(f"🔗 Spark Master: {master}")
        
        return self.spark
    
    def get_session(self) -> SparkSession:
        """
        Retorna a sessão Spark atual
        
        Returns:
            SparkSession atual
        """
        if self.spark is None:
            raise ValueError("Sessão Spark não foi criada. Execute create_session() primeiro.")
        return self.spark
    
    def read_csv_from_minio(self, 
                           bucket: str, 
                           path: str, 
                           header: bool = True,
                           infer_schema: bool = True) -> 'DataFrame':
        """
        Lê arquivo CSV do MinIO
        
        Args:
            bucket: Nome do bucket
            path: Caminho do arquivo no bucket
            header: Se o arquivo tem cabeçalho
            infer_schema: Se deve inferir o schema automaticamente
            
        Returns:
            DataFrame do Spark
        """
        if self.spark is None:
            raise ValueError("Sessão Spark não foi criada. Execute create_session() primeiro.")
        
        s3_path = f"s3a://{bucket}/{path}"
        print(f"📖 Lendo CSV de: {s3_path}")
        
        return self.spark.read \
            .option("header", str(header).lower()) \
            .option("inferSchema", str(infer_schema).lower()) \
            .csv(s3_path)
    
    def write_csv_to_minio(self, 
                          df: 'DataFrame', 
                          bucket: str, 
                          path: str, 
                          mode: str = "overwrite",
                          header: bool = True) -> None:
        """
        Escreve DataFrame como CSV no MinIO
        
        Args:
            df: DataFrame para escrever
            bucket: Nome do bucket
            path: Caminho de destino no bucket
            mode: Modo de escrita (overwrite, append, ignore, error)
            header: Se deve incluir cabeçalho
        """
        if self.spark is None:
            raise ValueError("Sessão Spark não foi criada. Execute create_session() primeiro.")
        
        s3_path = f"s3a://{bucket}/{path}"
        print(f"💾 Escrevendo CSV em: {s3_path}")
        
        df.write \
            .mode(mode) \
            .option("header", str(header).lower()) \
            .csv(s3_path)
        
        print(f"✅ Dados salvos com sucesso em {s3_path}")
    
    def read_parquet_from_minio(self, bucket: str, path: str) -> 'DataFrame':
        """
        Lê arquivo Parquet do MinIO
        
        Args:
            bucket: Nome do bucket
            path: Caminho do arquivo no bucket
            
        Returns:
            DataFrame do Spark
        """
        if self.spark is None:
            raise ValueError("Sessão Spark não foi criada. Execute create_session() primeiro.")
        
        s3_path = f"s3a://{bucket}/{path}"
        print(f"📖 Lendo Parquet de: {s3_path}")
        
        return self.spark.read.parquet(s3_path)
    
    def write_parquet_to_minio(self, 
                              df: 'DataFrame', 
                              bucket: str, 
                              path: str, 
                              mode: str = "overwrite") -> None:
        """
        Escreve DataFrame como Parquet no MinIO
        
        Args:
            df: DataFrame para escrever
            bucket: Nome do bucket
            path: Caminho de destino no bucket
            mode: Modo de escrita
        """
        if self.spark is None:
            raise ValueError("Sessão Spark não foi criada. Execute create_session() primeiro.")
        
        s3_path = f"s3a://{bucket}/{path}"
        print(f"💾 Escrevendo Parquet em: {s3_path}")
        
        df.write \
            .mode(mode) \
            .parquet(s3_path)
        
        print(f"✅ Dados salvos com sucesso em {s3_path}")
    
    def list_bucket_contents(self, bucket: str, prefix: str = "") -> list:
        """
        Lista conteúdo de um bucket no MinIO
        
        Args:
            bucket: Nome do bucket
            prefix: Prefixo para filtrar objetos
            
        Returns:
            Lista de objetos no bucket
        """
        if self.spark is None:
            raise ValueError("Sessão Spark não foi criada. Execute create_session() primeiro.")
        
        s3_path = f"s3a://{bucket}/{prefix}"
        print(f"📋 Listando conteúdo de: {s3_path}")
        
        try:
            # Usar Hadoop FileSystem para listar
            hadoop_conf = self.spark.sparkContext._jsc.hadoopConfiguration()
            hadoop_conf.set("fs.s3a.endpoint", self.minio_endpoint)
            hadoop_conf.set("fs.s3a.access.key", self.minio_access_key)
            hadoop_conf.set("fs.s3a.secret.key", self.minio_secret_key)
            hadoop_conf.set("fs.s3a.path.style.access", "true")
            hadoop_conf.set("fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
            
            fs = self.spark.sparkContext._jvm.org.apache.hadoop.fs.FileSystem.get(
                self.spark.sparkContext._jvm.org.apache.hadoop.fs.URI(s3_path), 
                hadoop_conf
            )
            
            status = fs.listStatus(self.spark.sparkContext._jvm.org.apache.hadoop.fs.Path(s3_path))
            files = [str(s.getPath().getName()) for s in status]
            
            print(f"📁 Encontrados {len(files)} objetos")
            return files
            
        except Exception as e:
            print(f"❌ Erro ao listar bucket: {str(e)}")
            return []
    
    def stop_session(self) -> None:
        """
        Para a sessão Spark
        """
        if self.spark:
            self.spark.stop()
            self.spark = None
            print("🔚 Sessão Spark encerrada.")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop_session()
    
    # Métodos específicos para Iceberg
    def create_iceberg_table(self, 
                           table_name: str, 
                           df: 'DataFrame', 
                           partition_by: Optional[str] = None) -> None:
        """
        Cria uma tabela Iceberg a partir de um DataFrame
        
        Args:
            table_name: Nome da tabela (formato: catalog.database.table)
            df: DataFrame para criar a tabela
            partition_by: Coluna para particionamento
        """
        if self.spark is None:
            raise ValueError("Sessão Spark não foi criada. Execute create_session() primeiro.")
        
        print(f"🏗️ Criando tabela Iceberg: {table_name}")
        
        writer = df.writeTo(table_name)
        if partition_by:
            writer = writer.partitionedBy(partition_by)
        
        writer.create()
        print(f"✅ Tabela Iceberg '{table_name}' criada com sucesso!")
    
    def append_to_iceberg_table(self, 
                               table_name: str, 
                               df: 'DataFrame') -> None:
        """
        Adiciona dados a uma tabela Iceberg existente
        
        Args:
            table_name: Nome da tabela
            df: DataFrame com os dados
        """
        if self.spark is None:
            raise ValueError("Sessão Spark não foi criada. Execute create_session() primeiro.")
        
        print(f"📝 Adicionando dados à tabela Iceberg: {table_name}")
        df.writeTo(table_name).append()
        print(f"✅ Dados adicionados à tabela '{table_name}'!")
    
    def read_iceberg_table(self, table_name: str) -> 'DataFrame':
        """
        Lê dados de uma tabela Iceberg
        
        Args:
            table_name: Nome da tabela
            
        Returns:
            DataFrame do Spark
        """
        if self.spark is None:
            raise ValueError("Sessão Spark não foi criada. Execute create_session() primeiro.")
        
        print(f"📖 Lendo tabela Iceberg: {table_name}")
        return self.spark.table(table_name)
    
    def list_iceberg_tables(self, catalog_name: str = "local", database_name: str = "default") -> list:
        """
        Lista tabelas Iceberg em um catálogo/database
        
        Args:
            catalog_name: Nome do catálogo
            database_name: Nome do database
            
        Returns:
            Lista de tabelas
        """
        if self.spark is None:
            raise ValueError("Sessão Spark não foi criada. Execute create_session() primeiro.")
        
        try:
            tables = self.spark.sql(f"SHOW TABLES IN {catalog_name}.{database_name}").collect()
            table_names = [row.tableName for row in tables]
            print(f"📋 Tabelas encontradas em {catalog_name}.{database_name}: {len(table_names)}")
            return table_names
        except Exception as e:
            print(f"❌ Erro ao listar tabelas: {str(e)}")
            return []
    
    def describe_iceberg_table(self, table_name: str) -> None:
        """
        Descreve a estrutura de uma tabela Iceberg
        
        Args:
            table_name: Nome da tabela
        """
        if self.spark is None:
            raise ValueError("Sessão Spark não foi criada. Execute create_session() primeiro.")
        
        print(f"📊 Estrutura da tabela Iceberg: {table_name}")
        self.spark.sql(f"DESCRIBE TABLE {table_name}").show(truncate=False)
    
    def optimize_iceberg_table(self, table_name: str) -> None:
        """
        Otimiza uma tabela Iceberg (compacta arquivos)
        
        Args:
            table_name: Nome da tabela
        """
        if self.spark is None:
            raise ValueError("Sessão Spark não foi criada. Execute create_session() primeiro.")
        
        print(f"⚡ Otimizando tabela Iceberg: {table_name}")
        self.spark.sql(f"CALL local.system.rewrite_data_files('{table_name}')")
        print(f"✅ Tabela '{table_name}' otimizada!")


# Funções de conveniência para uso rápido
def create_spark_minio_session(app_name: str = "Spark-MinIO-App", 
                              minio_endpoint: str = "http://minio:9000",
                              minio_access_key: str = "admin",
                              minio_secret_key: str = "password",
                              enable_iceberg: bool = True) -> SparkMinIOHelper:
    """
    Função de conveniência para criar um helper Spark-MinIO
    
    Args:
        app_name: Nome da aplicação
        minio_endpoint: Endpoint do MinIO
        minio_access_key: Chave de acesso
        minio_secret_key: Chave secreta
        enable_iceberg: Se deve habilitar suporte ao Iceberg
        
    Returns:
        SparkMinIOHelper configurado
    """
    helper = SparkMinIOHelper(
        minio_endpoint=minio_endpoint,
        minio_access_key=minio_access_key,
        minio_secret_key=minio_secret_key,
        app_name=app_name
    )
    helper.create_session(enable_iceberg=enable_iceberg)
    return helper


def quick_read_csv(bucket: str, path: str, app_name: str = "Quick-Read") -> 'DataFrame':
    """
    Função rápida para ler CSV do MinIO
    
    Args:
        bucket: Nome do bucket
        path: Caminho do arquivo
        app_name: Nome da aplicação
        
    Returns:
        DataFrame do Spark
    """
    with create_spark_minio_session(app_name) as helper:
        return helper.read_csv_from_minio(bucket, path)


def quick_write_csv(df: 'DataFrame', bucket: str, path: str, app_name: str = "Quick-Write") -> None:
    """
    Função rápida para escrever CSV no MinIO
    
    Args:
        df: DataFrame para escrever
        bucket: Nome do bucket
        path: Caminho de destino
        app_name: Nome da aplicação
    """
    with create_spark_minio_session(app_name) as helper:
        helper.write_csv_to_minio(df, bucket, path)


# Exemplo de uso
if __name__ == "__main__":
    # Exemplo básico
    print("🚀 Exemplo de uso do SparkMinIOHelper")
    
    # Criar helper
    helper = SparkMinIOHelper(app_name="Exemplo-MinIO")
    
    try:
        # Criar sessão
        spark = helper.create_session()
        
        # Criar dados de exemplo
        from pyspark.sql import Row
        data = [Row(nome="João", idade=30, cidade="São Paulo"),
                Row(nome="Maria", idade=25, cidade="Rio de Janeiro")]
        df = spark.createDataFrame(data)
        
        # Mostrar dados
        print("📊 Dados criados:")
        df.show()
        
        # Salvar no MinIO
        helper.write_csv_to_minio(df, "dados-empresa", "exemplo/pessoas.csv")
        
        # Ler de volta
        df_read = helper.read_csv_from_minio("dados-empresa", "exemplo/pessoas.csv")
        print("📖 Dados lidos do MinIO:")
        df_read.show()
        
    finally:
        # Encerrar sessão
        helper.stop_session()
