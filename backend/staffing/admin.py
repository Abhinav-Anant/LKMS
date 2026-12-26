from django.contrib import admin

from .models import LeaveRequest, LeaveType, StaffAttendance, StaffMember, Substitution

admin.site.register([StaffMember, StaffAttendance, LeaveType, LeaveRequest, Substitution])
