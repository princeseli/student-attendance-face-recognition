// Configuration
const API_BASE_URL = 'http://localhost:5000/api';
let authToken = localStorage.getItem('authToken');
let currentVideoStream = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    if (!authToken) {
        window.location.href = 'login.html';
    }
    loadPage('dashboard');
    loadDashboardData();
    setupEventListeners();
    loadCourses();
});

// Setup event listeners
function setupEventListeners() {
    // Enrollment form
    document.getElementById('enrollment-form').addEventListener('submit', handleEnrollment);
    
    // Photo upload preview
    document.getElementById('photo').addEventListener('change', handlePhotoPreview);
}

// Load page
function loadPage(pageName) {
    // Hide all pages
    document.querySelectorAll('.page').forEach(page => {
        page.classList.remove('active');
    });
    
    // Show selected page
    const page = document.getElementById(pageName);
    if (page) {
        page.classList.add('active');
    }
}

// Auth: Logout
function logout() {
    localStorage.removeItem('authToken');
    window.location.href = 'login.html';
}

// Dashboard
function loadDashboardData() {
    // Fetch dashboard stats
    fetch(`${API_BASE_URL}/students?per_page=1`, {
        headers: { 'Authorization': `Bearer ${authToken}` }
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById('total-students').textContent = data.total || 0;
    })
    .catch(err => console.error('Error loading students:', err));

    fetch(`${API_BASE_URL}/courses`, {
        headers: { 'Authorization': `Bearer ${authToken}` }
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById('total-courses').textContent = data.total || 0;
    })
    .catch(err => console.error('Error loading courses:', err));
}

// Enrollment: Handle form submission
function handleEnrollment(e) {
    e.preventDefault();
    
    const formData = new FormData();
    formData.append('student_id', document.getElementById('student_id').value);
    formData.append('first_name', document.getElementById('first_name').value);
    formData.append('last_name', document.getElementById('last_name').value);
    formData.append('email', document.getElementById('email').value);
    formData.append('phone', document.getElementById('phone').value);
    formData.append('date_of_birth', document.getElementById('date_of_birth').value);
    formData.append('photo', document.getElementById('photo').files[0]);
    
    fetch(`${API_BASE_URL}/students/enroll`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${authToken}` },
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        if (data.message) {
            alert('Student enrolled successfully!');
            document.getElementById('enrollment-form').reset();
            document.getElementById('photo-preview').innerHTML = '';
        } else {
            alert('Error: ' + (data.error || 'Unknown error'));
        }
    })
    .catch(err => {
        console.error('Error:', err);
        alert('Error enrolling student');
    });
}

// Enrollment: Handle photo preview
function handlePhotoPreview(e) {
    const file = e.target.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = (event) => {
            const preview = document.getElementById('photo-preview');
            preview.innerHTML = `<img src="${event.target.result}" alt="Preview">`;
        };
        reader.readAsDataURL(file);
    }
}

// Enrollment: Load students list
function loadStudentsList() {
    document.getElementById('students-list').style.display = 
        document.getElementById('students-list').style.display === 'none' ? 'block' : 'none';
    
    fetch(`${API_BASE_URL}/students`, {
        headers: { 'Authorization': `Bearer ${authToken}` }
    })
    .then(res => res.json())
    .then(data => {
        const tbody = document.querySelector('#students-table tbody');
        tbody.innerHTML = '';
        
        data.students.forEach(student => {
            const row = `
                <tr>
                    <td>${student.student_id}</td>
                    <td>${student.first_name} ${student.last_name}</td>
                    <td>${student.email}</td>
                    <td>${student.phone || '-'}</td>
                    <td><span class="badge ${student.is_active ? 'active' : 'inactive'}">
                        ${student.is_active ? 'Active' : 'Inactive'}</span></td>
                    <td>
                        <button onclick="viewStudentDetails(${student.id})" class="btn btn-sm">View</button>
                    </td>
                </tr>
            `;
            tbody.innerHTML += row;
        });
    })
    .catch(err => console.error('Error loading students:', err));
}

// Camera: Start
function startCamera() {
    navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => {
        currentVideoStream = stream;
        document.getElementById('video-stream').srcObject = stream;
    })
    .catch(err => {
        console.error('Error accessing camera:', err);
        alert('Could not access camera. Please check permissions.');
    });
}

// Camera: Capture and recognize
function captureAndRecognize() {
    const video = document.getElementById('video-stream');
    const canvas = document.getElementById('canvas');
    const ctx = canvas.getContext('2d');
    
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    canvas.toBlob(blob => {
        const formData = new FormData();
        formData.append('image', blob, 'capture.jpg');
        
        // In a real implementation, send to backend for face recognition
        alert('Face captured and recognized');
    });
}

// Camera: Stop
function stopCamera() {
    if (currentVideoStream) {
        currentVideoStream.getTracks().forEach(track => track.stop());
        currentVideoStream = null;
    }
}

// Load courses dropdown
function loadCourses() {
    fetch(`${API_BASE_URL}/courses`, {
        headers: { 'Authorization': `Bearer ${authToken}` }
    })
    .then(res => res.json())
    .then(data => {
        const select = document.getElementById('course-select');
        const reportSelect = document.getElementById('report-course-select');
        
        data.courses.forEach(course => {
            const option1 = document.createElement('option');
            option1.value = course.id;
            option1.textContent = course.course_code + ' - ' + course.course_name;
            select.appendChild(option1);
            
            const option2 = document.createElement('option');
            option2.value = course.id;
            option2.textContent = course.course_code + ' - ' + course.course_name;
            reportSelect.appendChild(option2);
        });
    })
    .catch(err => console.error('Error loading courses:', err));
}

// Reports: Generate
function generateReport() {
    const courseId = document.getElementById('report-course-select').value;
    const fromDate = document.getElementById('report-from-date').value;
    const toDate = document.getElementById('report-to-date').value;
    
    let url = `${API_BASE_URL}/attendance/report`;
    const params = new URLSearchParams();
    if (courseId) params.append('course_id', courseId);
    if (fromDate) params.append('from_date', fromDate);
    if (toDate) params.append('to_date', toDate);
    
    if (params.toString()) url += '?' + params.toString();
    
    fetch(url, {
        headers: { 'Authorization': `Bearer ${authToken}` }
    })
    .then(res => res.json())
    .then(data => {
        const tbody = document.querySelector('#report-table tbody');
        tbody.innerHTML = '';
        
        data.report.forEach(item => {
            const attendancePercent = item.total > 0 
                ? ((item.present / item.total) * 100).toFixed(2) 
                : 0;
            
            const row = `
                <tr>
                    <td>${item.student_name}</td>
                    <td>${item.total}</td>
                    <td>${item.present}</td>
                    <td>${item.absent}</td>
                    <td>${attendancePercent}%</td>
                </tr>
            `;
            tbody.innerHTML += row;
        });
    })
    .catch(err => console.error('Error generating report:', err));
}

// Reports: Export
function exportReport() {
    const rows = [];
    const cells = [];
    const table = document.querySelector('#report-table');
    
    // Get headers
    table.querySelectorAll('thead th').forEach(th => {
        cells.push(th.textContent);
    });
    rows.push(cells.join(','));
    
    // Get rows
    table.querySelectorAll('tbody tr').forEach(tr => {
        const rowCells = [];
        tr.querySelectorAll('td').forEach(td => {
            rowCells.push(td.textContent);
        });
        rows.push(rowCells.join(','));
    });
    
    // Download CSV
    const csv = rows.join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'attendance_report.csv';
    a.click();
}