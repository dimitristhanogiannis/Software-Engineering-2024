from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Api
from config import Config
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
app.config.from_object(Config)
api = Api(app)
db = SQLAlchemy(app)

# Enable SQL query logging
app.config['SQLALCHEMY_ECHO'] = True


# Import routes and models AFTER creating db
from app import routes, models