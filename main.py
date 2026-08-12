import json
from abc import ABC, abstractmethod
from pathlib import Path

database = 'school_data.json'
data = {'student':[], 'teacher': []}

if Path(database).exists():
    with open(database, 'r') as f:
        content = f.read()
        if content:
            data = json.loads(content)

def save():
    with open(database, 'w') as f:
        json.dump(data,f,indent=4)

class Persons(ABC):
    @abstractmethod
    def get_roles(self):
        pass

    @abstractmethod
    def register(self):
        pass

    @staticmethod
    def validate_email(email):
        if '@' in email and '.' in email:
            return True
        else:
            return False

class Student(Persons):
    def get_roles(self):
        return 'student'

    def register(self):
        name = input('Enter your name: ')
        age = int(input('Enter your age: '))
        email = input('Enter your email: ')
        roll_no = input('Enter your roll_no: ')

        if not Persons.validate_email(email):
            print('Invalid Email')
            return

        for i in data ['student']:
            if i['roll_no'] == roll_no:
                print('Student already exist.')
                return

        data['student'].append({
            'name': name,
            'age': age,
            'email': email,
            'roll_no': roll_no,
            'grade': {}
        })
        save()
        print(f'Student {name} registered.')

    def show_details(self):
        roll_no = input('Enter your roll number: ')
        for s in data['student']:
            if s['roll_no'] == roll_no:
                grade = s['grade']
                avg = sum(grade.values()) /len(grade) if grade else 0
                print(f"\nName: {s['name']}")
                print(f"Roll No: {s['roll_no']}")
                print(f"Grade: {grade}")
                print(f"Average: {avg:.1f}")
                return

    def add_grade(self):
        roll_no = input('Tell the roll number: ')
        subject = input('Subject: ')
        marks = float(input('Marks: '))

        for i in data['student']:
            if i['roll_no'] == roll_no:
                i['grade'][subject] = marks
                save()
                print('Grade added successfullly.')
                return
            print('Student not found.')

class Teacher(Persons):
    def get_roles(self):
        return ' teacher'

    def register(self):
            name = input('Enter your name: ')
            age = int(input('Enter your age: '))
            email = input('Enter your email: ')
            subject = input('Enter your subject: ')
            emp_id = input('Enter your emp_id: ')

            if not Persons.validate_email(email):
                print('Invalid Email')
                return

            for i in data ['teacher']:
                if i['emp_id'] == emp_id:
                    print('Student already exist.')
                    return

            data['teacher'].append({
                    'name': name,
                    'age': age,
                    'email': email,
                    'subject': subject,
                    'emp_id': emp_id,
            })
            save()
            print(f'Teacher {name} registered.')

    def show_details(self):
            emp_id = input('Enter your employee id: ')
            for t in data['teacher']:
                if t['emp_id'] == emp_id:
                    print(f"\nName: {t['name']}")
                    print(f"Subject: {t['subject']}")
                    print(f"Emp ID: {t['emp_id']}")
                    return
                print('Teacher not found.')

stud = Student()
teach = Teacher()

print('press 1 to register a student.')
print('press 2 to register a teacher.')
print('press 3 to add a grade.')
print('press 4 to show a details of student.')
print('press 5 to show a details of teacher.')

choice = int(input('Please tell your choice: '))

if choice == 1:
    stud.register()

elif choice == 2:
    teach.register()

elif choice == 3:
    stud.add_grade()

elif choice == 4:
    stud.show_details()

elif choice == 5:
    teach.show_details()