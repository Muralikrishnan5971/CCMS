/* =========================================
   CCMS - Enter a New Coach
   ========================================= */

document.addEventListener("DOMContentLoaded", function () {
  /* =====================================
     References to HTML Elements
     ===================================== */

  const form = document.getElementById("coach-entry-form");

  const addButton = document.getElementById("add-contract-work");

  const container = document.getElementById("contract-works-container");

  const template = document.getElementById("contract-work-template");

  const emptyState = document.getElementById("empty-state");

  const workCounter = document.getElementById("work-counter");

  const clearButton = document.getElementById("clear-form");

  const formMessage = document.getElementById("form-message");

  const entryDate = document.getElementById("entry_date");

  const dispatchDate = document.getElementById("dispatch_date");

  const saveButton = form.querySelector('button[type="submit"]');

  let nextWorkId = 1;

  let isSubmitting = false;

  /* =====================================
     Update Contract Work Numbering
     ===================================== */

  function updateContractWorks() {
    const cards = container.querySelectorAll(".contract-work-card");

    cards.forEach(function (card, index) {
      card.querySelector(".contract-work-title").textContent =
        "Contract Work " + (index + 1);
    });

    const count = cards.length;

    workCounter.textContent =
      count + (count === 1 ? " work added" : " works added");

    emptyState.hidden = count > 0;
  }

  /* =====================================
     Add Contract Work
     ===================================== */

  function addContractWork(shouldFocus = true) {
    // Clone the reusable HTML template

    const clone = template.content.cloneNode(true);

    const card = clone.querySelector(".contract-work-card");

    // Assign unique IDs to the fields

    card.querySelectorAll(".form-group").forEach(function (group) {
      const field = group.querySelector("input, select, textarea");

      const label = group.querySelector("label");

      if (field && label) {
        field.id = field.name + "_" + nextWorkId;

        label.htmlFor = field.id;
      }
    });

    nextWorkId++;

    // Remove individual contract work

    card
      .querySelector(".remove-work-button")
      .addEventListener("click", function () {
        card.remove();

        updateContractWorks();

        formMessage.textContent = "";
      });

    // Insert the new contract work

    container.appendChild(clone);

    updateContractWorks();

    formMessage.textContent = "";

    // Focus on shop selection when manually adding a work

    if (shouldFocus) {
      card.querySelector("select").focus();
    }

    return card;
  }

  /* Add Contract Work Button Event */

  addButton.addEventListener("click", function () {
    addContractWork();
  });

  /* =====================================
     Validate POH Dates
     ===================================== */

  function validateDates() {
    dispatchDate.min = entryDate.value;

    if (
      entryDate.value &&
      dispatchDate.value &&
      dispatchDate.value < entryDate.value
    ) {
      dispatchDate.setCustomValidity(
        "POH dispatch date cannot precede POH entry date.",
      );
    } else {
      dispatchDate.setCustomValidity("");
    }
  }

  entryDate.addEventListener("change", validateDates);

  dispatchDate.addEventListener("change", validateDates);

  /* =====================================
     Clear Form
     ===================================== */

  clearButton.addEventListener("click", function () {
    const confirmed = window.confirm(
      "Clear all entered coach and contract work details?",
    );

    if (!confirmed) {
      return;
    }

    form.reset();

    container.replaceChildren();

    nextWorkId = 1;

    validateDates();

    updateContractWorks();

    formMessage.textContent = "";

    // Remove previous backend feedback messages

    document.querySelectorAll(".feedback-message").forEach(function (message) {
      message.remove();
    });

    document.getElementById("coach_number").focus();
  });

  /* =====================================
     Save Coach Record
     ===================================== */

  form.addEventListener("submit", function (event) {
    // Prevent repeated submissions

    if (isSubmitting) {
      event.preventDefault();

      return;
    }

    // Validate POH dates

    validateDates();

    // Validate HTML form fields

    if (!form.reportValidity()) {
      event.preventDefault();

      return;
    }

    // Validate coach number

    const coachNumber = document.getElementById("coach_number");

    if (!coachNumber.value.trim()) {
      event.preventDefault();

      formMessage.textContent = "Please enter a valid coach number.";

      coachNumber.focus();

      return;
    }

    // Validate contractual work descriptions

    const descriptions = container.querySelectorAll(
      'textarea[name="work_description"]',
    );

    for (const description of descriptions) {
      if (!description.value.trim()) {
        event.preventDefault();

        formMessage.textContent = "Please enter a valid work description.";

        description.focus();

        return;
      }
    }

    // All frontend validations have passed

    isSubmitting = true;

    saveButton.disabled = true;

    saveButton.textContent = "Saving...";

    formMessage.textContent = "Saving coach record. Please wait.";

    // Allow normal HTTP POST submission to Django
  });

  /* =====================================
     Restore Previously Submitted Data
     ===================================== */

  const submittedDataElement = document.getElementById("submitted-data");

  if (submittedDataElement) {
    const submittedData = JSON.parse(submittedDataElement.textContent);

    // Restore basic coach information

    Object.entries(submittedData.coach).forEach(function ([name, value]) {
      const field = form.elements.namedItem(name);

      if (field) {
        field.value = value ?? "";
      }
    });

    // Restore contractual works

    submittedData.works.forEach(function (work) {
      const card = addContractWork(false);

      Object.entries(work).forEach(function ([name, value]) {
        const field = card.querySelector(`[name="${name}"]`);

        if (field) {
          field.value = value ?? "";
        }
      });
    });
  }

  /* =====================================
     Restore Save Button on Back Navigation
     ===================================== */

  window.addEventListener("pageshow", function () {
    isSubmitting = false;

    saveButton.disabled = false;

    saveButton.textContent = "Save Coach Record";

    formMessage.textContent = "";
  });

  /* =====================================
     Initialise Page
     ===================================== */

  validateDates();

  updateContractWorks();
});
