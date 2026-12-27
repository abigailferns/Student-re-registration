
import uuid
import re

from django.shortcuts import render
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.db import transaction, IntegrityError
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError

from .models import (
    Parent,
    Student,
    Registration,
    RegistrationStudent,
    StatusHistory
)


def registration_form(request):

    if request.method == "POST":

        parent_name = request.POST.get("parent_name", "").strip()
        email = request.POST.get("email", "").strip()
        mobile = request.POST.get("mobile", "").strip()

        child_names = request.POST.getlist("child_name")
        current_grades = request.POST.getlist("current_grade")
        next_grades = request.POST.getlist("next_grade")
        campuses = request.POST.getlist("campus")
        transport_values = request.POST.getlist("transport_needed")
        decisions = request.POST.getlist("returning_decision")
        reasons = request.POST.getlist("reason")

        # Validate parent details
        if not parent_name or not email or not mobile:
            return render(request, "registrations/registration_form.html",
                          {"error": "Please complete all parent details."})

        try:
            validate_email(email)
        except ValidationError:
            return render(request, "registrations/registration_form.html",
                          {"error": "Please enter a valid email address."})

        # Validate mobile number
        if not re.fullmatch(r"\+?\d{8,15}", mobile):
            return render(request, "registrations/registration_form.html",
                          {"error": "Please enter a valid mobile number."})

        # Check that at least one child has been entered
        if not child_names or any(not name.strip() for name in child_names):
            return render(request, "registrations/registration_form.html",
                          {"error": "Please enter every child's name."})

        # Check that all child details have been supplied
        child_lists = [
            current_grades, next_grades, campuses,
            transport_values, decisions, reasons
        ]

        if any(len(items) != len(child_names) for items in child_lists):
            return render(request, "registrations/registration_form.html",
                          {"error": "Please complete all child details."})

        for i in range(len(child_names)):

            if not all([
                current_grades[i],
                next_grades[i],
                campuses[i],
                transport_values[i] in ["true", "false"],
                decisions[i] in ["Returning", "Not Returning", "Undecided"]
            ]):
                return render(request, "registrations/registration_form.html",
                              {"error": "Please complete all child details."})

            if decisions[i] == "Not Returning" and not reasons[i].strip():
                return render(request, "registrations/registration_form.html",
                              {"error": "Please provide a reason for children not returning."})

        academic_year = "2027-2028"

        try:
            with transaction.atomic():

                # Find an existing parent by email or mobile

                parent_by_email = Parent.objects.filter(
                    email__iexact=email
                ).first()

                parent_by_mobile = Parent.objects.filter(
                    mobile=mobile
                ).first()

                if parent_by_email and parent_by_mobile and parent_by_email != parent_by_mobile:
                    return render(request, "registrations/registration_form.html",
                                  {"error": "These contact details belong to different parent records."})

                parent = parent_by_email or parent_by_mobile

                if parent:
                    if Registration.objects.filter(
                        parent=parent,
                        academic_year=academic_year
                    ).exists():
                        return render(request, "registrations/registration_form.html",
                                      {"error": "A registration has already been submitted for this parent and academic year."})

                    parent.full_name = parent_name
                    parent.email = email
                    parent.mobile = mobile
                    parent.save()

                else:
                    parent = Parent.objects.create(
                        full_name=parent_name,
                        email=email,
                        mobile=mobile
                    )

                # Generate unique reference number
                reference_number = (
                    "REG-2027-" + uuid.uuid4().hex[:8].upper()
                )

                registration = Registration.objects.create(
                    parent=parent,
                    reference_number=reference_number,
                    academic_year=academic_year,
                    status="Submitted"
                )

                # Save each child
                for i in range(len(child_names)):

                    student = Student.objects.create(
                        parent=parent,
                        full_name=child_names[i].strip()
                    )

                    RegistrationStudent.objects.create(
                        registration=registration,
                        student=student,
                        current_grade=current_grades[i],
                        next_grade=next_grades[i],
                        campus=campuses[i],
                        transport_needed=(transport_values[i] == "true"),
                        returning_decision=decisions[i],
                        reason=reasons[i].strip()
                    )

                # Record initial status
                StatusHistory.objects.create(
                    registration=registration,
                    old_status="",
                    new_status="Submitted",
                    remark="Registration submitted."
                )

            return render(
                request,
                "registrations/success.html",
                {"reference_number": reference_number}
            )

        except IntegrityError:
            return render(request, "registrations/registration_form.html",
                          {"error": "A registration already exists for this parent and academic year."})

    return render(request, "registrations/registration_form.html")

def track_registration(request):
    
    registration = None
    error = None

    if request.method == "POST":

        reference_number = request.POST.get(
            "reference_number", ""
        ).strip()

        mobile = request.POST.get("mobile", "").strip()

        registration = Registration.objects.filter(
            reference_number__iexact=reference_number,
            parent__mobile=mobile
        ).first()

        if not registration:
            error = "Invalid reference number or mobile number."

    return render(
        request,
        "registrations/track_registration.html",
        {
            "registration": registration,
            "error": error
        }
    )
    
def home(request):
    return render(request, "registrations/home.html")


class StaffAuthenticationForm(AuthenticationForm):

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)

        if not user.is_staff:
            raise ValidationError(
                "You do not have permission to access the Admin Portal.",
                code="not_staff",
            )
