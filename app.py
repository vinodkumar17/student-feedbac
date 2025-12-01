from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'feedback.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_name = db.Column(db.String(120), nullable=False)
    course = db.Column(db.String(120), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comments = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'student_name': self.student_name,
            'course': self.course,
            'rating': self.rating,
            'comments': self.comments,
            'created_at': self.created_at.isoformat()
        }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/submit', methods=['GET', 'POST'])
def submit_feedback():
    if request.method == 'POST':
        data = request.form
        name = data.get('name')
        course = data.get('course')
        rating = int(data.get('rating') or 0)
        comments = data.get('comments')

        if not name or not course or rating <= 0:
            return render_template('submit.html', error='Please fill all required fields', form=data)

        fb = Feedback(student_name=name, course=course, rating=rating, comments=comments)
        db.session.add(fb)
        db.session.commit()
        return redirect(url_for('thank_you'))

    return render_template('submit.html')

@app.route('/thank-you')
def thank_you():
    return render_template('index.html', success='Feedback submitted successfully')

@app.route('/view')
def view_feedback():
    feedbacks = Feedback.query.order_by(Feedback.created_at.desc()).all()
    return render_template('view.html', feedbacks=feedbacks)

@app.route('/api/feedbacks')
def api_feedbacks():
    feedbacks = Feedback.query.order_by(Feedback.created_at.desc()).all()
    return jsonify([f.to_dict() for f in feedbacks])

if __name__ == '__main__':
    if not os.path.exists(os.path.join(BASE_DIR, 'feedback.db')):
        with app.app_context():
            db.create_all()
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=True)
