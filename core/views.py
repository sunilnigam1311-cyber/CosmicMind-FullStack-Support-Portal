from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile, IssueTopic

# Import the AI Machine Learning framework
from sentence_transformers import SentenceTransformer, util

# Initialize the lightweight semantic AI model globally so it stays warm in memory
ai_model = SentenceTransformer('all-MiniLM-L6-v2')

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('create_profile')
    else:
        form = UserCreationForm()
    return render(request, 'core/register.html', {'form': form})

@login_required
def create_profile(request):
    if hasattr(request.user, 'profile'):
        return redirect('dashboard')
        
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        academic_status = request.POST.get('academic_status')
        standard_or_degree = request.POST.get('standard_or_degree')
        academic_year = request.POST.get('academic_year')
        
        UserProfile.objects.create(
            user=request.user,
            full_name=full_name,
            academic_status=academic_status,
            standard_or_degree=standard_or_degree,
            academic_year=academic_year
        )
        return redirect('dashboard')
    return render(request, 'core/create_profile.html')

@login_required
def dashboard(request):
    if not hasattr(request.user, 'profile'):
        return redirect('create_profile')
        
    matched_topics = []
    user_input = ""
    highest_score = 0.0
    
    if request.method == 'POST':
        user_input = request.POST.get('problem', '')
        all_topics = IssueTopic.objects.prefetch_related('strategies').all()
        
        if all_topics.exists():
            # 1. Convert the user's raw statement into an AI vector array
            user_embedding = ai_model.encode(user_input, convert_to_tensor=True)
            
            # 2. Cycle through your database topics and evaluate meaning
            for topic in all_topics:
                # We tell the AI to look at both the raw keyword list AND the helpful descriptive Title
                comparison_text = f"{topic.keyword} {topic.title}"
                topic_embedding = ai_model.encode(comparison_text, convert_to_tensor=True)
                
                # 3. Compute the Cosine Similarity math score (returns a float between 0.0 and 1.0)
                similarity_score = util.cos_sim(user_embedding, topic_embedding).item()
                
                # 4. Threshold Barrier: If the conceptual link is greater than 38%, it's a structural match!
                if similarity_score >= 0.38:
                    # Storing score inside the object dynamically so we can show confidence layers if desired
                    topic.ai_confidence = round(similarity_score * 100, 1)
                    matched_topics.append(topic)
            
            # Sort matches so the one with the closest semantic meaning appears at the very top
            matched_topics = sorted(matched_topics, key=lambda x: x.ai_confidence, reverse=True)
                
    return render(request, 'core/dashboard.html', {
        'profile': request.user.profile,
        'topics': matched_topics,
        'user_input': user_input,
        'searched': request.method == 'POST'
    })
def welcome(request):
    # If a user is already logged in, send them straight to their dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'core/welcome.html')