from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.views.decorators.http import require_POST
from .models import Document,Chunk,Message
from .rag import extract,answer
import os

def register(request):
    form=UserCreationForm(request.POST or None)
    if request.method=='POST' and form.is_valid():
        login(request,form.save()); return redirect('home')
    return render(request,'auth.html',{'form':form,'register':True})
@login_required
def home(request):
    return render(request,'home.html',{'docs':Document.objects.filter(owner=request.user).order_by('-created'),'history':Message.objects.filter(owner=request.user).order_by('-created')[:30]})
@login_required
@require_POST
def upload(request):
    f=request.FILES.get('pdf')
    if not f or f.size>20*1024*1024 or not f.name.lower().endswith('.pdf'):
        messages.error(request,'Choose a PDF under 20 MB.'); return redirect('home')
    try:
        if f.read(5)!=b'%PDF-': raise ValueError('Invalid PDF.')
        f.seek(0); parts=extract(f)
        with transaction.atomic():
            doc=Document.objects.create(owner=request.user,name=f.name[:255]); Chunk.objects.bulk_create([Chunk(document=doc,page=p,text=t) for p,t in parts])
        messages.success(request,'PDF indexed successfully.')
    except ValueError as e: messages.error(request,str(e))
    except Exception: messages.error(request,'Could not read this PDF.')
    return redirect('home')
@login_required
@require_POST
def ask(request):
    q=request.POST.get('question','').strip()[:4000]
    if not q: return redirect('home')
    if not os.getenv('GROQ_API_KEY'): messages.error(request,'Configure GROQ_API_KEY in .env and restart.'); return redirect('home')
    try:
        a=answer(q,list(Chunk.objects.filter(document__owner=request.user).select_related('document')))
        Message.objects.create(owner=request.user,question=q,answer=a)
    except Exception: messages.error(request,'Could not generate an answer. Check Groq key, model, internet or rate limits.')
    return redirect('home')
@login_required
@require_POST
def delete(request,pk):
    get_object_or_404(Document,pk=pk,owner=request.user).delete(); return redirect('home')
@login_required
@require_POST
def clear(request):
    Message.objects.filter(owner=request.user).delete(); return redirect('home')
