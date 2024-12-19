#Εδω θα υλοποιήσουμε όλες τις συναρτήσεις που χρειάζονται τα endpoints για να λειτουργήσουν
from app import db
from app.models import User
import traceback

# Ορισμός των service functions


def adding(x, y):
    r = x+y
    return r

def get_user_info(username):
    try:
        # Verify the input
        if not username:
            raise ValueError("Username cannot be empty or None")
        
        # Directly query and return the first user matching the username
        user = User.query.filter_by(username=username).first()
        
        # If no user found, return None (which will be handled in the route)
        return user
    except Exception as e:
        # Log the full error for debugging
        print(f"Error in get_user_info: {str(e)}")
        print("Full traceback:")
        traceback.print_exc()
        
        # Re-raise the exception to be caught by the caller
        raise

def login_service(posted_data):
    try:
        # Extract username and password
        username = posted_data.get('username')
        password = posted_data.get('password')

        # Validate input parameters
        if not username or not password:
            return {'message': 'Username and password are required'}, 400

        # Mock database call
        users_db = {
            "testuser": {"password": "testpassword", "token": "FOO"}  
        }
        
        # Authentication check
        if username in users_db and users_db[username]["password"] == password:
            token = users_db[username]["token"]
            return {"token": token}, 200
            
        else:
            return {'message': 'Invalid credentials'}, 401  # Not authorized
    except Exception as e:
        traceback.print_exc()
        return {
            'message': 'An error occurred',
            'error': str(e),
            'detailed_error': traceback.format_exc()
        }, 500  # Internal server error


def logout_service(token):
    try:
        if not token:  # Έλεγχος αν λείπει το token
            return {"message": "Missing token"}, 401

        # Mock λειτουργία αποσύνδεσης
        # Εδώ θα μπορούσε να γίνει αποσύνδεση, π.χ. αφαίρεση από ενεργά sessions
        return {}, 200  # Επιτυχία, επιστροφή κενής απάντησης
    except Exception as e:
        traceback.print_exc()
        return {
            "message": "An error occurred",
            "error": str(e),
            "detailed_error": traceback.format_exc(),
        }, 500
