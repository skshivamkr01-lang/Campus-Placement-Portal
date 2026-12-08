# Used to connect Flask-sequrity to db models

from flask_security import SQLAlchemyUserDatastore
from controllers.models import User, Role

from controllers.database import db

user_datastore = SQLAlchemyUserDatastore(db, User, Role)
# Used to tell flask security that these are my database connection and auth tables