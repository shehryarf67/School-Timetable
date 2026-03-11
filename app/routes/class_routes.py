from flask import Blueprint, render_template, request, redirect, url_for, flash
from ..models import db, SchoolClass, Subject, TimeSlot
from forms import ClassForm

bp = Blueprint('class_routes', __name__)

@bp.route('/classes', methods=['GET', 'POST'])
def show_classes():
    per_page = 5
    page = request.args.get('page', 1, type=int)

    sort = request.args.get('sort', 'id')
    dir_ = request.args.get('dir', 'asc')

    form = ClassForm()
    form.subject_ids.choices = [(s.id, s.name) for s in Subject.query.order_by(Subject.name.asc())]
    form.slot_id.choices = [(s.id, f"{s.start_time.strftime('%H:%M')} - {s.end_time.strftime('%H:%M')}") 
                            for s in TimeSlot.query.filter_by(class_id=None).order_by(TimeSlot.start_time.asc())]

    sort_map = {
        'id':   SchoolClass.id,
        'name': SchoolClass.name,
        'room': SchoolClass.room,
    }
    sort_col = sort_map.get(sort, SchoolClass.id)

    base_query = SchoolClass.query.order_by(
        sort_col.desc() if dir_ == 'desc' else sort_col.asc()
    )

    if form.validate_on_submit():
        new_class = SchoolClass(name=form.name.data, room=form.room.data)

        for subject_id in form.subject_ids.data:
            subject = Subject.query.get(subject_id)
            if subject:
                new_class.subjects.append(subject)

        db.session.add(new_class)
        db.session.commit()
        flash("Teacher added successfully!", "success")

        slot = TimeSlot.query.get(form.slot_id.data)
        if slot:
            slot.class_id = new_class.id
            db.session.commit()

        total = SchoolClass.query.count()
        last_page = (total + per_page - 1) // per_page
        return redirect(url_for('class_routes.show_classes', page=last_page, sort=sort, dir=dir_)) 

    classes = base_query.paginate(page=page, per_page=per_page, error_out=False)

    return render_template('classes_list.html', classes=classes, form=form, sort=sort, dir=dir_)

@bp.route('/update_class/<int:id>', methods=['GET', 'POST'])
def update_class(id):
    class_ = SchoolClass.query.get_or_404(id)
    form = ClassForm(obj=class_)

    form.subject_ids.choices = [(s.id, s.name) for s in Subject.query.order_by(Subject.name.asc())]
    form.slot_id.choices = [(s.id, f"{s.start_time.strftime('%H:%M')} - {s.end_time.strftime('%H:%M')}") 
                            for s in TimeSlot.query.filter((TimeSlot.class_id == None) | (TimeSlot.class_id == id))
                                                 .order_by(TimeSlot.start_time.asc())]
    
    form.subject_ids.data = [s.id for s in class_.subjects]
    current_slot = TimeSlot.query.filter_by(class_id=class_.id).first()
    if current_slot:
        form.slot_id.data = current_slot.id

    if form.validate_on_submit():
        class_.name = form.name.data
        class_.room = form.room.data
        class_.subjects = [Subject.query.get(sid) for sid in form.subject_ids.data]

        previous_slot = TimeSlot.query.filter_by(class_id=class_.id).first()
        if previous_slot and previous_slot.id != form.slot_id.data:
            previous_slot.class_id = None

        new_slot = TimeSlot.query.get(form.slot_id.data)
        new_slot.class_id = class_.id

        db.session.commit()
        return redirect(url_for('class_routes.show_classes'))

    return render_template('edit_class.html', form=form, class_=class_)

@bp.route('/delete_class/<int:id>')
def delete_class(id):
    cls = SchoolClass.query.get_or_404(id)
    cls.subjects.clear()
    db.session.delete(cls)
    db.session.commit()
    return redirect(url_for('class_routes.show_classes'))
