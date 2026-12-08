# create one shared SQLAlchemy object that is used throughout the entire project

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()