
import csv
from datetime import date

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.admin.views.decorators import staff_member_required,user_passes_test
from django.http import HttpResponse
from django.db.models import Count,Q 
from django.core.paginator import Paginator
from openpyxl import Workbook
from django.db import transaction
from django.contrib import messages
from registrations.models import Registration, RegistrationStudent,StatusHistory


def get_filtered_registrations(request):
    registrations = Registration.objects.select_related("parent").prefetch_related(
        "children__student"
    )

    start_date = request.GET.get("start_date", "")
    end_date = request.GET.get("end_date", "")

    if start_date:
        try:
            date.fromisoformat(start_date)
            registrations = registrations.filter(
                submitted_at__date__gte=start_date
            )
        except ValueError:
            start_date = ""

    if end_date:
        try:
            date.fromisoformat(end_date)
            registrations = registrations.filter(
                submitted_at__date__lte=end_date
            )
        except ValueError:
            end_date = ""

    return registrations, start_date, end_date



@staff_member_required
def dashboard(request):

    registrations, start_date, end_date = get_filtered_registrations(request)

    registration_ids = registrations.values_list("id", flat=True)

    students = RegistrationStudent.objects.filter(
        registration_id__in=registration_ids
    )

    context = {
        "total_registrations": registrations.count(),

        "total_students": students.count(),

        "pending_registrations": registrations.filter(
            status__in=["Submitted", "Under Review", "Pending Information"]
        ).count(),

        "approved_registrations": registrations.filter(
            status="Approved"
        ).count(),

        "rejected_registrations": registrations.filter(
            status="Rejected"
        ).count(),

        "status_counts": registrations.values(
            "status"
        ).annotate(total=Count("id")),

        "returning_counts": students.values(
            "returning_decision"
        ).annotate(total=Count("id")),

        "campus_counts": students.values(
            "campus"
        ).annotate(total=Count("id")),

        "grade_counts": students.values(
            "next_grade"
        ).annotate(total=Count("id")).order_by("next_grade"),

        "non_returning_students": students.filter(
            returning_decision="Not Returning"
        ).select_related("student", "registration__parent"),

        "recent_registrations": registrations.order_by(
            "-submitted_at"
        )[:8],

        "start_date": start_date,
        "end_date": end_date,
    }

    return render(request, "reports/dashboard.html", context)

@staff_member_required
def registration_list(request):

    registrations = Registration.objects.select_related(
        "parent"
    ).prefetch_related(
        "children__student"
    ).order_by("-submitted_at")

    # Search
    search = request.GET.get("search", "").strip()

    if search:
        registrations = registrations.filter(
            Q(reference_number__icontains=search) |
            Q(parent__full_name__icontains=search) |
            Q(parent__email__icontains=search) |
            Q(parent__mobile__icontains=search) |
            Q(children__student__full_name__icontains=search)
        ).distinct()

    # Filter by status
    status = request.GET.get("status", "")

    if status:
        registrations = registrations.filter(status=status)

    # Filter by campus
    campus = request.GET.get("campus", "")

    if campus:
        registrations = registrations.filter(children__campus=campus)

    # Filter by next grade
    grade = request.GET.get("grade", "")

    if grade:
        registrations = registrations.filter(children__next_grade=grade)

    registrations = registrations.distinct()

    # Pagination
    paginator = Paginator(registrations, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "search": search,
        "selected_status": status,
        "selected_campus": campus,
        "selected_grade": grade,
        "status_choices": Registration.STATUS_CHOICES,
        "campus_choices": RegistrationStudent.CAMPUS_CHOICES,
        "grade_choices": RegistrationStudent.objects.values_list(
            "next_grade", flat=True
        ).distinct().order_by("next_grade"),
    }

    return render(
        request,
        "reports/registration_list.html",
        context
    )


@staff_member_required
def registration_detail(request, registration_id):

    registration = get_object_or_404(
        Registration.objects.select_related(
            "parent"
        ).prefetch_related(
            "children__student",
            "status_history__admin"
        ),
        id=registration_id
    )

    context = {
        "registration": registration,
        "children": registration.children.all(),
        "history": registration.status_history.all().order_by("-changed_at"),
    }

    return render(
        request,
        "reports/registration_detail.html",
        context
    )


@staff_member_required
@transaction.atomic
def update_registration_status(request, registration_id):

    if request.method != "POST":
        return redirect(
            "registration_detail",
            registration_id=registration_id
        )

    registration = get_object_or_404(
        Registration.objects.select_for_update(),
        id=registration_id
    )

    new_status = request.POST.get("status", "")
    remark = request.POST.get("remark", "").strip()

    valid_statuses = [
        choice[0] for choice in Registration.STATUS_CHOICES
    ]

    if new_status not in valid_statuses:
        messages.error(request, "Please select a valid status.")

    elif new_status == registration.status:
        messages.warning(
            request,
            "The application already has this status. Choose a different status."
        )

    else:
        old_status = registration.status

        registration.status = new_status
        registration.save(update_fields=["status"])

        StatusHistory.objects.create(
            registration=registration,
            admin=request.user,
            old_status=old_status,
            new_status=new_status,
            remark=remark
        )

        messages.success(
            request,
            f"Registration status updated to {new_status}."
        )

    return redirect(
        "registration_detail",
        registration_id=registration.id
    )


@staff_member_required
def export_csv(request):

    registrations, start_date, end_date = get_filtered_registrations(request)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="registration_report.csv"'

    writer = csv.writer(response)

    writer.writerow([
        "Reference Number",
        "Parent Name",
        "Email",
        "Mobile",
        "Academic Year",
        "Status",
        "Submission Date",
        "Student Name",
        "Current Grade",
        "Next Grade",
        "Campus",
        "Transport Needed",
        "Returning Decision",
        "Reason",
    ])

    for registration in registrations:
        for child in registration.children.all():
            writer.writerow([
                registration.reference_number,
                registration.parent.full_name,
                registration.parent.email,
                registration.parent.mobile,
                registration.academic_year,
                registration.status,
                registration.submitted_at.strftime("%Y-%m-%d"),
                child.student.full_name,
                child.current_grade,
                child.next_grade,
                child.campus,
                "Yes" if child.transport_needed else "No",
                child.returning_decision,
                child.reason,
            ])

    return response


@staff_member_required
def export_excel(request):

    registrations, start_date, end_date = get_filtered_registrations(request)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Registrations"

    sheet.append([
        "Reference Number",
        "Parent Name",
        "Email",
        "Mobile",
        "Academic Year",
        "Status",
        "Submission Date",
        "Student Name",
        "Current Grade",
        "Next Grade",
        "Campus",
        "Transport Needed",
        "Returning Decision",
        "Reason",
    ])

    for registration in registrations:
        for child in registration.children.all():
            sheet.append([
                registration.reference_number,
                registration.parent.full_name,
                registration.parent.email,
                registration.parent.mobile,
                registration.academic_year,
                registration.status,
                registration.submitted_at.strftime("%Y-%m-%d"),
                child.student.full_name,
                child.current_grade,
                child.next_grade,
                child.campus,
                "Yes" if child.transport_needed else "No",
                child.returning_decision,
                child.reason,
            ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="registration_report.xlsx"'

    workbook.save(response)

    return response
