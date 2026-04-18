from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, AttendanceRecord, Student, StudentFaceEncoding, Course, User
from face_recognition_service import FaceRecognitionService
from datetime import datetime, date
import json
import numpy as np

attendance_bp = Blueprint('attendance', __name__)

@attendance_bp.route('/mark-attendance', methods=['POST'])
def mark_attendance():
    """Mark attendance using face recognition"""
    data = request.get_json()
    
    required_fields = ['student_name', 'course_id', 'face_encoding']
    for field in required_fields:
        if field not in data:
            return {'error': f'Missing required field: {field}'}, 400
    
    course = Course.query.get(data['course_id'])
    if not course:
        return {'error': 'Course not found'}, 404
    
    # Get student by name
    student = Student.query.filter_by(first_name=data['student_name']).first()
    if not student:
        return {'error': 'Student not found'}, 404
    
    # Verify face encoding
    face_service = FaceRecognitionService()
    detected_encoding = np.array(json.loads(data['face_encoding']))
    
    # Get student's stored face encoding
    face_record = StudentFaceEncoding.query.filter_by(student_id=student.id).first()
    if not face_record:
        return {'error': 'No face encoding found for student'}, 400
    
    stored_encoding = face_record.get_encoding_array()
    
    # Calculate distance
    distance = np.linalg.norm(detected_encoding - stored_encoding)
    confidence = 1 - distance
    
    if confidence < 0.6:
        return {'error': 'Face does not match. Please try again.'}, 400
    
    # Check if already marked present today
    today = date.today()
    existing = AttendanceRecord.query.filter_by(
        student_id=student.id,
        course_id=course.id,
        attendance_date=today
    ).first()
    
    if existing:
        return {'error': 'Attendance already marked for today'}, 400
    
    try:
        attendance = AttendanceRecord(
            student_id=student.id,
            course_id=course.id,
            attendance_date=today,
            check_in_time=datetime.utcnow(),
            confidence_score=float(confidence),
            status='present'
        )
        
        db.session.add(attendance)
        db.session.commit()
        
        return {
            'message': 'Attendance marked successfully',
            'attendance': {
                'id': attendance.id,
                'student_id': student.id,
                'student_name': student.full_name(),
                'course_id': course.id,
                'attendance_date': attendance.attendance_date.isoformat(),
                'check_in_time': attendance.check_in_time.isoformat(),
                'confidence_score': attendance.confidence_score,
                'status': attendance.status
            }
        }, 201
    except Exception as e:
        db.session.rollback()
        return {'error': str(e)}, 500

@attendance_bp.route('/course/<int:course_id>', methods=['GET'])
@jwt_required()
def get_course_attendance(course_id):
    """Get attendance records for a course"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in ['admin', 'staff']:
        return {'error': 'Unauthorized'}, 403
    
    course = Course.query.get(course_id)
    if not course:
        return {'error': 'Course not found'}, 404
    
    from_date = request.args.get('from_date')
    to_date = request.args.get('to_date')
    
    query = AttendanceRecord.query.filter_by(course_id=course_id)
    
    if from_date:
        query = query.filter(AttendanceRecord.attendance_date >= from_date)
    if to_date:
        query = query.filter(AttendanceRecord.attendance_date <= to_date)
    
    records = query.all()
    
    return {
        'course': {'id': course.id, 'code': course.course_code, 'name': course.course_name},
        'attendance_records': [{
            'id': r.id,
            'student_id': r.student_id,
            'student_name': r.student.full_name(),
            'attendance_date': r.attendance_date.isoformat(),
            'check_in_time': r.check_in_time.isoformat(),
            'status': r.status,
            'confidence_score': r.confidence_score
        } for r in records],
        'total_records': len(records)
    }, 200

@attendance_bp.route('/student/<int:student_id>', methods=['GET'])
@jwt_required()
def get_student_attendance(student_id):
    """Get attendance records for a student"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in ['admin', 'staff']:
        return {'error': 'Unauthorized'}, 403
    
    student = Student.query.get(student_id)
    if not student:
        return {'error': 'Student not found'}, 404
    
    records = AttendanceRecord.query.filter_by(student_id=student_id).all()
    
    return {
        'student': {'id': student.id, 'name': student.full_name(), 'student_id': student.student_id},
        'attendance_records': [{
            'id': r.id,
            'course_id': r.course_id,
            'course_name': r.course.course_name,
            'attendance_date': r.attendance_date.isoformat(),
            'check_in_time': r.check_in_time.isoformat(),
            'status': r.status
        } for r in records],
        'total_present': len([r for r in records if r.status == 'present']),
        'total_absent': len([r for r in records if r.status == 'absent'])
    }, 200

@attendance_bp.route('/report', methods=['GET'])
@jwt_required()
def get_attendance_report():
    """Get comprehensive attendance report"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in ['admin', 'staff']:
        return {'error': 'Unauthorized'}, 403
    
    course_id = request.args.get('course_id', type=int)
    from_date = request.args.get('from_date')
    to_date = request.args.get('to_date')
    
    query = AttendanceRecord.query
    
    if course_id:
        query = query.filter_by(course_id=course_id)
    if from_date:
        query = query.filter(AttendanceRecord.attendance_date >= from_date)
    if to_date:
        query = query.filter(AttendanceRecord.attendance_date <= to_date)
    
    records = query.all()
    
    # Aggregate data
    students_attendance = {}
    for record in records:
        student_id = record.student_id
        if student_id not in students_attendance:
            students_attendance[student_id] = {
                'student_id': student_id,
                'student_name': record.student.full_name(),
                'present': 0,
                'absent': 0,
                'total': 0
            }
        students_attendance[student_id]['total'] += 1
        if record.status == 'present':
            students_attendance[student_id]['present'] += 1
        else:
            students_attendance[student_id]['absent'] += 1
    
    return {
        'report': list(students_attendance.values()),
        'total_records': len(records)
    }, 200