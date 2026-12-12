
import logging

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST, require_http_methods
from django.contrib import messages
from django.db import transaction, DatabaseError

from .forms import CoachForm, ContractWorkForm

from calendar import monthrange
from datetime import date

from django.db.models import F, Prefetch
from django.utils import timezone

from .models import Coach, ContractWork

from django.views.decorators.cache import never_cache


logger = logging.getLogger(__name__)


# =========================================
# Login View
# =========================================

@never_cache
def login_view(request):

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect("home")

        else:

            return render(request, "portal/login.html", {
                "error": "Invalid username or password."
            })

    return render(request, "portal/login.html")


# =========================================
# Home View
# =========================================

@never_cache
@login_required(login_url="login")
def home_view(request):

    return render(request, "portal/home.html")


# =========================================
# Logout View
# =========================================

@never_cache
@require_POST
@login_required(login_url="login")
def logout_view(request):

    logout(request)

    return redirect("login")


# =========================================
# Enter New Coach View
# =========================================

@never_cache
@login_required(login_url="login")
@require_http_methods(["GET", "POST"])
def enter_new_coach_view(request):

    if request.method == "POST":

        errors = []

        # Validate basic coach information

        coach_form = CoachForm(request.POST)

        coach_valid = coach_form.is_valid()

        if not coach_valid:

            for field, field_errors in coach_form.errors.items():

                for error in field_errors:

                    errors.append(
                        f"Coach information - {field}: {error}"
                    )

        # Extract contractual work information

        work_fields = [
            "shop",
            "work_description",
            "contract_reference",
            "warranty_months",
            "warranty_start_date",
        ]

        work_data = {
            field: request.POST.getlist(field)
            for field in work_fields
        }

        # Check that all contractual work lists
        # contain the same number of values

        work_count = len(work_data["shop"])

        contract_work_forms = []
        submitted_works = []

        if any(
            len(values) != work_count
            for values in work_data.values()
        ):

            errors.append(
                "Contractual work information is incomplete."
            )

        else:

            # Validate each contractual work

            for index in range(work_count):

                data = {
                    field: work_data[field][index]
                    for field in work_fields
                }

                submitted_works.append(data)

                work_form = ContractWorkForm(data)

                if work_form.is_valid():

                    contract_work_forms.append(work_form)

                else:

                    for field, field_errors in work_form.errors.items():

                        for error in field_errors:

                            errors.append(
                                f"Contract Work {index + 1} - "
                                f"{field}: {error}"
                            )

        # Save only when all validations pass

        if not errors:

            try:

                with transaction.atomic():

                    # Create coach record

                    coach = coach_form.save()

                    # Create associated contractual works

                    for work_form in contract_work_forms:

                        contract_work = work_form.save(
                            commit=False
                        )

                        contract_work.coach = coach

                        contract_work.save()

            except DatabaseError:

                logger.exception("Failed to save coach record")

                errors.append(
                    "Unable to save the coach record. "
                    "Please try again or contact the administrator."
                )

            else:

                messages.success(
                    request,
                    f"Coach {coach.coach_number} saved successfully "
                    f"with {work_count} contractual work(s)."
                )

                return redirect("enter_new_coach")

        # Return validation errors and submitted data

        return render(
            request,
            "portal/enter_new_coach.html",
            {
                "errors": errors,
                "submitted_data": {
                    "coach": {
                        field: request.POST.get(field, "")
                        for field in CoachForm.Meta.fields
                    },
                    "works": submitted_works,
                },
            }
        )

    # Display empty form for GET request

    return render(
        request,
        "portal/enter_new_coach.html"
    )


def add_months(start_date, months):
    """
    Add calendar months to a date.
    Handles different month lengths and leap years.
    """

    total_months = start_date.month - 1 + months

    year = start_date.year + total_months // 12

    month = total_months % 12 + 1

    day = min(
        start_date.day,
        monthrange(year, month)[1]
    )

    return date(year, month, day)


def calculate_warranty(work, today):
    """
    Calculate warranty expiry date and current status
    for a contractual work.
    """

    work.warranty_expiry_date = None
    work.warranty_status = "Unknown"
    work.warranty_status_class = "unknown"

    # No warranty provided

    if work.warranty_months == 0:

        work.warranty_status = "No warranty"
        work.warranty_status_class = "no-warranty"

        return

    # Warranty start date unavailable

    if not work.warranty_start_date:

        return

    # Calculate warranty expiry date

    try:

        work.warranty_expiry_date = add_months(
            work.warranty_start_date,
            work.warranty_months
        )

    except (ValueError, OverflowError):

        return

    # Warranty has not started

    if today < work.warranty_start_date:

        work.warranty_status = "Not yet started"
        work.warranty_status_class = "pending"

    # Warranty has expired

    elif today >= work.warranty_expiry_date:

        work.warranty_status = "Expired"
        work.warranty_status_class = "expired"

    # Warranty is currently active

    else:

        work.warranty_status = "Active"
        work.warranty_status_class = "active"



# =========================================
# Search Coach View
# =========================================


@never_cache
@login_required(login_url="login")
@require_http_methods(["GET"])
def search_coach_view(request):

    # Retrieve coach number from the URL

    coach_number = request.GET.get(
        "coach_number", ""
    ).strip()

    # Prepare the template context

    context = {
        "coach_number": coach_number,
        "searched": False,
        "coaches": [],
        "search_error": None,
    }

    # Initial page load

    if "coach_number" not in request.GET:

        return render(
            request,
            "portal/search_coach.html",
            context
        )

    # Search has been attempted

    context["searched"] = True

    # Validate coach number

    if not coach_number:

        context["search_error"] = (
            "Please enter a coach number."
        )

        return render(
            request,
            "portal/search_coach.html",
            context
        )

    if len(coach_number) > 20:

        context["search_error"] = (
            "Coach number cannot exceed 20 characters."
        )

        return render(
            request,
            "portal/search_coach.html",
            context
        )

    try:

        # Retrieve all matching POH records
        # and their associated contractual works

        coaches = list(
            Coach.objects.filter(
                coach_number__iexact=coach_number
            )
            .order_by(
                F("entry_date").desc(nulls_last=True),
                F("dispatch_date").desc(nulls_last=True),
                "-id"
            )
            .prefetch_related(
                Prefetch(
                    "contract_works",
                    queryset=ContractWork.objects.order_by("id")
                )
            )
        )

        # Get today's date

        today = timezone.localdate()

        # Calculate warranty information

        for coach in coaches:

            for work in coach.contract_works.all():

                calculate_warranty(work, today)

        # Pass the retrieved records to HTML

        context["coaches"] = coaches

    except DatabaseError:

        logger.exception(
            "Failed to retrieve coach records"
        )

        context["search_error"] = (
            "Unable to retrieve coach records. "
            "Please try again or contact the administrator."
        )

    # Render the search results

    return render(
        request,
        "portal/search_coach.html",
        context
    )
