import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods, require_POST

from .evaluator import CalculationError, evaluate
from .models import Calculation

HISTORY_LIMIT = 20


def recent(request):
    key = request.session.session_key
    if not key:
        return []
    rows = Calculation.objects.filter(session_key=key)[:HISTORY_LIMIT]
    return list(rows.values("expression", "result"))


@ensure_csrf_cookie
def index(request):
    return render(request, "calculator/index.html")


@require_POST
def calculate(request):
    try:
        expression = json.loads(request.body)["expression"]
        if not isinstance(expression, str) or not expression.strip():
            raise CalculationError("Enter an expression")
        result = evaluate(expression)
    except CalculationError as error:
        return JsonResponse({"error": str(error)}, status=400)
    except (ValueError, KeyError, TypeError, RecursionError):
        return JsonResponse({"error": "Invalid request"}, status=400)

    if not request.session.session_key:
        request.session.create()
        request.session["active"] = True
    Calculation.objects.create(
        session_key=request.session.session_key,
        expression=expression.strip(),
        result=result,
    )
    return JsonResponse({"result": result, "history": recent(request)})


@require_http_methods(["GET", "DELETE"])
def history(request):
    if request.method == "DELETE" and request.session.session_key:
        Calculation.objects.filter(session_key=request.session.session_key).delete()
    return JsonResponse({"history": recent(request)})
