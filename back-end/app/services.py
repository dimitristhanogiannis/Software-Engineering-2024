#Εδω θα υλοποιήσουμε όλες τις συναρτήσεις που χρειάζονται τα endpoints για να λειτουργήσουν
from flask import jsonify, request
from app import db
from app.models import User
import traceback
import jwt
import datetime

# Secret key for encoding/decoding JWT tokens
SECRET_KEY = "your_secret_key_here"

def generate_token(user_id):
    """
    Generates a JWT token for the given user_id.
    """
    try:
        payload = {
            "user_id": user_id,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=24)  # Token expires in 24 hours
        }
        token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
        return token
    except Exception as e:
        traceback.print_exc()
        raise

def decode_token(token):
    """
    Decodes the JWT token and returns the user_id.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload["user_id"]
    except jwt.ExpiredSignatureError:
        return {"message": "Token has expired"}, 401
    except jwt.InvalidTokenError:
        return {"message": "Invalid token"}, 401
    


def login_service(posted_data):
    try:
        # Extract username and password
        username = posted_data.get('username')
        password = posted_data.get('password')

        # Validate input parameters
        if not username or not password:
            return {'message': 'Username and password are required'}, 400

        # Query user using SQLAlchemy model
        print(str(User.query.filter_by(username=username).statement))
        user = User.query.filter_by(username=username).first()

        if user and user.password == password:
            # Generate JWT token
            token = generate_token(user.user_id)
            return {"token": token}, 200
        else:
            return {'message': 'Invalid credentials'}, 401

    except Exception as e:
        traceback.print_exc()
        return {
            'message': 'An internal server error occurred',
            'error': str(e)
        }, 500


def logout_service(auth_header):
    try:
        if not auth_header:
            return {"message": "Missing authentication header"}, 401

        # Extract token from header
        token = auth_header.replace("Bearer ", "")
        decoded_data = decode_token(token)

        if isinstance(decoded_data, tuple):  # If decoding failed, it will return a tuple with an error message and code
            return decoded_data

        user_id = decoded_data  # If decoding is successful, decoded_data is the user_id

        # Query user to validate token matches an existing user
        user = User.query.get(user_id)
        if user:
            # (Optional) Invalidate the token here if needed

            # Successfully authenticated, no need to return anything
            return 
        else:
            return {"message": "Invalid token"}, 401

    except Exception as e:
        # Log the error
        traceback.print_exc()

        # Return 500 error
        return {
            "message": "An internal server error occurred",
            "error": str(e)
        }, 500


def healthcheck(connection_details=None):
    # Default connection details if none are provided
    connection_details = connection_details or {
        "host": "localhost",
        "user": "root",
        "password": "",
        "database": "soft_eng_tolls"
    }
    
    # Construct a readable connection string for debugging
    connection_string = f"mysql://{connection_details['user']}@{connection_details['host']}/{connection_details['database']}"

    try:
        # Establish a connection to the database
        connection = pymysql.connect(
            host=connection_details["host"],
            user=connection_details["user"],
            password=connection_details["password"],
            database=connection_details["database"],
        )

        try:
            with connection.cursor() as cursor:
                # Query to count the number of toll stations
                cursor.execute("SELECT COUNT(*) FROM toll;")
                n_stations = cursor.fetchone()[0]

                # Query to count the number of tags
                cursor.execute("SELECT COUNT(*) FROM tag;")
                n_tags = cursor.fetchone()[0]

                # Query to count the number of passes
                cursor.execute("SELECT COUNT(*) FROM pass;")
                n_passes = cursor.fetchone()[0]

            # If all queries succeed, return the success response
            return {
                "status": "OK",
                "dbconnection": connection_string,
                "n_stations": n_stations,
                "n_tags": n_tags,
                "n_passes": n_passes,
            }
        finally:
            connection.close()

    except Exception as e:
        # Log traceback for debugging
        traceback.print_exc()

        # Return failure response with just status and dbconnection
        return {
            "status": "failed",
            "dbconnection": connection_string
        }