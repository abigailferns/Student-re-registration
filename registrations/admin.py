
from django.contrib import admin
from django import forms
from .models import (
    Parent,
    Student,
    Registration,
    RegistrationStudent,
    StatusHistory,
)


# Extra field for the admin to enter a remark when changing status
class RegistrationAdminForm(forms.ModelForm):
    status_remark = forms.CharField(
        required=False,
        label="Status Change Remark",
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    class Meta:
        model = Registration
        fields = "__all__"


# Show children inside the registration page
class RegistrationStudentInline(admin.TabularInline):
    model = RegistrationStudent
    extra = 0


# Display previous status changes as read-only records
class StatusHistoryInline(admin.TabularInline):
    model = StatusHistory
    extra = 0
    can_delete = False

    readonly_fields = (
        "admin",
        "old_status",
        "new_status",
        "remark",
        "changed_at",
    )

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    form = RegistrationAdminForm

    list_display = (
        "reference_number",
        "parent",
        "academic_year",
        "status",
        "submitted_at",
    )

    list_filter = (
        "status",
        "academic_year",
        "submitted_at",
    )

    search_fields = (
        "reference_number",
        "parent__full_name",
        "parent__email",
        "parent__mobile",
        "children__student__full_name",
    )

    fields = (
        "parent",
        "reference_number",
        "academic_year",
        "status",
        "submitted_at",
        "status_remark",
    )

    readonly_fields = ("submitted_at",)

    inlines = [
        RegistrationStudentInline,
        StatusHistoryInline,
    ]

    def save_model(self, request, obj, form, change):
        old_status = None

        if change:
            old_status = Registration.objects.get(pk=obj.pk).status

        super().save_model(request, obj, form, change)

        if old_status != obj.status:
            StatusHistory.objects.create(
                registration=obj,
                admin=request.user,
                old_status=old_status or "",
                new_status=obj.status,
                remark=form.cleaned_data.get("status_remark", ""),
            )


@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "mobile")
    search_fields = ("full_name", "email", "mobile")


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("full_name", "parent")
    search_fields = ("full_name", "parent__full_name")


@admin.register(StatusHistory)
class StatusHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "registration",
        "old_status",
        "new_status",
        "admin",
        "changed_at",
    )
    list_filter = ("new_status", "changed_at")
    search_fields = ("registration__reference_number",)
    readonly_fields = (
        "registration",
        "admin",
        "old_status",
        "new_status",
        "remark",
        "changed_at",
    )
