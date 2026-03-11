from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import time
import os

app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(basedir, 'TimetableDatabase.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Used for making many to many relationship
class_subject = db.Table('class_subject',
    db.Column('class_id', db.Integer, db.ForeignKey('school_class.id')),
    db.Column('subject_id', db.Integer, db.ForeignKey('subject.id'))
)

class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True)
    subjects = db.relationship('Subject', backref='teacher', lazy=True)

class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teacher.id'), nullable=False)
    classes = db.relationship('SchoolClass', secondary=class_subject, back_populates='subjects')

class SchoolClass(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    room = db.Column(db.String(20))
    subjects = db.relationship('Subject', secondary=class_subject, back_populates='classes')
    timeslot = db.relationship('TimeSlot', backref='school_class', uselist=False)
    
class TimeSlot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('school_class.id'), unique=True)

def populate_time_slots():
    existing_slots = TimeSlot.query.all()
    if not existing_slots: 
        times = [(9, 10), (10, 11), (11, 12), (12, 13), (13, 14)]
        for start, end in times:
            slot = TimeSlot(start_time=time(start, 0), end_time=time(end, 0))
            db.session.add(slot)
        db.session.commit()

with app.app_context():
    db.create_all()
    populate_time_slots()

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/timetable')
def view_timetable():
    classes = SchoolClass.query.all()
    return render_template('timetable.html', classes=classes)

@app.route('/teachers', methods=['GET', 'POST'])
def show_teachers():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        if name and email:
            new_teacher = Teacher(name=name, email=email)
            db.session.add(new_teacher)
            db.session.commit()
            return redirect(url_for('show_teachers'))
    
    teachers = Teacher.query.all()
    return render_template('teachers_list.html', teachers=teachers)


@app.route('/subjects', methods=['GET', 'POST'])
def show_subjects():
    teachers = Teacher.query.all()

    if request.method == 'POST':
        name = request.form['name']
        teacher_id = request.form['teacher_id']
        if name and teacher_id:
            new_subject = Subject(name=name, teacher_id=int(teacher_id))
            db.session.add(new_subject)
            db.session.commit()
            return redirect(url_for('show_subjects'))

    subjects = Subject.query.all()
    return render_template('subjects_list.html', subjects=subjects, teachers=teachers)

@app.route('/classes', methods=['GET', 'POST'])
def show_classes():
    subjects = Subject.query.all()
    slots = TimeSlot.query.filter_by(class_id=None).all()

    if request.method == 'POST':
        name = request.form['name']
        room = request.form['room']
        selected_subjects = request.form.getlist('subject_ids')
        slot_id = request.form['slot_id']

        if name and slot_id:
            new_class = SchoolClass(name=name, room=room)
            for subject_id in selected_subjects:
                subject = Subject.query.get(int(subject_id))
                new_class.subjects.append(subject)
            db.session.add(new_class)
            db.session.commit()

            slot = TimeSlot.query.get(int(slot_id))
            slot.class_id = new_class.id
            db.session.commit()

            return redirect(url_for('show_classes'))

    classes = SchoolClass.query.all()
    return render_template('classes_list.html', classes=classes, subjects=subjects, slots=slots)


@app.route('/update_teacher/<int:id>', methods=['GET', 'POST'])
def update_teacher(id):
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        teacher = Teacher.query.filter_by(id=id).first()
        teacher.name = name
        teacher.email = email
        db.session.commit()
        return redirect(url_for('show_teachers'))

    teacher = Teacher.query.filter_by(id=id).first()
    return render_template('edit_teacher.html', teacher=teacher)


@app.route('/delete_teacher/<int:id>')
def delete_teacher(id):
    teacher = Teacher.query.filter_by(id=id).first()

    if teacher:
        subjects = Subject.query.filter_by(teacher_id=teacher.id).all()
        for subject in subjects:
            for cls in subject.classes:
                cls.subjects.remove(subject)

            db.session.delete(subject)

        db.session.delete(teacher)
        db.session.commit()

    return redirect(url_for('show_teachers'))


@app.route('/update_subject/<int:id>', methods=['GET', 'POST'])
def update_subject(id):
    subject = Subject.query.filter_by(id=id).first()
    teachers = Teacher.query.all()

    if request.method == 'POST':
        subject.name = request.form['name']
        teacher_id = request.form.get('teacher_id')

        if teacher_id:
            subject.teacher_id = int(teacher_id)
            db.session.commit()
            return redirect(url_for('show_subjects'))
        else:
            return "Error: Teacher must be selected"

    return render_template('edit_subject.html', subject=subject, teachers=teachers)


@app.route('/delete_subject/<int:id>')
def delete_subject(id):
    subject = Subject.query.filter_by(id=id).first()

    if subject:
        for cls in subject.classes:
            cls.subjects.remove(subject)

        db.session.delete(subject)
        db.session.commit()

    return redirect(url_for('show_subjects'))


@app.route('/update_class/<int:id>', methods=['GET', 'POST'])
def update_class(id):
    class_ = SchoolClass.query.filter_by(id=id).first()
    subjects = Subject.query.all()
    slots = TimeSlot.query.filter((TimeSlot.class_id == None) | (TimeSlot.class_id == id)).all()

    if request.method == 'POST':
        class_.name = request.form['name']
        class_.room = request.form['room']
        selected_subjects = request.form.getlist('subject_ids')
        slot_id = request.form['slot_id']

        class_.subjects = []
        for subject_id in selected_subjects:
            subject = Subject.query.get(int(subject_id))
            class_.subjects.append(subject)

        previous_slot = TimeSlot.query.filter_by(class_id=class_.id).first()
        if previous_slot and str(previous_slot.id) != slot_id:
            previous_slot.class_id = None

        new_slot = TimeSlot.query.get(int(slot_id))
        new_slot.class_id = class_.id

        db.session.commit()
        return redirect(url_for('show_classes'))

    return render_template('edit_class.html', class_=class_, subjects=subjects, slots=slots)
    

@app.route('/delete_class/<int:id>')
def delete_class(id):
    cls = SchoolClass.query.filter_by(id=id).first()

    if cls:
        cls.subjects.clear()
        db.session.delete(cls)
        db.session.commit()

    return redirect(url_for('show_classes'))


if __name__ == '__main__':
    app.run(debug=True)

# Post data through flask forms
