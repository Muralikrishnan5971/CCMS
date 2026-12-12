
from django import forms
from .models import Coach, ContractWork


# =========================================
# Basic Coach Information Form
# =========================================

class CoachForm(forms.ModelForm):

    class Meta:
        model = Coach

        fields = [
            "coach_number",
            "owning_railway",
            "coach_type",
            "ac_type",
            "entry_date",
            "dispatch_date",
        ]
    
    def clean_owning_railway(self):

        railway = self.cleaned_data["owning_railway"]

        allowed_railways = [
            "SR", "SCR", "SWR", "SCOR",
            "CR", "ER", "ECR", "ECoR",
            "NR", "NCR", "NER", "NFR",
            "NWR", "SER", "SECR", "WR", "WCR"
        ]

        if railway and railway not in allowed_railways:
            raise forms.ValidationError(
                "Please select a valid owning railway."
            )

        return railway

    # Validate coach number

    def clean_coach_number(self):

        coach_number = self.cleaned_data["coach_number"].strip()

        if not coach_number:
            raise forms.ValidationError(
                "Coach number cannot be empty."
            )

        return coach_number

    # Validate POH entry and dispatch dates

    def clean(self):

        cleaned_data = super().clean()

        entry_date = cleaned_data.get("entry_date")

        dispatch_date = cleaned_data.get("dispatch_date")

        if entry_date and dispatch_date:

            if dispatch_date < entry_date:

                self.add_error(
                    "dispatch_date",
                    "POH dispatch date cannot precede POH entry date."
                )

        return cleaned_data


# =========================================
# Contractual Work Form
# =========================================

class ContractWorkForm(forms.ModelForm):

    warranty_months = forms.IntegerField(
        min_value=0,
        max_value=2147483647,
        required=True
    )

    class Meta:
        model = ContractWork

        fields = [
            "shop",
            "work_description",
            "contract_reference",
            "warranty_months",
            "warranty_start_date",
        ]
    
    def clean_shop(self):

        shop = self.cleaned_data["shop"]

        allowed_shops = [
            "PAINT", "CRC", "HCR", "AB",
            "CF", "BR", "BL", "BIO TANK",
            "CB", "WT", "WR", "SP",
            "GC", "RT", "WTC", "INSP", "DBG"
        ]

        if shop not in allowed_shops:
            raise forms.ValidationError(
                "Please select a valid shop."
            )

        return shop

    # Validate nature of contractual work

    def clean_work_description(self):

        description = self.cleaned_data[
            "work_description"
        ].strip()

        if not description:

            raise forms.ValidationError(
                "Nature of contractual work cannot be empty."
            )

        return description
