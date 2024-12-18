#Εδω θα ορίζουμε όλα τα endpoints

from flask import jsonify, request
from flask_restful import Resource
from app import api 
#from app.services import get_toll_station_passes, get_pass_analysis, get_passes_cost, get_charges_by  Εισαγωγή των service functions
from app.services import  adding, get_user_info
import traceback

# Ορισμός των API endpoints

class add(Resource):
    def post(self):
        postedData = request.get_json()
        x = postedData["x"]
        y = postedData["y"]
        r = adding(x, y)
        rMap = {
            "Sum": r,
            "Status Code": 200
        }
        return jsonify(rMap)

class GetUserEmail(Resource):
    def post(self):
        try:
            # Ensure you're getting JSON data
            if not request.is_json:
                return {'message': 'Request must be JSON'}, 400

            # Get JSON data safely
            posted_data = request.get_json(force=True, silent=True)
            
            # Validate input
            if not posted_data or 'username' not in posted_data:
                return {'message': 'Username is required'}, 400

            username = posted_data['username']
            
            # Get user info
            user = get_user_info(username)
            
            # Check if user exists
            if user is None:
                return {'message': 'User not found'}, 404
            
            # Return user info as a dictionary
            return {
                'username': user.username,
                'email': user.email
            }, 200
        
        except Exception as e:
            # Log the full traceback for debugging
            print("Full error traceback:")
            traceback.print_exc()
            
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500
        
       

api.add_resource(add, "/add")
api.add_resource(GetUserEmail, '/get_email')