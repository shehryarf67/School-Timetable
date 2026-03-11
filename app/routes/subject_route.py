from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import or_
from forms import SubjectForm
from ..models import db, Subject, Teacher

bp = Blueprint('subject_route', __name__)


@bp.route('/subjects', methods=['GET', 'POST'])
def show_subjects():
    form = SubjectForm()
    form.teacher_ids.choices = [(t.id, t.name) for t in Teacher.query.order_by(Teacher.name.asc())]

    per_page = 5
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    sort = request.args.get('sort', 'id')
    dir_ = request.args.get('dir', 'asc')

    query = Subject.query.outerjoin(Subject.teachers)
    if search:
        like = f"%{search}%"
        query = query.filter(or_(Subject.name.ilike(like), Teacher.name.ilike(like)))

    sort_map = {
        'id': Subject.id,
        'name': Subject.name,
    }
    sort_col = sort_map.get(sort, Subject.id)

    if dir_ == 'desc':
        query = query.order_by(sort_col.desc())
    else:
        query = query.order_by(sort_col.asc())

    if form.validate_on_submit():
        subject = Subject(name=form.name.data)
        for tid in form.teacher_ids.data:
            t = Teacher.query.get(tid)
            if t:
                subject.teachers.append(t)
        db.session.add(subject)
        db.session.commit()
        flash("Subject added successfully!", "success")
        total = db.session.query(Subject.id).distinct().count()
        last_page = (total + per_page - 1) // per_page
        return redirect(url_for('subject_route.show_subjects', page=last_page, search=search or None, sort=sort, dir=dir_))

    subjects = query.distinct(Subject.id).paginate(page=page, per_page=per_page, error_out=False)

    return render_template('subjects_list.html', subjects=subjects, form=form, search=search, sort=sort, dir=dir_)

@bp.route('/update_subject/<int:id>', methods=['GET', 'POST'])
def update_subject(id):
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)

    subject = Subject.query.get_or_404(id)
    form = SubjectForm(obj=subject)
    form.teacher_ids.choices = [(t.id, t.name) for t in Teacher.query.order_by(Teacher.name.asc())]
    form.teacher_ids.data = [t.id for t in subject.teachers]

    if form.validate_on_submit():
        subject.name = form.name.data
        subject.teachers = [Teacher.query.get(tid) for tid in form.teacher_ids.data]
        db.session.commit()
        return redirect(url_for('subject_route.show_subjects', page=page, search=search or None))

    return render_template('edit_subject.html', form=form, subject=subject, page=page, search=search)

@bp.route('/delete_subject/<int:id>')
def delete_subject(id):
    subject = Subject.query.get_or_404(id)
    for cls in subject.classes:
        cls.subjects.remove(subject)
    db.session.delete(subject)
    db.session.commit()
    return redirect(url_for('subject_route.show_subjects'))