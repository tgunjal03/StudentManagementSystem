import csv
import os

FILE_NAME = 'students.csv'
FIELDNAMES = ['id', 'roll', 'name', 'dob', 'email', 'phone', 'branch', 'year', 'address']
next_id = 1 

def initialize_data_file():
    global next_id
    if not os.path.exists(FILE_NAME):
        with open(FILE_NAME, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()
    
    students = get_all_students()
    if students:
        max_id = max(int(s['id']) for s in students)
        next_id = max_id + 1
    else:
        next_id = 1

def get_all_students():
    students = []
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            students = list(reader)
    return students

def _write_all_students(students):
    try:
        with open(FILE_NAME, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(students)
        return True
    except IOError:
        return False

def add_student(student_dict):
    global next_id
    students = get_all_students()
    
    if any(s['roll'] == student_dict['roll'] for s in students):
        return "Error: Roll number must be unique."

    new_student = student_dict.copy()
    new_student['id'] = str(next_id) 
    new_student['year'] = str(new_student.get('year', ''))

    students.append(new_student)
    
    if _write_all_students(students):
        next_id += 1 
        return "Student added successfully."
    else:
        return "Error: Could not save data."

def update_student(student_id, new_data):
    students = get_all_students()
    
    for i, student in enumerate(students):
        if student['id'] == str(student_id):
            if any(s['roll'] == new_data['roll'] and s['id'] != str(student_id) for s in students):
                return "Error: Roll number must be unique."
                
            students[i].update(new_data)
            students[i]['year'] = str(students[i].get('year', ''))
            break
    else:
        return "Error: Student not found."

    if _write_all_students(students):
        return "Student updated successfully."
    else:
        return "Error: Could not save update."

def delete_student(student_id):
    students = get_all_students()
    original_count = len(students)
    
    updated_students = [s for s in students if s['id'] != str(student_id)]
    
    if len(updated_students) == original_count:
        return "Error: Student not found."

    if _write_all_students(updated_students):
        return "Student deleted successfully."
    else:
        return "Error: Could not delete data."

def get_student_by_id(student_id):
    students = get_all_students()
    for student in students:
        if student['id'] == str(student_id):
            return student
    return None

initialize_data_file()
