from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render

from .forms import StudentRegistrationForm


def register(request):
    """Cadastro público: cria uma conta comum, sem acesso administrativo."""
    if request.user.is_authenticated:
        return redirect('home')

    form = StudentRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Sua conta foi criada. Boas-vindas ao EnglishConnect!')
        return redirect('home')

    return render(request, 'accounts/register.html', {'form': form})
