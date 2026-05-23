# Basic Dockerfile for Python 3.14 alpine

FROM python:3.14-alpine

COPY . .

RUN pip install -r requirements.txt

CMD ["python", "-u", "main.py"]