#Εδω θα υλοποιήσουμε όλες τις συναρτήσεις που χρειάζονται τα endpoints για να λειτουργήσουν
from flask import jsonify, request
from app import db
from app.models import User, Toll, Tag, Pass
import traceback
import jwt
import datetime
from sqlalchemy.exc import SQLAlchemyError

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
    


def authenticate():
    """
    Authenticates requests using JWT tokens from the X-OBSERVATORY-AUTH header.
    Returns the authenticated user's ID on success, or an error response tuple on failure.
    """
    try:
        # Get token from the custom header
        token = request.headers.get("X-OBSERVATORY-AUTH")
        
        # Check if token exists
        if not token:
            return {"message": "X-OBSERVATORY-AUTH header is missing"}, 401
        
        # Verify and decode the token
        user_id = decode_token(token)
        
        # If decode_token returned an error response
        if isinstance(user_id, tuple):
            return user_id
        
        # Success case - return user info
        return {
            "user_id": user_id,
            "status": "authenticated"
        }

    except Exception as e:
        return {"message": f"Authentication error: {str(e)}"}, 500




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


def healthcheck_service():
    """
    This function performs the actual healthcheck logic, querying the database 
    to count the number of toll stations, tags, and passes.
    """
    try:
        n_stations = db.session.query(Toll).count()
        n_tags = db.session.query(Tag).count()
        n_passes = db.session.query(Pass).count()

        return {
            "status": "OK",
            "dbconnection": "mysql://root@localhost/soft_eng_tolls",
            "n_stations": n_stations,
            "n_tags": n_tags,
            "n_passes": n_passes
        }

    except SQLAlchemyError as e:
        return {
            "status": "failed",
            "dbconnection": "mysql://root@localhost/soft_eng_tolls",
            "error": f"Database error: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "failed",
            "dbconnection": "mysql://root@localhost/soft_eng_tolls",
            "error": f"Unexpected error: {str(e)}"
        }