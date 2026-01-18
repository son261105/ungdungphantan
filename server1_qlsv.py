from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

DATA_FILE = 'qlsv_data.json'

def init_data():
    if not os.path.exists(DATA_FILE):
        data = {
            'students': [],
            'classes': [],
            'subjects': []
        }
        save_data(data)
    return load_data()

def load_data():
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return init_data()

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ============ QUẢN LÝ SINH VIÊN ============

@app.route('/api/students', methods=['GET'])
def get_students():
    data = load_data()
    return jsonify(data['students'])

@app.route('/api/students', methods=['POST'])
def add_student():
    data = load_data()
    student = request.json
    student['id'] = str(len(data['students']) + 1)
    student['created_at'] = datetime.now().isoformat()
    data['students'].append(student)
    save_data(data)
    return jsonify({'message': 'Thêm sinh viên thành công', 'student': student}), 201

@app.route('/api/students/<student_id>', methods=['PUT'])
def update_student(student_id):
    data = load_data()
    for i, student in enumerate(data['students']):
        if student['id'] == student_id:
            data['students'][i].update(request.json)
            data['students'][i]['updated_at'] = datetime.now().isoformat()
            save_data(data)
            return jsonify({'message': 'Cập nhật sinh viên thành công', 'student': data['students'][i]})
    return jsonify({'message': 'Không tìm thấy sinh viên'}), 404

@app.route('/api/students/<student_id>', methods=['DELETE'])
def delete_student(student_id):
    data = load_data()
    data['students'] = [s for s in data['students'] if s['id'] != student_id]
    save_data(data)
    return jsonify({'message': 'Xóa sinh viên thành công'})

# ============ QUẢN LÝ LỚP HỌC ============

@app.route('/api/classes', methods=['GET'])
def get_classes():
    data = load_data()
    return jsonify(data['classes'])

@app.route('/api/classes', methods=['POST'])
def add_class():
    data = load_data()
    class_data = request.json
    class_data['id'] = str(len(data['classes']) + 1)
    class_data['created_at'] = datetime.now().isoformat()
    data['classes'].append(class_data)
    save_data(data)
    return jsonify({'message': 'Thêm lớp học thành công', 'class': class_data}), 201

@app.route('/api/classes/<class_id>', methods=['PUT'])
def update_class(class_id):
    data = load_data()
    for i, class_data in enumerate(data['classes']):
        if class_data['id'] == class_id:
            data['classes'][i].update(request.json)
            data['classes'][i]['updated_at'] = datetime.now().isoformat()
            save_data(data)
            return jsonify({'message': 'Cập nhật lớp học thành công', 'class': data['classes'][i]})
    return jsonify({'message': 'Không tìm thấy lớp học'}), 404

@app.route('/api/classes/<class_id>', methods=['DELETE'])
def delete_class(class_id):
    data = load_data()
    data['classes'] = [c for c in data['classes'] if c['id'] != class_id]
    save_data(data)
    return jsonify({'message': 'Xóa lớp học thành công'})

# ============ QUẢN LÝ MÔN HỌC ============

@app.route('/api/subjects', methods=['GET'])
def get_subjects():
    data = load_data()
    return jsonify(data['subjects'])

@app.route('/api/subjects', methods=['POST'])
def add_subject():
    data = load_data()
    subject = request.json
    subject['id'] = str(len(data['subjects']) + 1)
    subject['created_at'] = datetime.now().isoformat()
    data['subjects'].append(subject)
    save_data(data)
    return jsonify({'message': 'Thêm môn học thành công', 'subject': subject}), 201

@app.route('/api/subjects/<subject_id>', methods=['PUT'])
def update_subject(subject_id):
    data = load_data()
    for i, subject in enumerate(data['subjects']):
        if subject['id'] == subject_id:
            data['subjects'][i].update(request.json)
            data['subjects'][i]['updated_at'] = datetime.now().isoformat()
            save_data(data)
            return jsonify({'message': 'Cập nhật môn học thành công', 'subject': data['subjects'][i]})
    return jsonify({'message': 'Không tìm thấy môn học'}), 404

@app.route('/api/subjects/<subject_id>', methods=['DELETE'])
def delete_subject(subject_id):
    data = load_data()
    data['subjects'] = [s for s in data['subjects'] if s['id'] != subject_id]
    save_data(data)
    return jsonify({'message': 'Xóa môn học thành công'})

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'OK', 'server': 'Server Quản lý Sinh viên'})

if __name__ == '__main__':
    init_data()
    print("=" * 60)
    print("Server đang chạy tại http://localhost:5001")
    print("=" * 60)
    app.run(port=5001, debug=True)