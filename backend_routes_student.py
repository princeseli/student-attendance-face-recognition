from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from models import db, Student, StudentFaceEncoding, User
from face_recognition_service import FaceRecognitionService
from datetime import datetime
import os
import json

student_bp = Blueprint('student', __name__)

UPLOAD_FOLDER = 'uploads/student_photos'
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@student_bp.route('/enroll', methods=['POST'])
@jwt_required()
def enroll_student():
    """Enroll new student with photo"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in ['admin', 'staff']:
        return {'error': 'Unauthorized'}, 403
    
    # Check if file is in request
    if 'photo' not in request.files:
        return {'error': 'Photo file is required'}, 400
    
    file = request.files['photo']
    if file.filename == '':
        return {'error': 'No file selected'}, 400
    
    if not allowed_file(file.filename):
        return {'error': 'Only jpg, jpeg, png files allowed'}, 400
    
    data = request.form
    required_fields = ['student_id', 'first_name', 'last_name', 'email']
    
    for field in required_fields:
        if field not in data:
            return {'error': f'Missing required field: {field}'}, 400
    
    # Check if student already exists
    if Student.query.filter_by(student_id=data['student_id']).first():
        return {'error': 'Student ID already exists'}, 400
    
    if Student.query.filter_by(email=data['email']).first():
        return {'error': 'Email already exists'}, 400
    
    # Save photo
    filename = secure_filename(f"{data['student_id']}_{file.filename}")
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
    
    # Extract and encode face
    face_service = FaceRecognitionService()
    face_encoding = face_service.capture_face_from_image(filepath)
    
    if face_encoding is None:
        os.remove(filepath)
        return {'error': 'No face detected in the image'}, 400
    
    try:
        # Create student
        student = Student(
            student_id=data['student_id'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=data['email'],
            phone=data.get('phone'),
            date_of_birth=data.get('date_of_birth'),
            photo_path=filepath
        )
        
        db.session.add(student)
        db.session.flush()
        
        # Store face encoding
        encoding_json = face_service.encode_face_to_json(face_encoding)
        face_record = StudentFaceEncoding(
            student_id=student.id,
            face_encoding=encoding_json,
            quality_score=0.95
        )
        
        db.session.add(face_record)
        db.session.commit()
        
        return {
            'message': 'Student enrolled successfully',
            'student': {
                'id': student.id,
                'student_id': student.student_id,
                'first_name': student.first_name,
                'last_name': student.last_name,
                'email': student.email,
                'enrollment_date': student.enrollment_date.isoformat()
            }
        }, 201
    
    except Exception as e:
        db.session.rollback()
        if os.path.exists(filepath):
            os.remove(filepath)
        return {'error': str(e)}, 500

@student_bp.route('', methods=['GET'])
@jwt_required()
def get_students():
    """Get all students"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in ['admin', 'staff']:
        return {'error': 'Unauthorized'}, 403
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    students = Student.query.paginate(page=page, per_page=per_page)
    
    return {
        'students': [{
            'id': s.id,
            'student_id': s.student_id,
            'first_name': s.first_name,
            'last_name': s.last_name,
            'email': s.email,
            'phone': s.phone,
            'enrollment_date': s.enrollment_date.isoformat(),
            'is_active': s.is_active
        } for s in students.items],
        'total': students.total,
        'pages': students.pages,
        'current_page': page
    }, 200

@student_bp.route('/<int:student_id>', methods=['GET'])
@jwt_required()
def get_student(student_id):
    """Get student details"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in ['admin', 'staff']:
        return {'error': 'Unauthorized'}, 403
    
    student = Student.query.get(student_id)
    if not student:
        return {'error': 'Student not found'}, 404
    
    return {
        'student': {
            'id': student.id,
            'student_id': student.student_id,
            'first_name': student.first_name,
            'last_name': student.last_name,
            'email': student.email,
            'phone': student.phone,
            'date_of_birth': student.date_of_birth.isoformat() if student.date_of_birth else None,
            'enrollment_date': student.enrollment_date.isoformat(),
            'is_active': student.is_active,
            'photo_path': student.photo_path
        }
    }, 200

@student_bp.route('/<int:student_id>', methods=['PUT'])
@jwt_required()
def update_student(student_id):
    """Update student information"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in ['admin', 'staff']:
        return {'error': 'Unauthorized'}, 403
    
    student = Student.query.get(student_id)
    if not student:
        return {'error': 'Student not found'}, 404
    
    data = request.get_json()
    
    if 'first_name' in data:
        student.first_name = data['first_name']
    if 'last_name' in data:
        student.last_name = data['last_name']
    if 'email' in data:
        student.email = data['email']
    if 'phone' in data:
        student.phone = data['phone']
    if 'is_active' in data:
        student.is_active = data['is_active']
    
    try:
        db.session.commit()
        return {
            'message': 'Student updated successfully',
            'student': {
                'id': student.id,
                'student_id': student.student_id,
                'first_name': student.first_name,
                'last_name': student.last_name,
                'email': student.email
            }
        }, 200
    except Exception as e:
        db.session.rollback()
        return {'error': str(e)}, 500

@student_bp.route('/<int:student_id>', methods=['DELETE'])
@jwt_required()
def delete_student(student_id):
    """Delete student"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role != 'admin':
        return {'error': 'Unauthorized'}, 403
    
    student = Student.query.get(student_id)
    if not student:
        return {'error': 'Student not found'}, 404
    
    try:
        # Delete photo if exists
        if student.photo_path and os.path.exists(student.photo_path):
            os.remove(student.photo_path)
        
        db.session.delete(student)
        db.session.commit()
        return {'message': 'Student deleted successfully'}, 200
    except Exception as e:
        db.session.rollback()
        return {'error': str(e)}, 500