from django.contrib import admin
from .models import Tag, ProjectImage, Donation, Comment, ReportProject, ReportComment, Rating

admin.site.register(Tag)
admin.site.register(ProjectImage)
admin.site.register(Donation)
admin.site.register(Comment)
admin.site.register(ReportProject)
admin.site.register(ReportComment)
