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

# ... other service functions ...