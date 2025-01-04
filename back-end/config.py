import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config(object):
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'

    #SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:@localhost:3306/soft_eng_tolls'

    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://avnadmin:AVNS_OJ4RJ24YF3BvqX6-ZxR@mysql-22581c37-softeng2426.g.aivencloud.com:11653/soft_eng_tolls'

    SQLALCHEMY_ENGINE_OPTIONS = {
        "connect_args": {
            "ssl_ca": "ca.pem"  # Path to your SSL certificate (absolute path)
        }
    }

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = True  # This will print out SQL queries for debugging

    PREFERRED_URL_SCHEME = 'https'

    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True

    # ... other configuration settings (if needed) ...