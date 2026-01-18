from flask import Flask, render_template_string, request, jsonify, session, redirect, url_for
from flask_cors import CORS
import requests
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
CORS(app)

SERVER1_URL = 'http://localhost:5001'

USER = {'username': 'admin', 'password': 'admin123', 'name': 'Quản trị viên'}

@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return render_template_string(LOGIN_HTML)

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if username == USER['username'] and password == USER['password']:
        session['username'] = username
        session['name'] = USER['name']
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': 'Sai tên đăng nhập hoặc mật khẩu'}), 401

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('index'))
    return render_template_string(ADMIN_HTML, user_name=session['name'])

@app.route('/api/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
def proxy(path):
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    target_url = f'{SERVER1_URL}/api/{path}'
    
    try:
        if request.method == 'GET':
            response = requests.get(target_url, params=request.args, timeout=5)
        elif request.method == 'POST':
            response = requests.post(target_url, json=request.json, timeout=5)
        elif request.method == 'PUT':
            response = requests.put(target_url, json=request.json, timeout=5)
        elif request.method == 'DELETE':
            response = requests.delete(target_url, timeout=5)
        
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e)}), 500

LOGIN_HTML = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Đăng nhập - Hệ thống Quản lý Sinh viên</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Segoe UI',Tahoma,sans-serif;background:linear-gradient(135deg,#1e88e5 0%,#1565c0 100%);min-height:100vh;display:flex;align-items:center;justify-content:center}
.login-container{background:#fff;padding:40px;border-radius:10px;box-shadow:0 10px 40px rgba(0,0,0,0.3);width:100%;max-width:420px}
h1{text-align:center;color:#1565c0;margin-bottom:30px;font-size:28px}
.form-group{margin-bottom:20px}
label{display:block;margin-bottom:8px;color:#555;font-weight:500}
input{width:100%;padding:12px;border:2px solid #ddd;border-radius:5px;font-size:16px}
input:focus{outline:none;border-color:#1e88e5}
button{width:100%;padding:14px;background:linear-gradient(135deg,#1e88e5 0%,#1565c0 100%);color:#fff;border:none;border-radius:5px;font-size:16px;font-weight:600;cursor:pointer;transition:transform 0.2s}
button:hover{transform:translateY(-2px)}
.alert{padding:12px;border-radius:5px;margin-bottom:20px;display:none;background:#fee;color:#c33;border:1px solid #fcc}
.info-box{margin-top:20px;padding:15px;background:#e3f2fd;border-radius:5px;font-size:14px}
.info-box strong{display:block;margin-bottom:8px;color:#1565c0}
</style>
</head>
<body>
<div class="login-container">
<h1>🎓 Hệ thống Quản lý Sinh viên</h1>
<div id="alert" class="alert"></div>
<form id="loginForm">
<div class="form-group">
<label>Tên đăng nhập</label>
<input type="text" id="username" required>
</div>
<div class="form-group">
<label>Mật khẩu</label>
<input type="password" id="password" required>
</div>
<button type="submit">Đăng nhập</button>
</form>
<div class="info-box">
<strong>Tài khoản:</strong>
<div>Username: admin</div>
<div>Password: admin123</div>
</div>
</div>
<script>
document.getElementById('loginForm').addEventListener('submit',async(e)=>{
e.preventDefault();
const username=document.getElementById('username').value;
const password=document.getElementById('password').value;
try{
const r=await fetch('/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username,password})});
const d=await r.json();
if(d.success)window.location.href='/dashboard';
else showAlert(d.message||'Đăng nhập thất bại');
}catch(e){showAlert('Lỗi kết nối')}
});
function showAlert(m){const a=document.getElementById('alert');a.textContent=m;a.style.display='block';setTimeout(()=>a.style.display='none',3000)}
</script>
</body>
</html>"""

ADMIN_HTML = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<title>Quản lý Sinh viên</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Segoe UI',sans-serif;background:#f5f7fa}
.header{background:linear-gradient(135deg,#1e88e5 0%,#1565c0 100%);color:#fff;padding:20px;display:flex;justify-content:space-between;align-items:center;box-shadow:0 2px 10px rgba(0,0,0,0.1)}
.header h1{font-size:24px}
.user-info{display:flex;align-items:center;gap:15px}
.logout-btn{background:rgba(255,255,255,0.2);color:#fff;padding:8px 16px;border:1px solid #fff;border-radius:5px;text-decoration:none;transition:background 0.3s}
.logout-btn:hover{background:rgba(255,255,255,0.3)}
.container{max-width:1400px;margin:20px auto;padding:0 20px}
.tabs{display:flex;gap:10px;margin-bottom:20px;flex-wrap:wrap}
.tab{padding:12px 24px;background:#fff;border:2px solid #ddd;border-radius:5px;cursor:pointer;transition:all 0.3s}
.tab:hover{border-color:#1e88e5}
.tab.active{background:#1e88e5;color:#fff;border-color:#1e88e5}
.content{background:#fff;padding:30px;border-radius:10px;box-shadow:0 2px 10px rgba(0,0,0,0.1)}
.tab-content{display:none}
.tab-content.active{display:block}
.btn{padding:10px 20px;background:#1e88e5;color:#fff;border:none;border-radius:5px;cursor:pointer;font-size:14px;margin-right:10px;transition:background 0.3s}
.btn:hover{background:#1565c0}
.btn-danger{background:#e53935}
.btn-danger:hover{background:#c62828}
.btn-success{background:#43a047}
.btn-success:hover{background:#2e7d32}
.btn-secondary{background:#757575}
.btn-secondary:hover{background:#616161}
table{width:100%;border-collapse:collapse;margin-top:20px}
th,td{padding:12px;text-align:left;border-bottom:1px solid #e0e0e0}
th{background:#f5f5f5;font-weight:600;color:#424242}
tr:hover{background:#f9f9f9}
.form-group{margin-bottom:15px}
.form-group label{display:block;margin-bottom:5px;font-weight:500;color:#424242}
.form-group input,.form-group select{width:100%;padding:10px;border:2px solid #e0e0e0;border-radius:5px;font-size:14px}
.form-group input:focus,.form-group select:focus{outline:none;border-color:#1e88e5}
.modal{display:none;position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.5);z-index:1000}
.modal-content{background:#fff;margin:50px auto;padding:30px;border-radius:10px;max-width:600px;max-height:90vh;overflow-y:auto}
.modal-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;border-bottom:2px solid #e0e0e0;padding-bottom:15px}
.modal-header h3{color:#1565c0}
.close{font-size:28px;cursor:pointer;color:#999;transition:color 0.3s}
.close:hover{color:#333}
.alert{padding:12px;border-radius:5px;margin-bottom:15px;display:none}
.alert-success{background:#c8e6c9;color:#2e7d32;border:1px solid #a5d6a7}
.alert-error{background:#ffcdd2;color:#c62828;border:1px solid #ef9a9a}
</style>
</head>
<body>
<div class="header">
<h1>🎓 Hệ thống Quản lý Sinh viên</h1>
<div class="user-info">
<span>Xin chào, <strong>{{ user_name }}</strong></span>
<a href="/logout" class="logout-btn">Đăng xuất</a>
</div>
</div>
<div class="container">
<div class="tabs">
<div class="tab active" onclick="switchTab('students')">👨‍🎓 Quản lý Sinh viên</div>
<div class="tab" onclick="switchTab('classes')">🏫 Quản lý Lớp học</div>
<div class="tab" onclick="switchTab('subjects')">📚 Quản lý Môn học</div>
</div>
<div class="content">
<div id="alert"></div>

<!-- SINH VIÊN -->
<div id="students-content" class="tab-content active">
<h2>Quản lý Sinh viên</h2>
<button class="btn" onclick="openModal('student')">➕ Thêm sinh viên</button>
<table id="students-table">
<thead>
<tr>
<th>Mã SV</th>
<th>Họ và tên</th>
<th>Lớp</th>
<th>Khoa</th>
<th>Ngày sinh</th>
<th>Khóa học</th>
<th>Trạng thái</th>
<th>Thao tác</th>
</tr>
</thead>
<tbody></tbody>
</table>
</div>

<!-- LỚP HỌC -->
<div id="classes-content" class="tab-content">
<h2>Quản lý Lớp học</h2>
<button class="btn" onclick="openModal('class')">➕ Thêm lớp học</button>
<table id="classes-table">
<thead>
<tr>
<th>Mã lớp</th>
<th>Tên lớp</th>
<th>Mã khoa</th>
<th>Số tiết lý thuyết</th>
<th>Số tiết thực hành</th>
<th>Thao tác</th>
</tr>
</thead>
<tbody></tbody>
</table>
</div>

<!-- MÔN HỌC -->
<div id="subjects-content" class="tab-content">
<h2>Quản lý Môn học</h2>
<button class="btn" onclick="openModal('subject')">➕ Thêm môn học</button>
<table id="subjects-table">
<thead>
<tr>
<th>Mã môn</th>
<th>Tên môn học</th>
<th>Số tín chỉ</th>
<th>Khoa</th>
<th>Thao tác</th>
</tr>
</thead>
<tbody></tbody>
</table>
</div>

</div>
</div>

<!-- MODAL -->
<div id="modal" class="modal">
<div class="modal-content">
<div class="modal-header">
<h3 id="modal-title">Thêm mới</h3>
<span class="close" onclick="closeModal()">&times;</span>
</div>
<form id="modal-form"></form>
</div>
</div>

<script>
let data={},editId=null,curType=null;

async function loadData(){
try{
const[students,classes,subjects]=await Promise.all([
fetch('/api/students').then(r=>r.json()),
fetch('/api/classes').then(r=>r.json()),
fetch('/api/subjects').then(r=>r.json())
]);
data={students,classes,subjects};
renderTables();
}catch(e){
showAlert('Lỗi khi tải dữ liệu: '+e.message,'error');
}
}

function renderTables(){
renderStudents();
renderClasses();
renderSubjects();
}

function renderStudents(){
const tbody=document.querySelector('#students-table tbody');
tbody.innerHTML=data.students.map(s=>`
<tr>
<td>${s.student_code||''}</td>
<td>${s.full_name||''}</td>
<td>${s.class_name||''}</td>
<td>${s.department||''}</td>
<td>${s.birth_date||''}</td>
<td>${s.course||''}</td>
<td>${s.status==='active'?'<span style="color:#43a047">Đang học</span>':'<span style="color:#e53935">Nghỉ học</span>'}</td>
<td>
<button class="btn btn-success" onclick="editItem('student','${s.id}')">Sửa</button>
<button class="btn btn-danger" onclick="deleteItem('student','${s.id}')">Xóa</button>
</td>
</tr>
`).join('');
}

function renderClasses(){
const tbody=document.querySelector('#classes-table tbody');
tbody.innerHTML=data.classes.map(c=>`
<tr>
<td>${c.class_code||''}</td>
<td>${c.class_name||''}</td>
<td>${c.department_code||''}</td>
<td>${c.theory_hours||0}</td>
<td>${c.practice_hours||0}</td>
<td>
<button class="btn btn-success" onclick="editItem('class','${c.id}')">Sửa</button>
<button class="btn btn-danger" onclick="deleteItem('class','${c.id}')">Xóa</button>
</td>
</tr>
`).join('');
}

function renderSubjects(){
const tbody=document.querySelector('#subjects-table tbody');
tbody.innerHTML=data.subjects.map(s=>`
<tr>
<td>${s.subject_code||''}</td>
<td>${s.subject_name||''}</td>
<td>${s.credits||0}</td>
<td>${s.department||''}</td>
<td>
<button class="btn btn-success" onclick="editItem('subject','${s.id}')">Sửa</button>
<button class="btn btn-danger" onclick="deleteItem('subject','${s.id}')">Xóa</button>
</td>
</tr>
`).join('');
}

function switchTab(tab){
document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));
document.querySelectorAll('.tab-content').forEach(c=>c.classList.remove('active'));
event.target.classList.add('active');
document.getElementById(tab+'-content').classList.add('active');
}

function openModal(type){
curType=type;
editId=null;
let form='',title='';

if(type==='student'){
title='Thêm sinh viên';
form=`
<div class="form-group"><label>Mã sinh viên *</label><input name="student_code" required></div>
<div class="form-group"><label>Họ và tên *</label><input name="full_name" required></div>
<div class="form-group"><label>Lớp</label><input name="class_name"></div>
<div class="form-group"><label>Môn học</label><input name="subject"></div>
<div class="form-group"><label>Khoa</label><input name="department"></div>
<div class="form-group"><label>Ngày sinh</label><input type="date" name="birth_date"></div>
<div class="form-group">
<label>Trạng thái *</label>
<select name="status" required>
<option value="active">Đang học</option>
<option value="inactive">Nghỉ học</option>
</select>
</div>
<div class="form-group"><label>Khóa học</label><input name="course" placeholder="Ví dụ: 2020-2024"></div>
<button type="submit" class="btn">Lưu</button>
<button type="button" class="btn btn-secondary" onclick="closeModal()">Hủy</button>
`;
}else if(type==='class'){
title='Thêm lớp học';
form=`
<div class="form-group"><label>Mã lớp *</label><input name="class_code" required></div>
<div class="form-group"><label>Tên lớp *</label><input name="class_name" required></div>
<div class="form-group"><label>Mã khoa</label><input name="department_code"></div>
<div class="form-group"><label>Số tiết lý thuyết</label><input type="number" name="theory_hours" value="0"></div>
<div class="form-group"><label>Số tiết thực hành</label><input type="number" name="practice_hours" value="0"></div>
<button type="submit" class="btn">Lưu</button>
<button type="button" class="btn btn-secondary" onclick="closeModal()">Hủy</button>
`;
}else if(type==='subject'){
title='Thêm môn học';
form=`
<div class="form-group"><label>Mã môn *</label><input name="subject_code" required></div>
<div class="form-group"><label>Tên môn học *</label><input name="subject_name" required></div>
<div class="form-group"><label>Số tín chỉ</label><input type="number" name="credits" value="0"></div>
<div class="form-group"><label>Khoa</label><input name="department"></div>
<button type="submit" class="btn">Lưu</button>
<button type="button" class="btn btn-secondary" onclick="closeModal()">Hủy</button>
`;
}

document.getElementById('modal-title').textContent=title;
document.getElementById('modal-form').innerHTML=form;
document.getElementById('modal-form').onsubmit=handleSubmit;
document.getElementById('modal').style.display='block';
}

function editItem(type,id){
curType=type;
editId=id;
let item;

if(type==='student')item=data.students.find(s=>s.id===id);
else if(type==='class')item=data.classes.find(c=>c.id===id);
else if(type==='subject')item=data.subjects.find(s=>s.id===id);

openModal(type);
document.getElementById('modal-title').textContent='Chỉnh sửa';

Object.keys(item).forEach(k=>{
const inp=document.querySelector(`[name="${k}"]`);
if(inp)inp.value=item[k]||'';
});
}

async function deleteItem(type,id){
if(!confirm('Bạn có chắc chắn muốn xóa?'))return;
try{
const endpoint=type==='student'?'students':type==='class'?'classes':'subjects';
const res=await fetch(`/api/${endpoint}/${id}`,{method:'DELETE'});
if(res.ok){
showAlert('Xóa thành công!','success');
loadData();
}
}catch(e){
showAlert('Lỗi: '+e.message,'error');
}
}

async function handleSubmit(e){
e.preventDefault();
const fd=new FormData(e.target);
const obj={};
fd.forEach((v,k)=>obj[k]=v);

try{
const endpoint=curType==='student'?'students':curType==='class'?'classes':'subjects';
const method=editId?'PUT':'POST';
const url=editId?`/api/${endpoint}/${editId}`:`/api/${endpoint}`;

const res=await fetch(url,{
method,
headers:{'Content-Type':'application/json'},
body:JSON.stringify(obj)
});

if(res.ok){
showAlert(editId?'Cập nhật thành công!':'Thêm mới thành công!','success');
closeModal();
loadData();
}
}catch(e){
showAlert('Lỗi: '+e.message,'error');
}
}

function closeModal(){
document.getElementById('modal').style.display='none';
}

function showAlert(msg,type){
const alert=document.getElementById('alert');
alert.className='alert alert-'+(type==='error'?'error':'success');
alert.textContent=msg;
alert.style.display='block';
setTimeout(()=>alert.style.display='none',3000);
}

loadData();
</script>
</body>
</html>"""

if __name__ == '__main__':
    print("=" * 60)
    print("Server Web đang chạy tại http://localhost:5002")
    print("=" * 60)
    app.run(port=5002, debug=True)