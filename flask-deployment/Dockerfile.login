
cat > Dockerfile.app <<'EOF'


FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5051
CMD ["python", "FLASK_login_signup.py"]
