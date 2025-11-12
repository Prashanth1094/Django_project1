from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .serializers import UserSerialiser
import json
from .models import User 
import bcrypt
from .password import password_hash

from django.http import HttpResponse

def home_page(request):
    return HttpResponse("<h1>Welcome to HashApp 🧩</h1><p>Register new users at /register/</p>")


@csrf_exempt
def register(request):
    print("Register route is working ✅")

    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST method allowed'}, status=405)

    try:
        body = request.body.decode('utf-8')
        if not body:
            return JsonResponse({'error': 'Empty request body'}, status=400)
        data = json.loads(body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    # Initialize serializer
    u1 = UserSerialiser(data=data)

    if u1.is_valid():
        print(u1.validated_data)

        # Hash password using bcrypt
        # sent_password = u1.validated_data['password'].encode('utf-8')
        # salt = bcrypt.gensalt()
        # hashed_password = bcrypt.hashpw(sent_password, salt)
        hashed_password =password_hash(u1.validated_data['password'])
        # Replace plain password with hashed version
        u1.validated_data['password'] = hashed_password.decode('utf-8')

        # Save user safely
        u1.save()

        return JsonResponse({
            'status': 'user_created',
            'data': u1.validated_data
        }, status=201)

    # If invalid data
    return JsonResponse(u1.errors, status=400)


@csrf_exempt
def login(req):
    if req.method == "POST":
        data = json.loads(req.body)
        username, password = data.get("username"), data.get("password")

        try:
            user = User.objects.get(username=username)
            if bcrypt.checkpw(password.encode(), user.password.encode()):
                return JsonResponse({"status": "success", "msg": "Login successful ✅"})
            return JsonResponse({"status": "error", "msg": "Invalid password"})
        except User.DoesNotExist:
            return JsonResponse({"status": "error", "msg": "User not found"})
    return JsonResponse({"status": "error", "msg": "Only POST allowed"})



@csrf_exempt
def update_password(req):
    if req.method != "POST": 
        return JsonResponse({"error": "Only POST allowed"}, status=405)
    try:
        data = json.loads(req.body)
        username = data.get("username")
        new_password = data.get("new_password")
        
        if not username or not new_password:
            return JsonResponse({"error": "Username and new_password required"}, status=400)

        user = User.objects.get(username=username)
        new_pass_bytes = new_password.encode()

        if bcrypt.checkpw(new_pass_bytes, user.password.encode()):
            return JsonResponse({"error": "Same as previous password ❌"}, status=400)

        user.password = bcrypt.hashpw(new_pass_bytes, bcrypt.gensalt()).decode()
        user.save()
        return JsonResponse({"success": "Password updated ✅"})
    
    except User.DoesNotExist:
        return JsonResponse({"error": "User not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
