from django.shortcuts import render, get_object_or_404, redirect
from projects.models import Project, Comment  
from projects.forms import CommentForm
from projects.models import Category  

# (Featured + Latest + Top Rated)
def homepage(request):
    latest_projects = Project.objects.order_by('-created_at')[:5]
    
    featured_projects = Project.objects.filter(is_featured=True)[:5]
    
    categories = Category.objects.all()
    
    top_rated = sorted(Project.objects.all(), key=lambda p: p.average_rating(), reverse=True)[:5]

    return render(request, 'home/index.html', {
        'latest_projects': latest_projects,
        'featured_projects': featured_projects,
        'categories': categories,
        'top_rated': top_rated,
    })

def search(request):
    query = request.GET.get('q', '')
    projects = Project.objects.filter(title__icontains=query) | Project.objects.filter(details__icontains=query)
    return render(request, 'home/search_results.html', {
        'projects': projects,
        'query': query
    })

def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)

    comments = Comment.objects.filter(project=project, parent__isnull=True)

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.project = project
            comment.user = request.user
            comment.save()
            return redirect('home:project_detail', pk=pk)
    else:
        form = CommentForm()

    return render(request, 'home/project_detail.html', {
        'project': project,
        'comments': comments,
        'comment_form': form,
    })

# base template
def test_template(request):
    return render(request, "base.html")
