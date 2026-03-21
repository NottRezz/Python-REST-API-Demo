from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# Resolve the project directory so the SQLite file path is always correct.
basedir = os.path.abspath(os.path.dirname(__file__))

# Point SQLAlchemy to instance/Travel.db.
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'instance/Travel.db')

db = SQLAlchemy(app)

class Destination(db.Model):
    # Primary key for each destination record.
    id = db.Column(db.Integer, primary_key=True)

    # Required destination name, e.g. Paris.
    destination = db.Column(db.String(100), nullable=False)

    # Required country name, e.g. France.
    country = db.Column(db.String(100), nullable=False)

    # Required user-provided rating.
    rating = db.Column(db.Float, nullable=False)

    # Convert model objects into plain dicts for JSON responses.
    def to_dict(self):
        return {
            'id': self.id,
            'destination': self.destination,
            'country': self.country,
            'rating': self.rating
        }

# Create tables if they do not exist.
with app.app_context():
    db.create_all()

@app.route('/')
def home():
    # Simple health/welcome route.
    return jsonify({'message': 'Welcome to the Travel API!'})

@app.route('/destinations', methods=['GET'])
def get_destinations():
    # Read all destinations and return them as a JSON array.
    destinations = Destination.query.all()
    return jsonify([destination.to_dict() for destination in destinations])

@app.route("/destinations/<int:destination_id>", methods=['GET'])
def get_destination(destination_id):
    # Look up one destination by its ID.
    destination = Destination.query.get(destination_id)

    if destination:
        return jsonify(destination.to_dict())
    else:
        return jsonify({'message': 'Destination not found'}), 404

@app.route('/destinations', methods=['POST'])
def add_destination():
    # Parse incoming JSON body from the request.
    data = request.get_json()

    # Build and save a new destination row.
    new_destination = Destination(
        destination=data['destination'],
        country=data['country'],
        rating=data['rating']
    )

    db.session.add(new_destination)
    db.session.commit()
    return jsonify(new_destination.to_dict()), 201

@app.route('/destinations/<int:destination_id>', methods=['PUT'])
def update_destination(destination_id):
    # Parse incoming updates, then fetch the target record.
    data = request.get_json()
    destination = Destination.query.get(destination_id)

    if destination:
        # Only overwrite fields provided by the client.
        destination.destination = data.get('destination', destination.destination)
        destination.country = data.get('country', destination.country)
        destination.rating = data.get('rating', destination.rating)

        db.session.commit()
        return jsonify(destination.to_dict())
    else:
        return jsonify({'message': 'Destination not found'}), 404

@app.route('/destinations/<int:destination_id>', methods=['DELETE'])
def delete_destniation(destination_id):
    # Remove a destination if it exists.
    destination = Destination.query.get(destination_id)

    if destination:
        db.session.delete(destination)
        db.session.commit()
        return jsonify({"message": "destination was deleted!"})
    else:
        return jsonify({'message': 'Destination not found'}), 404

if __name__ == '__main__':
    app.run(debug=True)