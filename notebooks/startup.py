#!/usr/bin/env python3
"""
Arquivo de inicialização automática para Jupyter Notebook
Este arquivo é executado automaticamente quando o Jupyter inicia
"""

# Executar o setup do Spark-MinIO
exec(open('/home/jovyan/work/00_setup_spark_minio.py').read())
