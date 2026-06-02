from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Replace this in production with a strong secret key

db_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'database.db')


def get_db_connection():
    """Open a connection to the SQLite database."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the database table if it does not already exist."""
    with get_db_connection() as conn:
        conn.execute(
            '''
            CREATE TABLE IF NOT EXISTS persons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL
            )
            '''
        )
        conn.commit()


def categorize_age(age):
    """Return a simple ML-like classification for age."""
    return 'Adult' if age >= 18 else 'Minor'


# Initialize the database table when the app module is loaded.
init_db()


@app.route('/')
def index():
    """Show the dashboard and all person records."""
    try:
        with get_db_connection() as conn:
            people = conn.execute('SELECT * FROM persons ORDER BY id DESC').fetchall()

        persons = [
            {
                'id': person['id'],
                'name': person['name'],
                'age': person['age'],
                'category': categorize_age(person['age'])
            }
            for person in people
        ]

        total = len(persons)
        adults = sum(1 for person in persons if person['category'] == 'Adult')
        minors = total - adults

        return render_template('index.html', persons=persons, total=total, adults=adults, minors=minors)
    except Exception as ex:
        flash('Unable to load dashboard. Please try again.', 'error')
        return render_template('index.html', persons=[], total=0, adults=0, minors=0)


@app.route('/add', methods=['POST'])
def add_person():
    """Add a new person record to the database."""
    name = request.form.get('name', '').strip()
    age = request.form.get('age', '').strip()

    if not name or not age:
        flash('Name and age are required.', 'error')
        return redirect(url_for('index'))

    try:
        age_value = int(age)
        with get_db_connection() as conn:
            conn.execute('INSERT INTO persons (name, age) VALUES (?, ?)', (name, age_value))
            conn.commit()
        flash('Person added successfully!', 'success')
    except ValueError:
        flash('Age must be a number.', 'error')
    except Exception as ex:
        flash('There was a problem saving the person.', 'error')

    return redirect(url_for('index'))


@app.route('/edit/<int:person_id>')
def edit_person(person_id):
    """Show the update page for a person."""
    try:
        with get_db_connection() as conn:
            person = conn.execute('SELECT * FROM persons WHERE id = ?', (person_id,)).fetchone()

        if person is None:
            flash('Person not found.', 'error')
            return redirect(url_for('index'))

        return render_template('update.html', person=person)
    except Exception:
        flash('Unable to load edit page.', 'error')
        return redirect(url_for('index'))


@app.route('/update/<int:person_id>', methods=['POST'])
def update_person(person_id):
    """Update a person record in the database."""
    name = request.form.get('name', '').strip()
    age = request.form.get('age', '').strip()

    if not name or not age:
        flash('Name and age are required.', 'error')
        return redirect(url_for('edit_person', person_id=person_id))

    try:
        age_value = int(age)
        with get_db_connection() as conn:
            conn.execute('UPDATE persons SET name = ?, age = ? WHERE id = ?', (name, age_value, person_id))
            conn.commit()
        flash('Person updated successfully!', 'success')
    except ValueError:
        flash('Age must be a number.', 'error')
    except Exception:
        flash('Could not update the person. Please try again.', 'error')

    return redirect(url_for('index'))


@app.route('/delete/<int:person_id>', methods=['POST'])
def delete_person(person_id):
    """Delete a person record from the database."""
    try:
        with get_db_connection() as conn:
            conn.execute('DELETE FROM persons WHERE id = ?', (person_id,))
            conn.commit()
        flash('Person deleted successfully!', 'success')
    except Exception:
        flash('Unable to delete person. Please try again.', 'error')
    return redirect(url_for('index'))


# REST API ENDPOINTS
@app.route('/api/persons', methods=['GET'])
def api_get_persons():
    """Return all persons as JSON."""
    try:
        with get_db_connection() as conn:
            people = conn.execute('SELECT * FROM persons ORDER BY id DESC').fetchall()
        results = [
            {
                'id': person['id'],
                'name': person['name'],
                'age': person['age'],
                'category': categorize_age(person['age'])
            }
            for person in people
        ]
        return jsonify({'success': True, 'data': results})
    except Exception:
        return jsonify({'success': False, 'message': 'Could not fetch persons.'}), 500


@app.route('/api/add', methods=['POST'])
def api_add_person():
    """Add a person through the API."""
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    age = data.get('age')

    if not name or age is None:
        return jsonify({'success': False, 'message': 'Name and age are required.'}), 400

    try:
        age_value = int(age)
        with get_db_connection() as conn:
            conn.execute('INSERT INTO persons (name, age) VALUES (?, ?)', (name, age_value))
            conn.commit()
        return jsonify({'success': True, 'message': 'Person added successfully.'}), 201
    except ValueError:
        return jsonify({'success': False, 'message': 'Age must be a number.'}), 400
    except Exception:
        return jsonify({'success': False, 'message': 'Could not add person.'}), 500


@app.route('/api/update/<int:person_id>', methods=['PUT'])
def api_update_person(person_id):
    """Update a person through the API."""
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    age = data.get('age')

    if not name or age is None:
        return jsonify({'success': False, 'message': 'Name and age are required.'}), 400

    try:
        age_value = int(age)
        with get_db_connection() as conn:
            conn.execute('UPDATE persons SET name = ?, age = ? WHERE id = ?', (name, age_value, person_id))
            conn.commit()
        return jsonify({'success': True, 'message': 'Person updated successfully.'})
    except ValueError:
        return jsonify({'success': False, 'message': 'Age must be a number.'}), 400
    except Exception:
        return jsonify({'success': False, 'message': 'Could not update person.'}), 500


@app.route('/api/delete/<int:person_id>', methods=['DELETE'])
def api_delete_person(person_id):
    """Delete a person through the API."""
    try:
        with get_db_connection() as conn:
            conn.execute('DELETE FROM persons WHERE id = ?', (person_id,))
            conn.commit()
        return jsonify({'success': True, 'message': 'Person deleted successfully.'})
    except Exception:
        return jsonify({'success': False, 'message': 'Could not delete person.'}), 500


if __name__ == '__main__':
    app.run(debug=True)
