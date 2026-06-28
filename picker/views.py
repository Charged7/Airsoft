from urllib.parse import urlencode

from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from picker.data.quiz_questions import QUIZ_QUESTIONS
from picker.models import Product, QuizSubmission
from picker.services.scoring import score_products


CATALOG_ROLES = [
    ("", "Всі ролі"),
    ("cqb", "CQB"),
    ("field", "Поле"),
    ("universal", "Універсальний"),
    ("sniper", "Снайпер"),
]


def health_view(request):
    return HttpResponse("ok", content_type="text/plain")


def home_view(request):
    context = _catalog_context(request, reverse("home"), anchor="#catalog")
    return render(request, "pages/home.html", context)


def catalog_view(request):
    context = _catalog_context(request, reverse("catalog"))
    return render(request, "pages/catalog.html", context)


def product_detail_view(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    return render(
        request,
        "pages/product_detail.html",
        {
            "product": product,
        },
    )


def quiz_view(request):
    answers = {}
    errors = {}

    if request.method == "POST":
        answers, errors = _validate_quiz_answers(request.POST)
        if not errors:
            scored = score_products(Product.objects.filter(is_active=True), answers, top_n=3)
            results = [
                {
                    "slug": item["product"].slug,
                    "score": item["score"],
                    "match_percent": item["match_percent"],
                }
                for item in scored
            ]
            submission = QuizSubmission.objects.create(answers=answers, results=results)
            return redirect("results", submission_id=submission.id)

    return render(
        request,
        "pages/quiz.html",
        {
            "questions": _quiz_questions_with_state(answers, errors),
            "has_errors": bool(errors),
        },
    )


def empty_results_view(request):
    return render(request, "pages/results_empty.html")


def results_view(request, submission_id):
    submission = get_object_or_404(QuizSubmission, pk=submission_id)
    saved_results = submission.results or []
    slugs = [item.get("slug") for item in saved_results if item.get("slug")]
    products = Product.objects.filter(is_active=True, slug__in=slugs)
    products_by_slug = {product.slug: product for product in products}
    max_score = max([item.get("score", 0) for item in saved_results] or [1])

    results = []
    for item in saved_results:
        product = products_by_slug.get(item.get("slug"))
        if not product:
            continue
        score = item.get("score", 0)
        match_percent = item.get("match_percent")
        if match_percent is None:
            match_percent = min(100, max(40, int((score / max(max_score, 1)) * 100)))
        results.append(
            {
                "product": product,
                "score": score,
                "match_percent": match_percent,
            }
        )

    top_names = ", ".join(item["product"].name for item in results)
    telegram_text = f"Пройшов квіз. Рекомендації: {top_names}. Хочу консультацію."

    return render(
        request,
        "pages/results.html",
        {
            "submission": submission,
            "results": results,
            "telegram_text": telegram_text,
        },
    )


def _catalog_context(request, base_path, anchor=""):
    current_type = request.GET.get("type", "")
    current_role = request.GET.get("role", "")
    valid_types = {value for value, _label in Product.TYPE_CHOICES}
    valid_roles = {value for value, _label in CATALOG_ROLES}

    if current_type not in valid_types:
        current_type = ""
    if current_role not in valid_roles:
        current_role = ""

    products = _filtered_products(current_type, current_role)

    return {
        "products": products,
        "current_type": current_type,
        "current_role": current_role,
        "type_filters": _type_filter_options(base_path, current_type, current_role, anchor),
        "role_filters": _role_filter_options(base_path, current_type, current_role, anchor),
    }


def _filtered_products(product_type, role):
    queryset = Product.objects.filter(is_active=True)
    if product_type:
        queryset = queryset.filter(type=product_type)

    products = list(queryset)
    if role:
        products = [product for product in products if role in (product.roles or [])]
    return products


def _type_filter_options(base_path, current_type, current_role, anchor):
    options = [("", "Всі типи"), *Product.TYPE_CHOICES]
    return [
        {
            "value": value,
            "label": label,
            "active": value == current_type,
            "url": _filter_url(base_path, value, current_role, anchor),
        }
        for value, label in options
    ]


def _role_filter_options(base_path, current_type, current_role, anchor):
    return [
        {
            "value": value,
            "label": label,
            "active": value == current_role,
            "url": _filter_url(base_path, current_type, value, anchor),
        }
        for value, label in CATALOG_ROLES
    ]


def _filter_url(base_path, product_type, role, anchor=""):
    params = {}
    if product_type:
        params["type"] = product_type
    if role:
        params["role"] = role

    query = f"?{urlencode(params)}" if params else ""
    return f"{base_path}{query}{anchor}"


def _validate_quiz_answers(post_data):
    answers = {}
    errors = {}

    for question in QUIZ_QUESTIONS:
        question_id = question["id"]
        value = post_data.get(question_id, "")
        valid_values = {option["value"] for option in question["options"]}

        if not value:
            errors[question_id] = "Оберіть відповідь."
        elif value not in valid_values:
            errors[question_id] = "Некоректна відповідь."
        else:
            answers[question_id] = value

    return answers, errors


def _quiz_questions_with_state(answers, errors):
    questions = []
    for question in QUIZ_QUESTIONS:
        question_id = question["id"]
        options = [
            {
                **option,
                "selected": answers.get(question_id) == option["value"],
            }
            for option in question["options"]
        ]
        questions.append(
            {
                **question,
                "options": options,
                "error": errors.get(question_id),
            }
        )
    return questions
