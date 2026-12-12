
from django.db import models


# =========================================
# Coach Model
# =========================================

class Coach(models.Model):

    id = models.BigAutoField(primary_key=True)

    coach_number = models.CharField(max_length=20)

    owning_railway = models.CharField(
        max_length=10,
        blank=True,
        null=True
    )

    coach_type = models.CharField(
        max_length=10,
        choices=[
            ("ICF", "ICF"),
            ("LHB", "LHB"),
        ],
        blank=True,
        null=True
    )

    ac_type = models.CharField(
        max_length=10,
        choices=[
            ("AC", "AC"),
            ("NON AC", "NON AC"),
        ],
        blank=True,
        null=True
    )

    entry_date = models.DateField(
        blank=True,
        null=True
    )

    dispatch_date = models.DateField(
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = "coaches"

    def __str__(self):
        return self.coach_number


# =========================================
# Contract Work Model
# =========================================

class ContractWork(models.Model):

    id = models.BigAutoField(primary_key=True)

    coach = models.ForeignKey(
        Coach,
        on_delete=models.CASCADE,
        db_column="coach_id",
        related_name="contract_works"
    )

    shop = models.CharField(max_length=50)

    work_description = models.TextField()

    contract_reference = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    warranty_months = models.IntegerField()

    warranty_start_date = models.DateField(
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = "contract_works"

    def __str__(self):
        return f"{self.coach.coach_number} - {self.shop}"
