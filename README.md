# Student Attendance System with Face Recognition

A comprehensive attendance management system using real-time face recognition technology. This system allows institutions to automate attendance tracking with high accuracy using Python Flask backend, HTML/CSS/JavaScript frontend, and MySQL database.

## Features

✅ **Real-time Face Recognition** - Detect and recognize student faces from camera feed  
✅ **Student Enrollment** - Register students with photo capture and face encoding  
✅ **Admin Dashboard** - Comprehensive dashboard with statistics and reports  
✅ **Attendance Marking** - Mark attendance automatically via face recognition  
✅ **Attendance Reports** - Generate detailed attendance reports and export to CSV  
✅ **Course Management** - Create courses and manage student enrollments  
✅ **JWT Authentication** - Secure API endpoints with token-based authentication  
✅ **Responsive Design** - Works on desktop and mobile devices  
✅ **Docker Support** - Easy deployment with Docker and Docker Compose  

## Technology Stack

### Backend
- **Framework**: Flask 2.3.3
- **Database**: MySQL 8.0+
- **ORM**: SQLAlchemy
- **Authentication**: JWT (Flask-JWT-Extended)
- **Face Recognition**: face_recognition library (dlib + OpenCV)
- **Server**: Gunicorn

### Frontend
- **HTML5** - Structure
- **CSS3** - Styling with responsive design
- **JavaScript (Vanilla)** - Interactivity
- **WebRTC API** - Camera access

### Deployment
- **Containerization**: Docker & Docker Compose
- **Production**: Gunicorn WSGI server

## Project Structure

```
student-attendance-face-recognition/
├── backend/
│   ├── routes/
│   │   ├── auth.py                 # Authentication routes
│   │   ├── student.py              # Student management
│   │   ├── attendance.py           # Attendance marking
│   │   └── course.py               # Course management
│   ├── app.py                      # Flask application
│   ├── models.py                   # Database models
│   ├── config.py                   # Configuration
│   ├── face_recognition_service.py # Face recognition logic
│   ├── requirements.txt            # Python dependencies
│   └── __init__.py
├── frontend/
│   ├── index.html                  # Main dashboard
│   ├── login.html                  # Login page
│   ├── css/
│   │   └── styles.css              # Styling
│   └── js/
│       └── app.js                  # Frontend logic
├── uploads/
│   └── student_photos/             # Student photos
├── docker-compose.yml              # Docker Compose configuration
├── Dockerfile                      # Docker image specification
├── .env.example                    # Environment variables template
├── .gitignore                      # Git ignore file
└── README.md                       # Project documentation
```

## Installation & Setup

### Prerequisites
- Python 3.8+
- MySQL 8.0+
- Node.js (optional, for frontend tooling)
- Docker & Docker Compose (for containerized deployment)
- Webcam or camera device

### Local Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/princeseliCreate/student-attendance-face-recognition.git
   cd student-attendance-face-recognition
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r backend/requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials and settings
   ```

5. **Create MySQL database**
   ```bash
   mysql -u root -p
   CREATE DATABASE attendance_db;
   CREATE USER 'attendance_user'@'localhost' IDENTIFIED BY 'attendance_password';
   GRANT ALL PRIVILEGES ON attendance_db.* TO 'attendance_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

6. **Run the Flask application**
   ```bash
   cd backend
   python app.py
   ```

7. **Open frontend in browser**
   - Navigate to `http://localhost:5000` (serve frontend with a simple HTTP server)
   - Or open `frontend/index.html` directly (with limitations)

### Docker Setup (Recommended)

1. **Build and start containers**
   ```bash
   docker-compose up --build
   ```

2. **Access the application**
   - Backend API: `http://localhost:5000`
   - Frontend: Open `frontend/index.html` in a browser

3. **Stop containers**
   ```bash
   docker-compose down
   ```

## API Documentation

### Authentication
```
POST /api/auth/register
POST /api/auth/login
GET  /api/auth/profile (requires token)
POST /api/auth/logout (requires token)
```

### Students
```
POST   /api/students/enroll (requires token)
GET    /api/students (requires token)
GET    /api/students/<id> (requires token)
PUT    /api/students/<id> (requires token)
DELETE /api/students/<id> (requires token)
```

