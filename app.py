import json
import os
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
# Enable CORS so the Part 2 frontend can talk to this API
CORS(app)

DATA_FILE = 'courses.json'

# Helper function to load data
def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, 'r') as file:
            return json.load(file)
    except (json.JSONDecodeError, IOError):
        return []

# Helper function to save data
def save_data(data):
    try:
        with open(DATA_FILE, 'w') as file:
            json.dump(data, file, indent=4)
    except IOError:
        return False
    return True

# 1. GET ALL COURSES
@app.route('/api/courses', methods=['GET'])
def get_courses():
    courses = load_data()
    return jsonify(courses), 200

# 2. GET SINGLE COURSE
@app.route('/api/courses/<int:course_id>', methods=['GET'])
def get_course(course_id):
    courses = load_data()
    course = next((c for c in courses if c['id'] == course_id), None)
    if course:
        return jsonify(course), 200
    return jsonify({"error": "Course not found"}), 404

# 3. POST - ADD NEW COURSE
@app.route('/api/courses', methods=['POST'])
def add_course():
    data = request.get_json()
    courses = load_data()

    # Validation
    required_fields = ['name', 'description', 'target_date', 'status']
    if not all(field in data for field in required_fields):
        return jsonify({"error": "Missing required fields"}), 400

    valid_statuses = ["Not Started", "In Progress", "Completed"]
    if data['status'] not in valid_statuses:
        return jsonify({"error": "Invalid status value"}), 400

    # Auto-generate ID and timestamp
    new_id = max([c['id'] for c in courses], default=0) + 1
    new_course = {
        "id": new_id,
        "name": data['name'],
        "description": data['description'],
        "target_date": data['target_date'],
        "status": data['status'],
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    courses.append(new_course)
    if save_data(courses):
        return jsonify(new_course), 201
    return jsonify({"error": "Failed to save data"}), 500

# 4. PUT - UPDATE COURSE
@app.route('/api/courses/<int:course_id>', methods=['PUT'])
def update_course(course_id):
    data = request.get_json()
    courses = load_data()
    course = next((c for c in courses if c['id'] == course_id), None)

    if not course:
        return jsonify({"error": "Course not found"}), 404

    # Update fields if provided
    course['name'] = data.get('name', course['name'])
    course['description'] = data.get('description', course['description'])
    course['target_date'] = data.get('target_date', course['target_date'])
    
    if 'status' in data:
        valid_statuses = ["Not Started", "In Progress", "Completed"]
        if data['status'] not in valid_statuses:
            return jsonify({"error": "Invalid status value"}), 400
        course['status'] = data['status']

    save_data(courses)
    return jsonify(course), 200

# 5. DELETE COURSE
@app.route('/api/courses/<int:course_id>', methods=['DELETE'])
def delete_course(course_id):
    courses = load_data()
    updated_courses = [c for c in courses if c['id'] != course_id]
    
    if len(courses) == len(updated_courses):
        return jsonify({"error": "Course not found"}), 404

    save_data(updated_courses)
    return jsonify({"message": "Course deleted successfully"}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)