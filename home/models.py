from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


# ------------------------
class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# ------------------------
# (Projects)
# ------------------------
class Project(models.Model):
    title = models.CharField(max_length=200)
    details = models.TextField()
    image = models.ImageField(upload_to='projects/', blank=True, null=True)
    target = models.DecimalField(max_digits=10, decimal_places=2)  # المبلغ المطلوب
    start_date = models.DateField()
    end_date = models.DateField()
    
    # -----------------------------------------
    average_rating = models.FloatField(
        default=0,
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)]
    )

    # ------------------------------------------------
    featured = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)

    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="projects")
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="projects")

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title

    def calculate_average_rating(self):
        ratings = self.ratings.all()
        if ratings.exists():
            self.average_rating = sum(r.value for r in ratings) / ratings.count()
            self.save()
        return self.average_rating


# ------------------------
#(Ratings)
# ------------------------
class Rating(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="ratings")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ratings")
    value = models.IntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(5)])

    def __str__(self):
        return f"{self.user.username} - {self.project.title} ({self.value})"


# ------------------------
#(Comments)
# ------------------------
class Comment(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="comments")
    content = models.TextField()

    parent = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.CASCADE, related_name="replies"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.project.title}"


# ------------------------
# (Report Project)
# ------------------------
class ReportProject(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="reports")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reported_projects")
    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report on {self.project.title} by {self.user.username}"


# ------------------------
# (Report Comment)
# ------------------------
class ReportComment(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name="reports")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reported_comments")
    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report on comment {self.comment.id} by {self.user.username}"