### Attendance
```
POST GET /api/attendance/mark-attendance
GET    /api/attendance/course/<course_id> (requires token)
GET    /api/attendance/student/<student_id> (requires token)
GET    /api/attendance/report (requires token)
```

### Courses
```
POST   /api/courses (requires token)
GET    /api/courses (requires token)
POST   /api/courses/<id>/enroll (requires token)
GET    /api/courses/<id>/students (requires token)
```

## Usage Guide

### Admin/Staff Login
1. Navigate to login page
2. Enter credentials (register first if needed)
3. Access dashboard after successful login

### Enroll Students
1. Go to "Enrollment" section
2. Fill student information
3. Upload student photo
4. Click "Enroll Student"
5. System automatically encodes face for recognition

### Mark Attendance
1. Navigate to "Mark Attendance"
2. Select course
3. Click "Start Camera"
4. Position face in camera view
5. Click "Capture & Recognize"
6. System matches face and marks attendance

### Generate Reports
1. Go to "Reports" section
2. Filter by course, date range (optional)
3. Click "Generate Report"
4. View attendance statistics
5. Export to CSV for further analysis

## Face Recognition Model

This system uses the `face_recognition` library which provides:
- **99.38% accuracy** on face recognition benchmarks
- Two detection models:
  - **HOG** (Histogram of Oriented Gradients) - Fast, CPU-based
  - **CNN** (Convolutional Neural Network) - More accurate, GPU-recommended

Configuration in `.env`:
```
FACE_RECOGNITION_MODEL=hog  # or 'cnn'
CONFIDENCE_THRESHOLD=0.6    # Adjust confidence requirement (0-1)
```

## Database Schema

### Users
- Admin/Staff user accounts with JWT authentication

### Students
- Student information and enrollment details
- Photo storage paths

### StudentFaceEncoding
- Stores 128-dimension face encodings for each student
- Quality scores for recognition accuracy

### Courses
- Course details and instructor information

### CourseEnrollment
- Links students to courses

### AttendanceRecord
- Daily attendance records with timestamps and confidence scores

## Performance Optimization

- **Frame skipping**: Process every 2nd frame for real-time performance
- **Image downsampling**: 25% size reduction during face detection
- **Batch processing**: Handle multiple faces efficiently
- **Caching**: Store student face encodings to avoid re-encoding

## Security Considerations

1. **JWT Tokens**: Secure API endpoints with token-based authentication
2. **Password Hashing**: Werkzeug security for password hashing
3. **CORS**: Configure allowed origins for API requests
4. **File Upload**: Validate file types and sizes
5. **Database**: Use parameterized queries to prevent SQL injection
6. **Environment Variables**: Keep secrets in `.env` file (never commit)

## Troubleshooting

### Camera Not Accessible
- Check browser permissions for camera access
- Ensure no other application is using the camera
- On Linux, install required libraries: `sudo apt-get install libsm6 libxext6`

### Face Not Detected
- Ensure adequate lighting
- Position face clearly in camera frame
- Try the CNN model for more accurate detection
- Check photo quality during enrollment

### Database Connection Error
- Verify MySQL is running
- Check database URL in `.env`
- Ensure credentials are correct
- Verify database exists: `SHOW DATABASES;`

### Port Already in Use
- Change port in `.env` or Docker configuration
- Or kill process using the port:
  ```bash
  # Linux/Mac
  lsof -ti:5000 | xargs kill -9
  # Windows
  netstat -ano | findstr :5000
  taskkill /PID <PID> /F
  ```

## Future Enhancements

- [ ] Mobile app (React Native/Flutter)
- [ ] SMS/Email notifications
- [ ] Multi-camera support
- [ ] Age estimation and emotion detection
- [ ] Liveness detection to prevent spoofing
- [ ] Machine learning for model improvement
- [ ] Integration with institutional systems
- [ ] Advanced analytics and predictive insights
- [ ] Blockchain for attendance verification
- [ ] Offline mode with sync capability

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Contact: your-email@example.com

## Acknowledgments

- OpenCV community for computer vision tools
- dlib for face detection models
- Flask community for web framework
- Contributors and testers

---

**Built as a Final Year Project** | Last Updated: 2026-04-18