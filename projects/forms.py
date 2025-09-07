from django import forms
from .models import Project, Comment, Rating, ReportProject, ReportComment, ProjectImage


# Project Form 
class MultiFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class ProjectForm(forms.ModelForm):
    images = forms.FileField(
        widget=MultiFileInput(attrs={"class": "form-control"}),
        required=False
    )



    class Meta:
        model = Project
        fields = ["title", "details", "category", "total_target", "start_time", "end_time", "tags"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "details": forms.Textarea(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-control"}),
            "total_target": forms.NumberInput(attrs={"class": "form-control"}),
            "start_time": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "end_time": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "tags": forms.SelectMultiple(attrs={"class": "form-control"}),
        }

def clean(self):
    cleaned = super().clean()
    start = cleaned.get("start_time")
    end = cleaned.get("end_time")
    target = cleaned.get("total_target")

    if start and end and end <= start:
        self.add_error("end_time", "End time must be after start time.")
    if target is not None and target <= 0:
        self.add_error("total_target", "Total target must be greater than zero.")
    return cleaned



# Comment Form
class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


# Rating Form
class RatingForm(forms.ModelForm):
    class Meta:
        model = Rating
        fields = ["value"]
        widgets = {
            "value": forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 5}),
        }


# Report Project Form
class ReportProjectForm(forms.ModelForm):
    class Meta:
        model = ReportProject
        fields = ["reason"]
        widgets = {
            "reason": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


# Report Comment Form
class ReportCommentForm(forms.ModelForm):
    class Meta:
        model = ReportComment
        fields = ["reason"]
        widgets = {
            "reason": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
