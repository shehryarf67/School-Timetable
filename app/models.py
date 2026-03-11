from datetime import time
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class_subject = db.Table('class_subject',
    db.Column('class_id', db.Integer, db.ForeignKey('school_class.id')),
    db.Column('subject_id', db.Integer, db.ForeignKey('subject.id'))
)

subject_teacher = db.Table(
    'subject_teacher',
    db.Column('subject_id', db.Integer, db.ForeignKey('subject.id'), primary_key=True),
    db.Column('teacher_id', db.Integer, db.ForeignKey('teacher.id'), primary_key=True)
)

class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True)
    subjects = db.relationship('Subject', secondary=subject_teacher, back_populates='teachers')

class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    teachers = db.relationship('Teacher', secondary=subject_teacher, back_populates='subjects')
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