# Import libraries
import os
from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

# Create Flask app
app = Flask(__name__)

# Get absolute path for database
basedir = os.path.abspath(os.path.dirname(__file__))

# Configure database - Using absolute path
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "courses.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db = SQLAlchemy(app)

# ==========================================
# DATABASE MODEL
# ==========================================
class Course(db.Model):
    __tablename__ = 'course'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    isActive = db.Column(db.Boolean, default=True)
    author = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    discount = db.Column(db.Float, default=0.0)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'isActive': self.isActive,
            'author': self.author,
            'price': self.price,
            'discount': self.discount
        }
    
    def __repr__(self):
        return f'<Course {self.id}: {self.title}>'

# ==========================================
# WEB PAGES (HTML Templates)
# ==========================================

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/courses')
def view_courses():
    """View all courses page"""
    courses = Course.query.all()
    return render_template('courses.html', courses=courses)

@app.route('/courses/new')
def new_course_form():
    """Create course form page"""
    return render_template('create.html')

@app.route('/courses/edit/<int:id>')
def edit_course_form(id):
    """Edit course form page"""
    course = Course.query.get_or_404(id)
    return render_template('edit.html', course=course)

# ==========================================
# FORM SUBMISSIONS (from HTML forms)
# ==========================================

@app.route('/courses/create', methods=['POST'])
def create_course_form():
    """Handle course creation from web form"""
    try:
        title = request.form.get('title')
        description = request.form.get('description')
        author = request.form.get('author')
        price = request.form.get('price')
        isActive = request.form.get('isActive') == 'on'
        discount = request.form.get('discount', 0)
        
        new_course = Course(
            title=title,
            description=description,
            author=author,
            price=float(price),
            isActive=isActive,
            discount=float(discount)
        )
        
        db.session.add(new_course)
        db.session.commit()
        
        print(f"✅ Course created: ID={new_course.id}, Title={new_course.title}")
        
        return redirect(url_for('view_courses'))
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error creating course: {str(e)}")
        return f"Error: {str(e)}", 500

@app.route('/courses/update/<int:id>', methods=['POST'])
def update_course_form(id):
    """Handle course update from web form"""
    try:
        course = Course.query.get_or_404(id)
        
        course.title = request.form.get('title')
        course.description = request.form.get('description')
        course.author = request.form.get('author')
        course.price = float(request.form.get('price'))
        course.isActive = request.form.get('isActive') == 'on'
        course.discount = float(request.form.get('discount', 0))
        
        db.session.commit()
        
        print(f"✅ Course updated: ID={course.id}")
        
        return redirect(url_for('view_courses'))
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error updating course: {str(e)}")
        return f"Error: {str(e)}", 500

@app.route('/courses/delete/<int:id>')
def delete_course_web(id):
    """Handle course deletion from web"""
    try:
        course = Course.query.get_or_404(id)
        db.session.delete(course)
        db.session.commit()
        
        print(f"✅ Course deleted: ID={id}")
        
        return redirect(url_for('view_courses'))
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error deleting course: {str(e)}")
        return f"Error: {str(e)}", 500

# ==========================================
# API ENDPOINTS (JSON)
# ==========================================

@app.route('/api/courses', methods=['POST'])
def create_course():
    """API: Create new course"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('title'):
            return jsonify({'error': 'Title is required'}), 400
        if not data.get('description'):
            return jsonify({'error': 'Description is required'}), 400
        if not data.get('author'):
            return jsonify({'error': 'Author is required'}), 400
        if not data.get('price'):
            return jsonify({'error': 'Price is required'}), 400
        
        new_course = Course(
            title=data['title'],
            description=data['description'],
            author=data['author'],
            price=float(data['price']),
            isActive=data.get('isActive', True),
            discount=float(data.get('discount', 0.0))
        )
        
        db.session.add(new_course)
        db.session.commit()
        
        print(f"✅ API: Course created - ID={new_course.id}")
        
        return jsonify({
            'message': 'Course created successfully',
            'course': new_course.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ API Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/courses', methods=['GET'])
def get_all_courses():
    """API: Get all courses"""
    try:
        courses = Course.query.all()
        return jsonify({
            'count': len(courses),
            'courses': [course.to_dict() for course in courses]
        }), 200
    except Exception as e:
        print(f"❌ API Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/courses/<int:id>', methods=['GET'])
def get_one_course(id):
    """API: Get single course"""
    try:
        course = Course.query.get(id)
        if not course:
            return jsonify({'error': 'Course not found'}), 404
        return jsonify(course.to_dict()), 200
    except Exception as e:
        print(f"❌ API Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/courses/<int:id>', methods=['PUT'])
def update_course(id):
    """API: Update course"""
    try:
        course = Course.query.get(id)
        if not course:
            return jsonify({'error': 'Course not found'}), 404
        
        data = request.get_json()
        
        if 'title' in data:
            course.title = data['title']
        if 'description' in data:
            course.description = data['description']
        if 'author' in data:
            course.author = data['author']
        if 'price' in data:
            course.price = float(data['price'])
        if 'isActive' in data:
            course.isActive = data['isActive']
        if 'discount' in data:
            course.discount = float(data['discount'])
        
        db.session.commit()
        
        print(f"✅ API: Course updated - ID={id}")
        
        return jsonify({
            'message': 'Course updated successfully',
            'course': course.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ API Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/courses/<int:id>', methods=['DELETE'])
def delete_course(id):
    """API: Delete course"""
    try:
        course = Course.query.get(id)
        if not course:
            return jsonify({'error': 'Course not found'}), 404
        
        db.session.delete(course)
        db.session.commit()
        
        print(f"✅ API: Course deleted - ID={id}")
        
        return jsonify({
            'message': 'Course deleted successfully',
            'deleted_id': id
        }), 200
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ API Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

# ==========================================
# DATABASE INITIALIZATION
# ==========================================
def init_database():
    """Initialize database and create tables"""
    with app.app_context():
        db.create_all()
        
        # Print database info
        db_path = os.path.join(basedir, 'courses.db')
        print("\n" + "=" * 70)
        print("DATABASE INITIALIZED")
        print("=" * 70)
        print(f"📁 Database Location: {db_path}")
        print(f"📊 Database exists: {'✅ YES' if os.path.exists(db_path) else '❌ NO'}")
        
        # Count courses
        course_count = Course.query.count()
        print(f"📚 Total Courses: {course_count}")
        print("=" * 70)

# ==========================================
# RUN APPLICATION
# ==========================================
if __name__ == '__main__':
    # Initialize database
    init_database()
    
    # Print access URLs
    print("\n🌐 WEB INTERFACE:")
    print("   Home Page:    http://localhost:5000/")
    print("   All Courses:  http://localhost:5000/courses")
    print("   New Course:   http://localhost:5000/courses/new")
    
    print("\n📡 API ENDPOINTS:")
    print("   GET/POST      http://localhost:5000/api/courses")
    print("   GET/PUT/DEL   http://localhost:5000/api/courses/<id>")
    
    print("\n" + "=" * 70)
    print("🚀 Starting Flask server...")
    print("=" * 70 + "\n")
    
    # Run Flask app
    app.run(debug=True, port=5000)