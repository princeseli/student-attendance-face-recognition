from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Course, User, CourseEnrollment, Student

course_bp = Blueprint('course', __name__)

@course_bp.route('', methods=['POST'])
@jwt_required()
def create_course():
    """Create new course"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in ['admin', 'staff']:
        return {'error': 'Unauthorized'}, 403
    
    data = request.get_json()
    
    required_fields = ['course_code', 'course_name']
    for field in required_fields:
        if field not in data:
            return {'error': f'Missing required field: {field}'}, 400
    
    if Course.query.filter_by(course_code=data['course_code']).first():
        return {'error': 'Course code already exists'}, 400
    
    try:
        course = Course(
            course_code=data['course_code'],
            course_name=data['course_name'],
            instructor_id=user_id,
            description=data.get('description')
        )
        
        db.session.add(course)
        db.session.commit()
        
        return {
            'message': 'Course created successfully',
            'course': {
                'id': course.id,
                'course_code': course.course_code,
                'course_name': course.course_name,
                'instructor_id': course.instructor_id
            }
        }, 201
    except Exception as e:
        db.session.rollback()
        return {'error': str(e)}, 500

@course_bp.route('', methods=['GET'])
@jwt_required()
def get_courses():
    """Get all courses"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in ['admin', 'staff']:
        return {'error': 'Unauthorized'}, 403
    
    courses = Course.query.all()
    
    return {
        'courses': [{
            'id': c.id,
            'course_code': c.course_code,
            'course_name': c.course_name,
            'instructor': c.instructor.username,
            'created_at': c.created_at.isoformat()
        } for c in courses],
        'total': len(courses)
    }, 200

@course_bp.route('/<int:course_id>/enroll', methods=['POST'])
@jwt_required()
def enroll_student_in_course(course_id):
    """Enroll student in course"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in ['admin', 'staff']:
        return {'error': 'Unauthorized'}, 403
    
    data = request.get_json()
    
    if 'student_id' not in data:
        return {'error': 'Missing student_id'}, 400
    
    course = Course.query.get(course_id)
    if not course:
        return {'error': 'Course not found'}, 404
    
    student = Student.query.get(data['student_id'])
    if not student:
        return {'error': 'Student not found'}, 404
    
    # Check if already enrolled
    if CourseEnrollment.query.filter_by(student_id=student.id, course_id=course_id).first():
        return {'error': 'Student already enrolled in this course'}, 400
    
    try:
        enrollment = CourseEnrollment(student_id=student.id, course_id=course_id)
        db.session.add(enrollment)
        db.session.commit()
        
        return {
            'message': 'Student enrolled successfully',
            'enrollment': {
                'id': enrollment.id,
                'student_id': student.id,
                'course_id': course.id,
                'enrollment_date': enrollment.enrollment_date.isoformat()
            }
        }, 201
    except Exception as e:
        db.session.rollback()
        return {'error': str(e)}, 500

@course_bp.route('/<int:course_id>/students', methods=['GET'])
@jwt_required()
def get_course_students(course_id):
    """Get students enrolled in a course"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in ['admin', 'staff']:
        return {'error': 'Unauthorized'}, 403
    
    course = Course.query.get(course_id)
    if not course:
        return {'error': 'Course not found'}, 404
    
    enrollments = CourseEnrollment.query.filter_by(course_id=course_id, is_active=True).all()
    
    return {
        'course': {'id': course.id, 'code': course.course_code, 'name': course.course_name},
        'students': [{
            'id': e.student.id,
            'student_id': e.student.student_id,
            'name': e.student.full_name(),
            'email': e.student.email,
            'enrollment_date': e.enrollment_date.isoformat()
        } for e in enrollments],
        'total_students': len(enrollments)
    }, 200