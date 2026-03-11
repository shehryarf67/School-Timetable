from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView
from ..models import db, Teacher, Subject, SchoolClass, TimeSlot


def create_app():
    app = Flask(__name__)
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(basedir, '..', 'TimetableDatabase.db')}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'a3c1e6b9f4f94d7e8b7e7d342c3b2a13'


    from ..models import populate_time_slots
    with app.app_context():
        db.create_all()
        populate_time_slots()
        admin = Admin(app, name='Admin Panel', template_mode='bootstrap4')  
        admin.add_view(ModelView(Teacher, db.session))
        admin.add_view(ModelView(Subject, db.session))
        admin.add_view(ModelView(SchoolClass, db.session))
        admin.add_view(ModelView(TimeSlot, db.session))
        db.init_app(app)

    from ..routes import home_route, teacher_route, subject_route, class_routes
    app.register_blueprint(home_route.bp)
    app.register_blueprint(teacher_route.bp)
    app.register_blueprint(subject_route.bp)
    app.register_blueprint(class_routes.bp)

    return app