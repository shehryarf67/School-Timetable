from flask import Blueprint, render_template
from ..models import SchoolClass

bp = Blueprint('home_route', __name__)

@bp.route('/')
def home():
    return render_template('home.html')

@bp.route('/timetable')
def view_timetable():
    classes = SchoolClass.query.all()
    return render_template('timetable.html', classes=classes)