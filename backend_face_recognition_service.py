import face_recognition
import cv2
import numpy as np
import json
from PIL import Image
import os

class FaceRecognitionService:
    """Face recognition and detection service"""
    
    def __init__(self, model='hog'):
        """
        Initialize face recognition service
        model: 'hog' (fast, CPU) or 'cnn' (accurate, GPU recommended)
        """
        self.model = model
        self.known_face_encodings = []
        self.known_face_names = []
    
    def capture_face_from_image(self, image_path):
        """
        Capture and encode face from uploaded image
        Returns: face_encoding (numpy array) or None
        """
        try:
            image = face_recognition.load_image_file(image_path)
            face_encodings = face_recognition.face_encodings(image, model=self.model)
            
            if face_encodings:
                return face_encodings[0]
            return None
        except Exception as e:
            print(f"Error capturing face from image: {str(e)}")
            return None
    
    def capture_face_from_camera(self, camera_index=0, timeout=30):
        """
        Capture face from camera stream
        Returns: face_encoding (numpy array) or None
        """
        cap = cv2.VideoCapture(camera_index)
        start_time = cv2.getTickCount()
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Find faces in frame
                face_locations = face_recognition.face_locations(frame, model=self.model)
                
                if face_locations:
                    # Draw rectangle around face
                    for top, right, bottom, left in face_locations:
                        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                    
                    cv2.imshow('Capture Face (Press SPACE to capture)', frame)
                    
                    # Wait for user to press SPACE
                    key = cv2.waitKey(1) & 0xFF
                    if key == 32:  # SPACE key
                        face_encodings = face_recognition.face_encodings(frame, face_locations)
                        cap.release()
                        cv2.destroyAllWindows()
                        return face_encodings[0] if face_encodings else None
                else:
                    cv2.imshow('Capture Face (Press SPACE to capture)', frame)
                    cv2.waitKey(1)
                
                # Timeout after 30 seconds
                elapsed = (cv2.getTickCount() - start_time) / cv2.getTickFrequency()
                if elapsed > timeout:
                    break
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
        
        return None
    
    def encode_face_to_json(self, face_encoding):
        """Convert numpy array to JSON string"""
        return json.dumps(face_encoding.tolist())
    
    def decode_face_from_json(self, json_string):
        """Convert JSON string back to numpy array"""
        return np.array(json.loads(json_string))
    
    def recognize_faces_from_image(self, image_path, known_encodings, known_names):
        """
        Recognize faces in an image
        Returns: list of dicts with name, location, and confidence
        """
        try:
            image = face_recognition.load_image_file(image_path)
            face_locations = face_recognition.face_locations(image, model=self.model)
            face_encodings = face_recognition.face_encodings(image, face_locations)
            
            results = []
            for face_encoding, face_location in zip(face_encodings, face_locations):
                distances = face_recognition.face_distance(known_encodings, face_encoding)
                
                best_match_index = np.argmin(distances)
                best_distance = distances[best_match_index]
                
                # Confidence threshold (lower distance = higher confidence)
                confidence = 1 - best_distance
                
                if confidence > 0.6:  # 60% confidence threshold
                    results.append({
                        'name': known_names[best_match_index],
                        'location': face_location,
                        'confidence': float(confidence)
                    })
                else:
                    results.append({
                        'name': 'Unknown',
                        'location': face_location,
                        'confidence': float(confidence)
                    })
            
            return results
        except Exception as e:
            print(f"Error recognizing faces: {str(e)}")
            return []
    
    def recognize_faces_from_camera(self, known_encodings, known_names, timeout=60):
        """
        Real-time face recognition from camera
        Returns: generator yielding recognized faces
        """
        cap = cv2.VideoCapture(0)
        start_time = cv2.getTickCount()
        process_every_other_frame = 0
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Process every other frame for performance
                process_every_other_frame += 1
                if process_every_other_frame % 2 == 0:
                    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
                    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
                    
                    face_locations = face_recognition.face_locations(rgb_small_frame, model=self.model)
                    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
                    
                    face_names = []
                    face_confidences = []
                    
                    for face_encoding in face_encodings:
                        distances = face_recognition.face_distance(known_encodings, face_encoding)
                        best_match_index = np.argmin(distances)
                        best_distance = distances[best_match_index]
                        confidence = 1 - best_distance
                        
                        if confidence > 0.6:
                            name = known_names[best_match_index]
                        else:
                            name = 'Unknown'
                        
                        face_names.append(name)
                        face_confidences.append(confidence)
                
                # Draw rectangles and labels
                for (top, right, bottom, left), name, confidence in zip(face_locations, face_names, face_confidences):
                    top *= 4
                    right *= 4
                    bottom *= 4
                    left *= 4
                    
                    color = (0, 255, 0) if name != 'Unknown' else (0, 0, 255)
                    cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                    label = f"{name} ({confidence:.2f})"
                    cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                    cv2.putText(frame, label, (left + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
                
                yield frame, face_names, face_confidences
                
                # Timeout after 60 seconds
                elapsed = (cv2.getTickCount() - start_time) / cv2.getTickFrequency()
                if elapsed > timeout:
                    break
        
        finally:
            cap.release()