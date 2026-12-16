#!/usr/bin/env python3
from pathlib import Path
import shutil, sys, time
ROOT=Path.cwd()
if not (ROOT/'main.py').exists() or not (ROOT/'sea-frontend/src/App.jsx').exists():
 print('Run from SEA project root'); sys.exit(2)
def backup(rel):
 p=ROOT/rel
 if p.exists():
  q=p.with_name(p.name+'.sea-mega-backup-'+time.strftime('%Y%m%d_%H%M%S'))
  shutil.copy2(p,q); print('Backup:',q)
# auth
backup('auth/routes.py')
p=ROOT/'auth/routes.py'; a=p.read_text()
if 'SEA_STUDENT_FIRST_LOGIN_PATCH' not in a:
 a=a.replace('from main import SessionLocal, get_db, Teacher','from main import SessionLocal, get_db, Teacher, Student  # SEA_STUDENT_FIRST_LOGIN_PATCH')
 old='''                db.add(user)
                db.commit()
                db.refresh(user)

    if not user or not verify_password(data.password, user.password_hash):'''
 new='''                db.add(user)
                db.commit()
                db.refresh(user)

    # Student first login: existing admission number is username and temporary password.
    if not user:
        student = db.query(Student).filter(Student.admission_number.ilike(username)).first()
        if student:
            user = db.query(User).filter(User.student_id == student.id).first()
            if not user:
                email = f"{username}@students.sea.local"
                if db.query(User).filter(User.email == email).first():
                    raise HTTPException(status_code=409, detail="Student account setup needs administrator assistance.")
                user = User(username=student.admission_number.strip().lower(), email=email,
                    password_hash=hash_password(student.admission_number), role="student",
                    status="approved", student_id=student.id, is_active=True)
                db.add(user); db.commit(); db.refresh(user)

    if not user or not verify_password(data.password, user.password_hash):'''
 if old not in a: raise RuntimeError('Could not find auth login insertion anchor')
 a=a.replace(old,new,1)
 old2='''    token_id = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=SESSION_HOURS)'''
 new2='''    if user.student_id:
        student = db.query(Student).filter(Student.id == user.student_id).first()
        if student and data.password.casefold() == student.admission_number.casefold():
            return {"message": "Your temporary password must be changed.", "requires_password_change": True, "user": user_data(user)}

    token_id = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=SESSION_HOURS)'''
 if old2 not in a: raise RuntimeError('Could not find auth session anchor')
 a=a.replace(old2,new2,1)
 a += '''

@router.post("/student/change-password")
def student_change_password(data: ChangePasswordRequest, db: Session = Depends(get_db)):
    username = data.username.strip().lower()
    user = db.query(User).filter(User.username == username, User.student_id.isnot(None),
        User.is_active == True, User.status == "approved").first()
    if not user or not verify_password(data.current_password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid admission number or temporary password.")
    student = db.query(Student).filter(Student.id == user.student_id).first()
    if not student: raise HTTPException(status_code=404, detail="Student record not found.")
    if data.current_password.casefold() != student.admission_number.casefold():
        raise HTTPException(status_code=403, detail="Temporary password already replaced. Sign in normally.")
    password=data.new_password
    if not (len(password)>=8 and any(c.isupper() for c in password) and any(c.islower() for c in password)
        and any(c.isdigit() for c in password) and any(not c.isalnum() for c in password)):
        raise HTTPException(status_code=400, detail="Use at least 8 characters with uppercase, lowercase, a number and a special character.")
    if password.casefold()==student.admission_number.casefold():
        raise HTTPException(status_code=400, detail="New password must differ from admission number.")
    user.password_hash=hash_password(password); db.commit()
    return {"message":"Password updated successfully. Please sign in using your new password."}
'''
 p.write_text(a)
