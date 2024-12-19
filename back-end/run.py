from app import app  # Import your Flask app instance

if __name__=="__main__":
  app.run(debug=True, host="0.0.0.0", port=9115)  # Path to your SSL certificate and key)