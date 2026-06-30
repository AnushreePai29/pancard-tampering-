from flask import Flask
import os


app = Flask(__name__)
app.config["ENV"] = os.getenv("FLASK_ENV", "production")

if app.config["ENV"] == "testing":
    app.config.from_object("config.TestingConfig")
elif app.config["ENV"] == "development":
    app.config.from_object("config.DevelopmentConfig")
else:
    app.config.from_object("config.ProductionConfig")

from app import views