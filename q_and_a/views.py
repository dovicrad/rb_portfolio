from django.shortcuts import render
from django.http import JsonResponse
from .services import QAndAService
import json
import logging

logger = logging.getLogger(__name__)

def get_recommendations(request):
    try:
        service = QAndAService()
        recommendations = service.get_structured_recommendations()
        return JsonResponse(recommendations)
    except Exception as e:
        logger.exception("Error in get_recommendations view")
        return JsonResponse({'error': 'Internal Server Error'}, status=500)

def q_and_a_home(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            # Check for reset command
            if data.get('reset'):
                request.session['qa_history'] = []
                return JsonResponse({'message': 'Conversation history cleared'})

            question = data.get('question')
            if not question:
                return JsonResponse({'error': 'No question provided'}, status=400)
            
            # Retrieve history from session
            history = request.session.get('qa_history', [])
            
            service = QAndAService()
            answer = service.get_answer(question)
            
            # Update history
            history.append({"role": "user", "content": question})
            history.append({"role": "assistant", "content": answer})
            
            # Limit history size to prevent session bloat (e.g., last 20 messages)
            if len(history) > 20:
                history = history[-20:]
            
            request.session['qa_history'] = history
            
            return JsonResponse({'answer': answer})
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except Exception as e:
            logger.exception("Error in q_and_a_home view")
            return JsonResponse({'error': 'Internal Server Error'}, status=500)

    return render(request, 'q-and-a.html')