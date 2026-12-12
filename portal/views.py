
import logging

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST, require_http_methods
from django.contrib import messages
from django.db import transaction, DatabaseError

from .forms import CoachForm, ContractWorkForm


logger = logging.getLogger(__name__)


# =========================================
# Login View
# =========================================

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

@login_required(login_url="login")
def home_view(request):

    return render(request, "portal/home.html")


# =========================================
# Logout View
# =========================================

@require_POST
@login_required(login_url="login")
def logout_view(request):

    logout(request)

    return redirect("login")


# =========================================
# Enter New Coach View
# =========================================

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


# =========================================
# Search Coach View
# =========================================

@login_required(login_url="login")
def search_coach_view(request):

    return render(request, "portal/search_coach.html")