# backend student scoped dashboard
backup('main.py'); p=ROOT/'main.py'; m=p.read_text()
if 'SEA_STUDENT_DASHBOARD_API' not in m:
 m += '''

# SEA_STUDENT_DASHBOARD_API
@app.get("/student/me/dashboard")
def student_dashboard_data(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "student" or not current_user.student_id:
        raise HTTPException(status_code=403, detail="Student access required.")
    student=db.get(Student,current_user.student_id)
    if not student: raise HTTPException(status_code=404, detail="Student record not found.")
    school_class=db.get(SchoolClass,student.class_id) if student.class_id else None
    subjects=[]
    if student.class_id:
        rows=(db.query(Subject).join(TeacherAssignment,TeacherAssignment.subject_id==Subject.id)
            .filter(TeacherAssignment.class_id==student.class_id).distinct().order_by(Subject.subject_name).all())
        subjects=[{"id":s.id,"subject_name":s.subject_name,"subject_code":s.subject_code,"average":None} for s in rows]
    examinations=[]
    if student.class_id:
        rows=(db.query(Examination).join(ExaminationClassLink,ExaminationClassLink.examination_id==Examination.id)
            .filter(ExaminationClassLink.class_id==student.class_id,
                Examination.status.in_(["published","PUBLISHED","approved","APPROVED"]))
            .order_by(Examination.start_date).all())
        examinations=[{"id":e.id,"exam_name":e.exam_name,"exam_type":e.exam_type,"academic_year":e.academic_year,
            "term":e.term,"start_date":e.start_date.isoformat(),"end_date":e.end_date.isoformat(),"status":e.status} for e in rows]
    timetable={"published":False,"academic_year":None,"entries":[]}
    try:
        from timetable_engine import TimetableSchedule, _schedule_payload
        record=(db.query(TimetableSchedule).filter(TimetableSchedule.status=="PUBLISHED")
            .order_by(TimetableSchedule.created_at.desc()).first())
        if record:
            payload=_schedule_payload(db,record)
            entries=payload.get("entries",[])
            entries=[x for x in entries if student.class_id is not None and
                str(x.get("class_id",x.get("school_class_id","")))==str(student.class_id)]
            timetable={"published":True,"academic_year":record.academic_year,"entries":entries}
    except Exception:
        pass
    return {"student":{"id":student.id,"full_name":student.full_name,"admission_number":student.admission_number,
        "class_id":student.class_id,"class_name":school_class.class_name if school_class else None,
        "academic_year":school_class.academic_year if school_class else None,"photo_path":student.photo_path},
        "subjects":subjects,"examinations":examinations,"timetable":timetable,
        "attendance":{"percentage":None,"message":"Student-specific attendance records are not yet available."}}
'''
 p.write_text(m)
# frontend auth + route
backup('sea-frontend/src/App.jsx'); p=ROOT/'sea-frontend/src/App.jsx'; a=p.read_text()
if 'import StudentDashboard from "./components/StudentDashboard";' not in a:
 a=a.replace('import TeacherDashboard from "./components/TeacherDashboard";','import TeacherDashboard from "./components/TeacherDashboard";\nimport StudentDashboard from "./components/StudentDashboard";',1)
if 'const [activationRole, setActivationRole]' not in a:
 a=a.replace('const [mustChangePassword, setMustChangePassword] = useState(false);','const [mustChangePassword, setMustChangePassword] = useState(false);\n  const [activationRole, setActivationRole] = useState("teacher");',1)
 a=a.replace('const endpoint = mustChangePassword\n        ? "/auth/teacher/change-password"','const endpoint = mustChangePassword\n        ? (activationRole === "student" ? "/auth/student/change-password" : "/auth/teacher/change-password")',1)
 a=a.replace('setTemporaryPassword(password);\n        setMustChangePassword(true);','setTemporaryPassword(password);\n        setActivationRole(result.user?.role || "teacher");\n        setMustChangePassword(true);',1)
 a=a.replace('Choose a personal password before entering your teacher workspace.','Choose a personal password before entering your SEA workspace.',1)
if 'String(currentUser.role || "").toLowerCase() === "student"' not in a:
 marker='  if (String(currentUser.role || "").toLowerCase() === "teacher") {'
 branch='''  if (String(currentUser.role || "").toLowerCase() === "student") {
    return <StudentDashboard currentUser={currentUser} onLogout={handleLogout} />;
  }

'''
 if marker not in a: raise RuntimeError('Student dashboard route insertion point missing')
 a=a.replace(marker,branch+marker,1)
p.write_text(a)
# copy dashboard components from this patch folder
srcroot=Path(__file__).resolve().parent / "payload"
for rel in ['sea-frontend/src/components/StudentDashboard.jsx','sea-frontend/src/components/StudentDashboard.css']:
 src=srcroot/rel; dst=ROOT/rel; dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists(): backup(rel)
 shutil.copy2(src,dst)
print('SEA MEGA PATCH APPLIED. Restart backend and frontend.')
