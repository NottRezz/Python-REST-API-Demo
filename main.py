# Import the tools we need from Flask and Flask-SQLAlchemy
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
import os

# Create the main Flask application object
app = Flask(__name__)

# ---------------------------------------------------
# DATABASE SETUP
# ---------------------------------------------------

# Get the absolute path of the folder this Python file is in
# Example: if this file is in C:/Projects/TravelAPI/app.py,
# basedir will become C:/Projects/TravelAPI
basedir = os.path.abspath(os.path.dirname(__file__))

# Configure the SQLite database location
# This builds a path like:
# sqlite:///C:/Projects/TravelAPI/instance/Travel.db
#
# Flask-SQLAlchemy uses this URI to know where the database file lives.
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'instance/Travel.db')

# Create the SQLAlchemy database object and connect it to the Flask app
db = SQLAlchemy(app)

# ---------------------------------------------------
# DATABASE MODEL
# ---------------------------------------------------

# This class represents a table in the database.
# The table will be called "destination" by default unless a custom
# __tablename__ is provided.
class Destination(db.Model):
    # Primary key column
    # Every destination will have a unique integer ID
    id = db.Column(db.Integer, primary_key=True)

    # Destination name column
    # Example values: "Paris", "Tokyo", "Banff"
    # nullable=False means this field is required
    destination = db.Column(db.String(100), nullable=False)

    # Country name column
    # Example values: "France", "Japan", "Canada"
    # nullable=False means this field is required
    country = db.Column(db.String(100), nullable=False)

    # Rating column
    # Stores a number with decimals, such as 4.5
    # nullable=False means this field is required
    rating = db.Column(db.Float, nullable=False)

    # Helper method to convert a Destination object into a normal Python dictionary
    # This is useful because jsonify() can easily convert dictionaries into JSON responses
    def to_dict(self):
        return {
            'id': self.id,
            'destination': self.destination,
            'country': self.country,
            'rating': self.rating
        }

# ---------------------------------------------------
# CREATE DATABASE TABLES
# ---------------------------------------------------

# app.app_context() gives Flask the application context it needs
# so database operations can run properly outside of a request.
#
# db.create_all() will create the database file and tables if they do not already exist.
# It will NOT delete existing data.
with app.app_context():
    db.create_all()

# ---------------------------------------------------
# ROUTES
# ---------------------------------------------------

# Home route
# When the user visits "/", they get a simple welcome message in JSON format
@app.route('/')
def home():
    return jsonify({'message': 'Welcome to the Travel API!'})

# ---------------------------------------------------
# GET ALL DESTINATIONS
# ---------------------------------------------------

# This route handles GET requests to /destinations
# It returns every destination in the database
@app.route('/destinations', methods=['GET'])
def get_destinations():
    # Query all rows from the Destination table
    destinations = Destination.query.all()

    # Convert each Destination object into a dictionary,
    # then return the full list as JSON
    return jsonify([destination.to_dict() for destination in destinations])

# ---------------------------------------------------
# GET ONE DESTINATION BY ID
# ---------------------------------------------------

# This route handles GET requests like /destinations/1
# Flask automatically converts the URL part into an integer
# and passes it into the function as destination_id
@app.route("/destinations/<int:destination_id>", methods=['GET'])
def get_destination(destination_id):
    # Look up the destination by its primary key
    destination = Destination.query.get(destination_id)

    # If the destination exists, return it as JSON
    if destination:
        return jsonify(destination.to_dict())
    else:
        # If no matching destination is found, return a 404 error
        return jsonify({'message': 'Destination not found'}), 404

# ---------------------------------------------------
# ADD A NEW DESTINATION
# ---------------------------------------------------

# This route handles POST requests to /destinations
# It expects JSON data in the request body
@app.route('/destinations', methods=['POST'])
def add_destination():
    # Get the incoming JSON data from the request body
    data = request.get_json()

    # Create a new Destination object using the submitted JSON values
    # Required JSON example:
    # {
    #   "destination": "Rome",
    #   "country": "Italy",
    #   "rating": 4.7
    # }
    new_destination = Destination(
        destination=data['destination'],
        country=data['country'],
        rating=data['rating']
    )

    # Add the new object to the database session
    db.session.add(new_destination)

    # Save the changes permanently to the database
    db.session.commit()

    # Return the newly created destination as JSON
    # 201 means "Created"
    return jsonify(new_destination.to_dict()), 201

# ---------------------------------------------------
# UPDATE AN EXISTING DESTINATION
# ---------------------------------------------------

# This route handles PUT requests to /destinations/<id>
# It updates an existing destination if it exists
@app.route('/destinations/<int:destination_id>', methods=['PUT'])
def update_destination(destination_id):
    # Get the JSON data sent in the request body
    data = request.get_json()

    # Find the destination by ID
    destination = Destination.query.get(destination_id)

    if destination:
        # Update each field only if a new value was provided
        # If a field is missing in the request, keep the old value
        destination.destination = data.get('destination', destination.destination)
        destination.country = data.get('country', destination.country)
        destination.rating = data.get('rating', destination.rating)

        # Save the updated values to the database
        db.session.commit()

        # Return the updated destination as JSON
        return jsonify(destination.to_dict())
    else:
        # If the destination doesn't exist, return a 404 error
        return jsonify({'message': 'Destination not found'}), 404

# ---------------------------------------------------
# DELETE A DESTINATION
# ---------------------------------------------------

# This route handles DELETE requests to /destinations/<id>
# It removes a destination from the database if it exists
@app.route('/destinations/<int:destination_id>', methods=['DELETE'])
def delete_destniation(destination_id):
    # Find the destination by ID
    destination = Destination.query.get(destination_id)

    if destination:
        # Mark the object for deletion
        db.session.delete(destination)

        # Commit the deletion to the database
        db.session.commit()

        # Return a success message
        return jsonify({"message": "destination was deleted!"})
    else:
        # If no destination was found, return a 404 error
        return jsonify({'message': 'Destination not found'}), 404

# ---------------------------------------------------
# RUN THE APP
# ---------------------------------------------------

# This ensures the Flask development server only runs
# when this file is executed directly, not when imported elsewhere
if __name__ == '__main__':
    # debug=True enables auto-reload and helpful error messages during development
    app.run(debug=True)