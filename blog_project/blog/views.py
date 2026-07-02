from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from .models import Article, Comment, Category
from .forms import ArticleForm, CommentForm, RegisterForm
from django.utils import timezone


def article_list(request):
    articles = Article.objects.select_related('author', 'category').all()
    category_slug = request.GET.get('category')
    if category_slug:
        articles = articles.filter(category__slug=category_slug)
    paginator = Paginator(articles, 9)
    page = request.GET.get('page')
    articles = paginator.get_page(page)
    categories = Category.objects.all()
    return render(request, 'blog/article_list.html', {
        'articles': articles,
        'categories': categories,
        'selected_category': category_slug,
    })


def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    comments = article.comments.select_related('author').all()
    form = CommentForm()
    if request.method == 'POST' and request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.article = article
            comment.author = request.user
            comment.save()
            messages.success(request, 'Комментарий добавлен!')
            return redirect('blog:article_detail', pk=pk)
    return render(request, 'blog/article_detail.html', {'article': article,'comments': comments,
                                                                                                'form': form,})


@login_required
def article_create(request):
    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.published_at = timezone.now()
            article.save()
            messages.success(request, 'Статья успешно создана!')
            return redirect("blog:article_detail", pk=article.pk)
    else:
        form = ArticleForm()
    return render(request, 'blog/article_form.html', {'form': form,'action': 'Создать'})


@login_required
def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if article.author != request.user:
        messages.error(request, 'Вы не можете редактировать чужую статью.')
        return redirect('blog:article_detail', pk=pk)
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, 'Статья обновлена!')
            return redirect('blog:article_detail', pk=pk)
    else:
        form = ArticleForm(instance=article)
    return render(request, 'blog/article_form.html', {'form': form,'action': 'Сохранить'})


@login_required
def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if article.author != request.user:
        messages.error(request, 'Вы не можете удалить чужую статью.')
        return redirect('blog:article_detail', pk=pk)
    if request.method == 'POST':
        article.delete()
        messages.success(request, 'Статья удалена.')
        return redirect('blog:article_list')
    return render(request, 'blog/article_confirm_delete.html', {'article': article})


@login_required
def like_article(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.user in article.likes.all():
        article.likes.remove(request.user)
        liked = False
    else:
        article.likes.add(request.user)
        liked = True
    return JsonResponse({'liked': liked,'total_likes': article.total_likes()})


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}!')
            return redirect('blog:article_list')
    else:
        form = RegisterForm()
    return render(request, 'blog/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect(request.GET.get('next', 'blog:article_list'))
        else:
            messages.error(request, 'Неверный логин или пароль.')
    return render(request, 'blog/login.html')


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('blog:article_list')
    return render(request, 'blog/confirm_logout.html')
