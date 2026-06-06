from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Post
from .forms import PostForm, RegisterForm
# Create your views here.
def home(request):
    posts = Post.objects.all().order_by('-created_at')
    query = request.GET.get('q')
    if query:
            posts = posts.filter(
                Q(title__icontains=query) | Q(content__icontains=query)
            )

    paginator = Paginator(posts, 4)
    page_num = request.GET.get('page')
    posts = paginator.get_page(page_num)

    return render(request, 'home.html', {'posts': posts})

# Register user
def register_user(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created successfully!")
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})

# Login View
def login_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(
            username=username, password = password
        )
        if user is not None:
            login(request, user)
            return redirect('home')
    return render(request, 'login.html')

# Logout View
def logout_user(request):
    logout(request)
    return redirect('home')

# blog start
def blog(request):
    return render(request, 'blog.html')

def about(request):
    return render(request, 'about.html')

def post_detail(request, id):
    post = get_object_or_404(Post, id=id)
    return render(request, 'post_detail.html', {'post': post})

# To save input from the user, new post create
@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Post created successfully!")
            return redirect('home')
    else:
        form = PostForm()
    return render(request, 'create_post.html', {'form': form})


# update old page
@login_required
def update_post(request, id):
    post = get_object_or_404(Post, id=id)
    if request.user != post.author:
        messages.error(request, "You are not authorized to edit this post!")
        return redirect('home')
    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.info(request, "Post updated successfully!")
            return redirect('home')
        
    else:
        form = PostForm(instance=post)
    return render(request, 'update_post.html', {'form': form})

# delete post
@login_required
def delete_post(request, id):
    post = get_object_or_404(Post, id=id)
    if request.user != post.author:
        messages.error(request, "You are not authorized to delete this post!")
        return redirect('home')
    if request.method == 'POST':
        post.delete()
        messages.warning(request, "Post deleted successfully!")
        return redirect('home')
    
    return render(request, 'delete_post.html', {'post': post})

