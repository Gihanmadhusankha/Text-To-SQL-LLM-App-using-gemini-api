import sqlite3

connection = sqlite3.connect('student.db')

cursor = connection.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    grade TEXT NOT NULL,
                    section TEXT NOT NULL,
                    mark INTEGER NOT NULL
                    )''')

# Remove historical duplicates so uniqueness can be enforced safely.
cursor.execute(
    '''DELETE FROM students
       WHERE id NOT IN (
           SELECT MIN(id)
           FROM students
           GROUP BY name, age, grade, section, mark
       )'''
)

cursor.execute(
    '''CREATE UNIQUE INDEX IF NOT EXISTS idx_students_unique
       ON students(name, age, grade, section, mark)'''
)

students_data = [
    ('John Doe', 20, 'A', 'Section A', 85),
    ('Jane Smith', 22, 'B', 'Section B', 78),
    ('Mr. Johnson', 24, 'A', 'Section A', 90),
]

cursor.executemany(
    '''INSERT OR IGNORE INTO students (name, age, grade, section, mark) VALUES (?, ?, ?, ?, ?)''',
    students_data,
)

print("The inserted data into the students table are:")
cursor.execute("SELECT * FROM students")
rows = cursor.fetchall()
for row in rows:
    print(row)

connection.commit()
connection.close()

