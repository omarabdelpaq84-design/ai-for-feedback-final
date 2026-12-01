FROM python:3.12-slim
RUN pip install --no-cache-dir streamlit==1.67.0 altair==6.3.0 "pandas>=2.2,<3" psycopg2-binary==2.9.13 python-dotenv==1.2.4
WORKDIR /app
