from django.shortcuts import render
from django.http import JsonResponse
from .services import QAndAService
import json

def q_and_a_home(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            question = data.get('question')
            if not question:
                return JsonResponse({'error': 'No question provided'}, status=400)
            
            service = QAndAService()
            answer = service.get_answer(question)
            
            return JsonResponse({'answer': answer})
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
    return render(request, 'q-and-a.html')