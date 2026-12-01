# Airflow + project dependencies. CPU PyTorch by default; docker-compose.gpu.yml switches to CUDA.
FROM apache/airflow:3.1.8-python3.12

# Model cache dir must belong to the airflow user, otherwise the named volume mounted
# here is root-owned and Hugging Face cannot create its download lock files.
USER root
RUN mkdir -p /opt/airflow/hf-cache && chown -R airflow:0 /opt/airflow/hf-cache

USER airflow
ARG TORCH_INDEX=https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir torch==2.6.0 --index-url ${TORCH_INDEX} \
 && pip install --no-cache-dir "transformers==4.57.1" python-dotenv "pandas>=2.1,<3" "psycopg2-binary>=2.9,<3"
