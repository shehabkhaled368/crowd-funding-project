from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Project(models.Model):
    title = models.CharField(max_length=200)
    details = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="projects")
    total_target = models.DecimalField(max_digits=12, decimal_places=2)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name="created_projects")
    tags = models.ManyToManyField(Tag, blank=True, related_name="projects")
    is_featured = models.BooleanField(default=False)  
    created_at = models.DateTimeField(default=timezone.now)  
    rating = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)]
    )

    def average_rating(self):
        ratings = self.ratings.all()
        if ratings.exists():
            return sum(r.value for r in ratings) / ratings.count()
        return 0

    def __str__(self):
        return self.title


class ProjectImage(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="projects/")

    def __str__(self):
        return f"Image for {self.project.title}"


class Donation(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="donations")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_donations")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} donated {self.amount} to {self.project.title}"


class Comment(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_comments")
    content = models.TextField()
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.CASCADE, related_name="replies")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.user.username} on {self.project.title}"


class ReportProject(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="project_reports")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_reported_projects")
    reason = models.TextField()

    def __str__(self):
        return f"Report on {self.project.title} by {self.user.username}"


class ReportComment(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name="comment_reports")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_reported_comments")
    reason = models.TextField()

    def __str__(self):
        return f"Report on comment {self.comment.id} by {self.user.username}"


class Rating(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="ratings")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_ratings")
    value = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )

    def __str__(self):
        return f"{self.user.username} rated {self.project.title}: {self.value}"
