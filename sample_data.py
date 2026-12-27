
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from registrations.models import (
    Parent, Student, Registration,
    RegistrationStudent, StatusHistory
)

families = [
    ("Jake Mathew", "parent1@example.com", "99999991", ["Aaron Mathew", "Sarah Mathew"]),
    ("David J Thomas", "parent2@example.test", "99999992", ["Daniel J Thomas"]),
    ("Michael Fernandes", "parent3@example.test", "99999993", ["Emily Fernandes", "Ryan Fernandes"]),
    ("Robert D'Souza", "parent4@example.test", "99999994", ["Sophia D'Souza"]),
    ("Peter George", "parent5@example.test", "99999995", ["Noah George", "Olivia George"]),
    ("James Wilson", "parent6@example.test", "99999996", ["Lucas Wilson"]),
    ("Andrew Dias", "parent7@example.test", "99999997", ["Mia Dias", "Ethan Dias"]),
    ("Daniel Pereira", "parent8@example.test", "99999998", ["Isabella Pereira"]),
    ("Mark Rodrigues", "parent9@example.test", "99999999", ["Leo Rodrigues", "Chloe Rodrigues"]),
    ("Anthony Pinto", "parent10@example.test", "99999910", ["Ella Pinto"]),
]

statuses = [
    "Submitted", "Under Review", "Approved", "Rejected",
    "Pending Information", "Approved", "Under Review",
    "Submitted", "Approved", "Rejected"
]

decisions = [
    ["Returning", "Returning"],
    ["Returning"],
    ["Returning", "Not Returning"],
    ["Undecided"],
    ["Returning", "Returning"],
    ["Not Returning"],
    ["Returning", "Returning"],
    ["Undecided"],
    ["Returning", "Not Returning"],
    ["Returning"],
]

reasons = [
    ["", ""],
    [""],
    ["", "Family relocating"],
    [""],
    ["", ""],
    ["Moving to another country"],
    ["", ""],
    [""],
    ["", "Transferring to another school"],
    [""],
]

# Clear previous test data
StatusHistory.objects.all().delete()
RegistrationStudent.objects.all().delete()
Registration.objects.all().delete()
Student.objects.all().delete()
Parent.objects.all().delete()

# Create sample records
for i, family in enumerate(families):

    parent_name, email, mobile, children = family

    parent = Parent.objects.create(
        full_name=parent_name,
        email=email,
        mobile=mobile
    )

    registration = Registration.objects.create(
        parent=parent,
        reference_number=f"REG-2027-{i+1:04d}",
        academic_year="2027-2028",
        status=statuses[i]
    )

    for j, child_name in enumerate(children):

        student = Student.objects.create(
            parent=parent,
            full_name=child_name
        )

        decision = decisions[i][j]

        RegistrationStudent.objects.create(
            registration=registration,
            student=student,
            current_grade="Grade 5",
            next_grade="Grade 6",
            campus="Boys" if j % 2 == 0 else "Girls",
            transport_needed=j % 2 == 0,
            returning_decision=decision,
            reason=reasons[i][j]
        )

    StatusHistory.objects.create(
        registration=registration,
        old_status="",
        new_status="Submitted",
        remark="Registration submitted."
    )

    if statuses[i] != "Submitted":
        StatusHistory.objects.create(
            registration=registration,
            old_status="Submitted",
            new_status=statuses[i],
            remark="Sample status update."
        )

print("Sample data created successfully!")
print("Parents:", Parent.objects.count())
print("Students:", Student.objects.count())
print("Registrations:", Registration.objects.count())
print("Registration Students:", RegistrationStudent.objects.count())
print("Status Histories:", StatusHistory.objects.count())
