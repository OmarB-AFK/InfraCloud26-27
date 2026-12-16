# Flask deployment

## Installatie met venv
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python flask_app.py              # poort 5050
    python FLASK_login_signup.py     # poort 5556, in een tweede terminal (venv activeren)

## Installatie met Docker
    sudo docker build -f Dockerfile.app -t flask-app-image .
    sudo docker build -f Dockerfile.login -t flask-login-image .
    sudo docker run -d --name flask-app -p 5050:5050 flask-app-image
    sudo docker run -d --name flask-app-login -p 5556:5556 flask-login-image
