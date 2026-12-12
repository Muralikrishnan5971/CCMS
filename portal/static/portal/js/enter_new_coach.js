/* =========================================
   CCMS - Enter a New Coach
   ========================================= */

document.addEventListener("DOMContentLoaded", function () {
  // References to HTML elements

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

  let nextWorkId = 1;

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

  function addContractWork() {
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

    card.querySelector("select").focus();
  }

  /* Add Contract Work Button Event */

  addButton.addEventListener("click", addContractWork);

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

    document.getElementById("coach_number").focus();
  });

  /* =====================================
       Temporary Save Function
       ===================================== */

  form.addEventListener("submit", function (event) {
    // Prevent actual submission until
    // backend integration is completed

    event.preventDefault();

    validateDates();

    if (!form.reportValidity()) {
      return;
    }

    const coachNumber = document.getElementById("coach_number");

    if (!coachNumber.value.trim()) {
      formMessage.textContent = "Please enter a valid coach number.";

      coachNumber.focus();

      return;
    }

    const descriptions = container.querySelectorAll(
      'textarea[name="work_description"]',
    );

    for (const description of descriptions) {
      if (!description.value.trim()) {
        formMessage.textContent = "Please enter a valid work description.";

        description.focus();

        return;
      }
    }

    formMessage.textContent =
      "Form validation successful. " +
      "Database integration is pending. " +
      "No record has been saved.";
  });

  /* Initialise Page */

  validateDates();

  updateContractWorks();
});
