#Εδω θα υλοποιήσουμε όλες τις συναρτήσεις που χρειάζονται τα endpoints για να λειτουργήσουν
from app import db
from app.models import User
import traceback
import mysql.connector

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

        # Database connection
        connection = mysql.connector.connect(
            host='localhost',  # Replace with your database host
            user='root',       # Replace with your database user
            password='',  # Replace with your database password
            database='soft_eng_tolls'
        )
        cursor = connection.cursor(dictionary=True)

        # Query to check credentials
        query = """
            SELECT u.user_id, u.username, u.pass 
            FROM users u
            WHERE u.username = %s
        """
        cursor.execute(query, (username,))
        user = cursor.fetchone()

        # Close the cursor and connection
        cursor.close()
        connection.close()

        if user and user['pass'] == password:
            # Generate a token or retrieve one from a secure storage
            token = f"USER-{user['user_id']}"  # Example token generation
            return {"token": token}, 200
        else:
            return {'message': 'Invalid credentials'}, 401

    except mysql.connector.Error as db_err:
        traceback.print_exc()
        return {
            'message': 'Database error occurred',
            'error': str(db_err)
        }, 500
    except Exception as e:
        traceback.print_exc()
        return {
            'message': 'An error occurred',
            'error': str(e),
            'detailed_error': traceback.format_exc()
        }, 500

def logout_service(token):
    try:
        if not token:  # Check if token is missing
            return {"message": "Missing token"}, 401

        # Connect to the database
        connection = mysql.connector.connect(
            host='localhost',  # Replace with your database host
            user='root',       # Replace with your database user
            password='',  # Replace with your database password
            database='soft_eng_tolls'
        )
        cursor = connection.cursor(dictionary=True)

        # Query to check if the token exists in the database (mock implementation, replace as needed)
        query = """
            SELECT user_id FROM users
            WHERE CONCAT('USER-', user_id) = %s
        """
        cursor.execute(query, (token,))
        user = cursor.fetchone()

        if user:
            # Simulate token invalidation (optional: add session management table or logic)
            # Example: Removing token from active sessions or marking as invalid
            # For this implementation, we simply return success
            cursor.close()
            connection.close()
            return {}, 200
        else:
            cursor.close()
            connection.close()
            return {"message": "Invalid token"}, 401

    except mysql.connector.Error as db_err:
        traceback.print_exc()
        return {
            'message': 'Database error occurred',
            'error': str(db_err)
        }, 500
    except Exception as e:
        traceback.print_exc()
        return {
            "message": "An error occurred",
            "error": str(e),
            "detailed_error": traceback.format_exc(),
        }, 500