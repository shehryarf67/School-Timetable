from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import or_
from forms import TeacherForm
from ..models import db, Teacher, Subject

bp = Blueprint('teacher_route', __name__)


@bp.route('/teachers', methods=['GET', 'POST'])
def show_teachers():
    form = TeacherForm()
    per_page = 5
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    sort = request.args.get('sort', 'id') 
    dir_ = request.args.get('dir', 'asc')

    query = Teacher.query
    if search:
        like = f"%{search}%"
        query = query.filter(or_(Teacher.name.ilike(like),
                                 Teacher.email.ilike(like)))

    sort_map = {
        'id': Teacher.id,
        'name': Teacher.name,
        'email': Teacher.email,
    }
    sort_col = sort_map.get(sort, Teacher.id)

    if dir_ == 'desc':
        query = query.order_by(sort_col.desc())
    else:
        query = query.order_by(sort_col.asc())

    if form.validate_on_submit():
        new_teacher = Teacher(name=form.name.data, email=form.email.data)
        db.session.add(new_teacher)
        db.session.commit()
        flash("Teacher added successfully!", "success")
        total = query.count() 
        last_page = (total + per_page - 1) // per_page
        return redirect(url_for('teacher_route.show_teachers', page=last_page, search=search or None, sort=sort, dir_=dir_))

    teachers = query.paginate(page=page, per_page=per_page, error_out=False)
    selected_country = "Pakistan"
    selected_region = "Punjab"
    selected_district = "Lahore"

    return render_template('teachers_list.html', form=form, teachers=teachers, search=search, sort=sort, dir_=dir_, selected_country=selected_country, selected_region=selected_region, selected_district=selected_district)

@bp.route('/update_teacher/<int:id>', methods=['GET', 'POST'])
def update_teacher(id):
    teacher = Teacher.query.get_or_404(id)
    form = TeacherForm(obj=teacher)
    if form.validate_on_submit():
        teacher.name = form.name.data
        teacher.email = form.email.data
        db.session.commit()
        return redirect(url_for('teacher_route.show_teachers'))
    return render_template('edit_teacher.html', form=form, teacher=teacher)

@bp.route('/delete_teacher/<int:id>')
def delete_teacher(id):
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)

    teacher = Teacher.query.get(id)
    if teacher:
        for s in list(teacher.subjects):
            s.teachers.remove(teacher)
        db.session.delete(teacher)
        db.session.commit()
    return redirect(url_for('teacher_route.show_teachers'))
