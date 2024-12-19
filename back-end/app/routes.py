#Εδω θα ορίζουμε όλα τα endpoints

from flask import jsonify, request
from flask_restful import Resource
from app import api 
from app.services import adding, get_user_info, healthcheck, reset_stations, reset_passes, add_passes, toll_station_passes, pass_analysis, passes_cost, charges_by
import traceback

# Endpoint για Login
class Login(Resource):
    def post(self):
        try:
            # Εξασφαλίζουμε ότι η αίτηση είναι σε μορφή JSON
            if not request.is_json:
                return {'message': 'Request must be JSON'}, 400

            # Λήψη δεδομένων από τη φόρμα
            posted_data = request.get_json(force=True, silent=True)
            
            # Έλεγχος για ύπαρξη username και password
            if not posted_data or 'username' not in posted_data or 'password' not in posted_data:
                return {'message': 'Username and password are required'}, 400

            username = posted_data['username']
            password = posted_data['password']

            # Παράδειγμα αποθήκευσης χρηστών (για χρήση με βάση δεδομένων)
            users_db = {
                "testuser": {"password": "testpassword", "token": "FOO"}  # Παράδειγμα χρήστη
            }
            
            # Έλεγχος αν ο χρήστης υπάρχει και αν ο κωδικός είναι σωστός
            if username in users_db and users_db[username]["password"] == password:
                # Επιστροφή του token σε περίπτωση επιτυχούς αυθεντικοποίησης
                return jsonify({"token": users_db[username]["token"]}), 200
            else:
                return {'message': 'Invalid credentials'}, 401

        except Exception as e:
            print("Full error traceback:")
            traceback.print_exc()
            
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Endpoint για Logout
class Logout(Resource):
    def post(self):
        try:
            # Λήψη του token από τον custom header X-OBSERVATORY-AUTH
            token = request.headers.get('X-OBSERVATORY-AUTH')
            
            if token is None:
                return {'message': 'Token is required'}, 400

            # Συνήθως, εδώ θα πρέπει να γίνει η λήψη του token και η διαγραφή του ή ανανέωση
            return '', 200

        except Exception as e:
            print("Full error traceback:")
            traceback.print_exc()
            
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Endpoint για healthcheck
class Healthcheck(Resource):
    def get(self):
        try:
            # Εκτέλεση της συνάρτησης healthcheck (απαιτεί την υλοποίηση της)
            status = healthcheck()
            
            if status['status'] == 'OK':
                return jsonify(status), 200
            else:
                return jsonify(status), 204  # No content since the status is not 'OK'
        except Exception as e:
            print("Full error traceback:")
            traceback.print_exc()
            
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Endpoint για επαναφορά των σταθμών διοδίων
class ResetStations(Resource):
    def post(self):
        try:
            # Επαναφορά σταθμών
            status = reset_stations()

            if status['status'] == 'OK':
                return jsonify(status), 200
            else:
                return jsonify(status), 400
        except Exception as e:
            print("Full error traceback:")
            traceback.print_exc()
            
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Endpoint για επαναφορά διελεύσεων
class ResetPasses(Resource):
    def post(self):
        try:
            # Επαναφορά διελεύσεων
            status = reset_passes()

            if status['status'] == 'OK':
                return jsonify(status), 200
            else:
                return jsonify(status), 400
        except Exception as e:
            print("Full error traceback:")
            traceback.print_exc()
            
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Endpoint για προσθήκη διελεύσεων
class AddPasses(Resource):
    def post(self):
        try:
            # Ανάγνωση αρχείου CSV και επεξεργασία διελεύσεων
            status = add_passes()

            if status['status'] == 'OK':
                return jsonify(status), 200
            else:
                return jsonify(status), 400
        except Exception as e:
            print("Full error traceback:")
            traceback.print_exc()
            
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Διαχείριση διελεύσεων για συγκεκριμένο σταθμό
class TollStationPasses(Resource):
    def get(self, tollStationID, date_from, date_to):
        try:
            # Κλήση της συνάρτησης για να πάρουμε τις διελεύσεις από το σταθμό
            result = toll_station_passes(tollStationID, date_from, date_to)
            
            # Αν δεν υπάρχουν διελεύσεις, επιστρέφουμε No content
            if not result:
                return '', 204
            
            return jsonify(result), 200
        except Exception as e:
            print("Full error traceback:")
            traceback.print_exc()
            
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Ανάλυση διελεύσεων μεταξύ operators
class PassAnalysis(Resource):
    def get(self, stationOpID, tagOpID, date_from, date_to):
        try:
            # Κλήση της συνάρτησης για την ανάλυση διελεύσεων
            result = pass_analysis(stationOpID, tagOpID, date_from, date_to)
            
            # Αν δεν υπάρχουν αποτελέσματα, επιστρέφουμε No content
            if not result:
                return '', 204
            
            return jsonify(result), 200
        except Exception as e:
            print("Full error traceback:")
            traceback.print_exc()
            
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Κόστος διελεύσεων για συγκεκριμένο operator
class PassesCost(Resource):
    def get(self, tollOpID, tagOpID, date_from, date_to):
        try:
            # Κλήση της συνάρτησης για το κόστος των διελεύσεων
            result = passes_cost(tollOpID, tagOpID, date_from, date_to)
            
            # Αν δεν υπάρχουν αποτελέσματα, επιστρέφουμε No content
            if not result:
                return '', 204
            
            return jsonify(result), 200
        except Exception as e:
            print("Full error traceback:")
            traceback.print_exc()
            
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Χρεώσεις από άλλους λειτουργούς για συγκεκριμένο operator
class ChargesBy(Resource):
    def get(self, tollOpID, date_from, date_to):
        try:
            # Κλήση της συνάρτησης για τις χρεώσεις από άλλους λειτουργούς
            result = charges_by(tollOpID, date_from, date_to)
            
            # Αν δεν υπάρχουν αποτελέσματα, επιστρέφουμε No content
            if not result:
                return '', 204
            
            return jsonify(result), 200
        except Exception as e:
            print("Full error traceback:")
            traceback.print_exc()
            
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Προσθήκη των νέων endpoints στην εφαρμογή Flask
api.add_resource(Login, "/api/login")
api.add_resource(Logout, "/api/logout")
api.add_resource(Healthcheck, "/api/admin/healthcheck")
api.add_resource(ResetStations, "/api/admin/resetstations")
api.add_resource(ResetPasses, "/api/admin/resetpasses")
api.add_resource(AddPasses, "/api/admin/addpasses")
api.add_resource(TollStationPasses, "/api/tollStationPasses/<string:tollStationID>/<string:date_from>/<string:date_to>")
api.add_resource(PassAnalysis, "/api/passAnalysis/<string:stationOpID>/<string:tagOpID>/<string:date_from>/<string:date_to>")
api.add_resource(PassesCost, "/api/passesCost/<string:tollOpID>/<string:tagOpID>/<string:date_from>/<string:date_to>")
api.add_resource(ChargesBy, "/api/chargesBy/<string:tollOpID>/<string:date_from>/<string:date_to>")
