from __future__ import annotations

import json
from datetime import datetime, timedelta
from typing import Optional

from django.contrib.auth.hashers import check_password, make_password
from django.http import JsonResponse, HttpRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Auth, Token
from .security import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    create_refresh_token,
    clear_auth_cookies,
    get_current_uid,
    set_auth_cookies,
)


def index(request: HttpRequest) -> JsonResponse:
    print(request)
    return JsonResponse({"Welcome": "Django server (JWT in HttpOnly cookies)"})


def test_root(request: HttpRequest) -> JsonResponse:
    return JsonResponse({"message": "The routing is working well."})


@csrf_exempt
def signup(request: HttpRequest) -> HttpResponse:
    if request.method != "POST":
        return JsonResponse({"detail": "Method not allowed."}, status=405)

    try:
        data = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"detail": "Invalid JSON."}, status=400)

    email: Optional[str] = data.get("email")
    username: Optional[str] = data.get("username")
    password: Optional[str] = data.get("password")

    if not email or not username or not password:
        return JsonResponse(
            {"detail": "Email, username, and password are required."},
            status=400,
        )

    if Auth.objects.filter(email=email).exists():
        return JsonResponse(
            {"detail": "Email already registered."},
            status=409,
        )

    hashed = make_password(password)

    Auth.objects.create(
        email=email,
        username=username,
        password=hashed,
    )

    return JsonResponse({"status": "ok", "message": "Signup successful."})


@csrf_exempt
def signin(request: HttpRequest) -> HttpResponse:
    if request.method != "POST":
        return JsonResponse({"detail": "Method not allowed."}, status=405)

    try:
        data = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"detail": "Invalid JSON."}, status=400)

    email: Optional[str] = data.get("email")
    password: Optional[str] = data.get("password")

    if not email or not password:
        return JsonResponse(
            {"detail": "Email and password are required."},
            status=400,
        )

    user = Auth.objects.filter(email=email).first()
    if not user or not check_password(password, user.password):
        return JsonResponse(
            {"detail": "Invalid email or password."},
            status=401,
        )

    uid = int(user.uid)
    access_token = create_access_token(uid)
    refresh_token = create_refresh_token(uid)
    expires_at = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    token_obj, created = Token.objects.get_or_create(
        user=user,
        defaults={
            "access_token": access_token,
            "refresh_token": refresh_token,
            "expires_at": expires_at,
        }
    )

    if not created:
        token_obj.access_token = access_token
        token_obj.refresh_token = refresh_token
        token_obj.expires_at = expires_at
        token_obj.save()

    response = JsonResponse({
        "status": "ok",
        "email": user.email,
        "username": user.username,
    })
    set_auth_cookies(response, access_token, refresh_token)
    return response


@csrf_exempt
def signout(request: HttpRequest) -> HttpResponse:
    access_token = request.COOKIES.get("access_token")
    uid: Optional[int] = None
    if access_token:
        try:
            from .security import decode_token

            uid = decode_token(access_token, expected_type="access")
        except Exception:
            uid = None

    if uid is not None:
        Token.objects.filter(user_id=uid).delete()

    response = JsonResponse({"status": "ok", "message": "Signed out."})
    clear_auth_cookies(response)
    return response


def me(request: HttpRequest) -> HttpResponse:
    if request.method != "GET":
        return JsonResponse({"detail": "Method not allowed."}, status=405)

    try:
        uid = get_current_uid(request)
    except ValueError as e:
        return JsonResponse({"detail": str(e)}, status=401)

    user = Auth.objects.filter(uid=uid).first()
    if not user:
        return JsonResponse(
            {"detail": "User not found."},
            status=404,
        )

    return JsonResponse(
        {
            "uid": user.uid,
            "email": user.email,
            "username": user.username,
            "is_active": user.is_active,
        }
    )
