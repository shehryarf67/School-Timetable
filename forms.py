from flask_wtf import FlaskForm
from wtforms import StringField, SelectMultipleField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, Optional
from wtforms_sqlalchemy.fields import QuerySelectMultipleField

class SubjectForm(FlaskForm):
    name = StringField('Subject Name', validators=[DataRequired()])
    teacher_ids = SelectMultipleField('Teachers', coerce=int)
    submit = SubmitField('Save')

class TeacherForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Save')

class ClassForm(FlaskForm):
    name = StringField('Class Name', validators=[DataRequired()])
    room = StringField('Room', validators=[Optional()])
    subject_ids = SelectMultipleField('Subjects', coerce=int)
    slot_id = SelectField('Time Slot', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Save')