from app import app, db, Course

with app.app_context():
    # Total courses
    total = Course.query.count()
    
    # Active courses
    active = Course.query.filter_by(isActive=True).count()
    
    # Inactive courses
    inactive = Course.query.filter_by(isActive=False).count()
    
    # Average price
    avg_price = db.session.query(db.func.avg(Course.price)).scalar()
    
    # Most expensive course
    most_expensive = Course.query.order_by(Course.price.desc()).first()
    
    # Cheapest course
    cheapest = Course.query.order_by(Course.price.asc()).first()
    
    # Print stats
    print("=" * 60)
    print("DATABASE STATISTICS")
    print("=" * 60)
    print(f"Total Courses: {total}")
    print(f"Active Courses: {active}")
    print(f"Inactive Courses: {inactive}")
    print(f"Average Price: ${avg_price:.2f}" if avg_price else "N/A")
    
    if most_expensive:
        print(f"\nMost Expensive: {most_expensive.title} - ${most_expensive.price}")
    
    if cheapest:
        print(f"Cheapest: {cheapest.title} - ${cheapest.price}")
    
    print("=" * 60)