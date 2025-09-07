from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from .models import Project, ProjectImage, Donation, Comment, Rating
from .forms import ProjectForm, CommentForm, RatingForm, ReportProjectForm, ReportCommentForm

def project_list(request):
    projects = Project.objects.select_related("category", "creator").prefetch_related("tags").order_by("-id")
    return render(request, "projects/project_list.html", {"projects": projects})


@login_required
def project_create(request):
    if request.method == "POST":
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            project = form.save(commit=False)
            project.creator = request.user
            project.save()
            form.save_m2m()  # save tags

            # handle multiple images
            files = request.FILES.getlist("images")
            for f in files:
                ProjectImage.objects.create(project=project, image=f)

            messages.success(request, "Project created successfully.")
            return redirect("projects:detail", pk=project.pk)
    else:
        form = ProjectForm()

    return render(request, "projects/project_form.html", {"form": form})


def project_detail(request, pk):
    project = get_object_or_404(
        Project.objects.select_related("category", "creator")
        .prefetch_related("images", "tags", "comments__user", "comments__replies", "ratings"),
        pk=pk
    )

    total_donations = project.donations.aggregate(s=Sum("amount"))["s"] or 0

    try:
        total_donations = Decimal(total_donations)
    except (InvalidOperation, TypeError, ValueError):
        try:
            total_donations = Decimal(str(total_donations))
        except Exception:
            total_donations = Decimal("0")

    try:
        target = Decimal(project.total_target)
    except (InvalidOperation, TypeError, ValueError):
        target = Decimal("0")

    if target > 0:
        try:
            progress_pct = int(min(100, (total_donations / target * 100)))
        except Exception:
            progress_pct = 0
    else:
        progress_pct = 0

    can_cancel = False
    try:
        if request.user.is_authenticated and request.user == project.creator and target > 0:
            can_cancel = (total_donations < (target * Decimal("0.25")))
    except Exception:
        can_cancel = False

    avg_rating = project.average_rating()
    tag_ids = list(project.tags.values_list("id", flat=True))
    similar = Project.objects.filter(tags__in=tag_ids).exclude(id=project.id).distinct()[:4]

    comment_form = CommentForm()
    rating_form = RatingForm()

    return render(request, "projects/project_detail.html", {
        "project": project,
        "total_donations": total_donations,
        "avg_rating": round(avg_rating, 2) if avg_rating else 0,
        "similar": similar,
        "comment_form": comment_form,
        "rating_form": rating_form,
        "now": timezone.now(),
        "progress_pct": progress_pct,
        "can_cancel": can_cancel,
    })



@login_required
def donate(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == "POST":
        try:
            amount = float(request.POST.get("amount", "0"))
        except ValueError:
            amount = 0
        if amount <= 0:
            messages.error(request, "Please enter a valid donation amount.")
            return redirect("projects:detail", pk=pk)

        Donation.objects.create(project=project, user=request.user, amount=amount)
        messages.success(request, "Thanks for your donation!")
    return redirect("projects:detail", pk=pk)


@login_required
def add_comment(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.user = request.user
            c.project = project
            c.save()
            messages.success(request, "Comment added.")
    return redirect("projects:detail", pk=pk)


@login_required
def reply_comment(request, pk, comment_id):
    project = get_object_or_404(Project, pk=pk)
    parent = get_object_or_404(Comment, pk=comment_id, project=project)
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.user = request.user
            reply.project = project
            reply.parent = parent
            reply.save()
            messages.success(request, "Reply added.")
    return redirect("projects:detail", pk=pk)


@login_required
def rate_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == "POST":
        form = RatingForm(request.POST)
        if form.is_valid():
            value = form.cleaned_data["value"]
            if value < 1 or value > 5:
                messages.error(request, "Rating must be between 1 and 5.")
            else:
                # one rating per user per project (update if exists)
                rating, created = Rating.objects.update_or_create(
                    project=project, user=request.user,
                    defaults={"value": value}
                )
                messages.success(request, "Rating saved.")
    return redirect("projects:detail", pk=pk)


@login_required
def report_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == "POST":
        form = ReportProjectForm(request.POST)
        if form.is_valid():
            rep = form.save(commit=False)
            rep.project = project
            rep.user = request.user
            rep.save()
            messages.success(request, "Project reported.")
            return redirect("projects:detail", pk=pk)
    else:
        form = ReportProjectForm()
    return render(request, "projects/report_form.html", {"form": form, "title": "Report Project"})


@login_required
def report_comment(request, pk, comment_id):
    project = get_object_or_404(Project, pk=pk)
    comment = get_object_or_404(Comment, pk=comment_id, project=project)
    if request.method == "POST":
        form = ReportCommentForm(request.POST)
        if form.is_valid():
            rep = form.save(commit=False)
            rep.comment = comment
            rep.user = request.user
            rep.save()
            messages.success(request, "Comment reported.")
            return redirect("projects:detail", pk=pk)
    else:
        form = ReportCommentForm()
    return render(request, "projects/report_form.html", {"form": form, "title": "Report Comment"})


@login_required
def cancel_project(request, pk):
    project = get_object_or_404(Project, pk=pk, creator=request.user)
    total_donations = project.donations.aggregate(s=Sum("amount"))["s"] or 0
    threshold = float(project.total_target) * 0.25
    if total_donations < threshold:
        project.delete()
        messages.success(request, "Project cancelled (donations < 25% of target).")
        return redirect("projects:list")
    else:
        messages.error(request, "Cannot cancel: donations reached at least 25% of target.")
        return redirect("projects:detail", pk=pk)
    
@login_required
def my_projects(request):
    projects = Project.objects.filter(creator=request.user).select_related("category").prefetch_related("tags", "images")
    return render(request, "projects/my_projects.html", {"projects": projects})
