$(async function () {
  const sessionKey = "parkease.customer-session";
  const apiBase = "/api/registrations";
  const $form = $("#booking-form");
  const $message = $("#form-message");
  const $bookingTime = $("#booking-time");
  const $parkingDuration = $("#parking-duration");
  const $customerStatus = $("#customer-status");
  let customerSession = null;
  let bookingStatus = null;
  let remainingAtSync = 0;
  let syncedAt = Date.now();
  let boundaryRefreshRequested = false;
  let countdownTimer;
  let statusPollTimer;
  let refreshing = false;
  let actionInProgress = false;

  function localDateTimeValue(date) {
    const offset = date.getTimezoneOffset() * 60000;
    return new Date(date.getTime() - offset).toISOString().slice(0, 16);
  }

  function formatBookingTime(value) {
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return "Time unavailable";
    return new Intl.DateTimeFormat(undefined, {
      dateStyle: "medium",
      timeStyle: "short"
    }).format(date);
  }

  function showMessage(message, type) {
    $message
      .removeClass("d-none alert-success alert-danger")
      .addClass("alert-" + type)
      .text(message);
  }

  async function apiRequest(url, options, accessToken) {
    const headers = new Headers(options.headers || {});
    headers.set("Accept", "application/json");
    if (options.body) headers.set("Content-Type", "application/json");
    if (accessToken) headers.set("Authorization", "Bearer " + accessToken);

    const response = await fetch(url, { ...options, headers: headers });
    const payload = await response.json().catch(function () { return {}; });
    if (!response.ok) {
      const error = new Error(payload.error || "The parking service returned an error.");
      error.status = response.status;
      throw error;
    }
    return payload;
  }

  function renderCountdown() {
    if (!bookingStatus) return;

    const elapsedSeconds = (Date.now() - syncedAt) / 1000;
    let remaining = Math.max(0, Math.ceil(remainingAtSync - elapsedSeconds));
    if (bookingStatus.status === "expired" || bookingStatus.status === "ended") remaining = 0;

    const days = Math.floor(remaining / 86400);
    const hours = Math.floor((remaining % 86400) / 3600);
    const minutes = Math.floor((remaining % 3600) / 60);
    const seconds = remaining % 60;
    $("#countdown-days").text(String(days).padStart(2, "0"));
    $("#countdown-hours").text(String(hours).padStart(2, "0"));
    $("#countdown-minutes").text(String(minutes).padStart(2, "0"));
    $("#countdown-seconds").text(String(seconds).padStart(2, "0"));

    if (remaining === 0 && ["confirmed", "active"].includes(bookingStatus.status) && !boundaryRefreshRequested) {
      boundaryRefreshRequested = true;
      refreshCustomerStatus();
    }
  }

  function applyBookingStatus(booking) {
    bookingStatus = booking;
    remainingAtSync = Math.max(0, Number(booking.remainingSeconds) || 0);
    syncedAt = Date.now();
    boundaryRefreshRequested = remainingAtSync === 0;

    const statusLabels = {
      confirmed: "Confirmed",
      active: "Parking active",
      expired: "Parking time expired",
      ended: "Parking ended"
    };
    const labelText = booking.status === "confirmed"
      ? "Time until scheduled arrival"
      : booking.status === "active" ? "Parking time remaining"
        : booking.status === "expired" ? "Parking time expired" : "Parking session ended";
    const notes = {
      confirmed: "Countdown and booking status are provided by the parking service.",
      active: "Your parking time is active. The countdown is synchronized with the parking service.",
      expired: "Choose whether to continue booking for the same duration or exit parking.",
      ended: "Parking was marked as exited at " + formatBookingTime(booking.exitedAt) + "."
    };

    $("#status-car-number").text(booking.carNumber || "Not provided");
    $("#status-reference").text(booking.reference || "Not available");
    $("#status-booking-time").text(formatBookingTime(booking.scheduledArrival));
    $("#status-parking-end").text(formatBookingTime(booking.parkingEndsAt));
    $("#status-badge")
      .toggleClass("status-arrived", booking.status === "expired")
      .toggleClass("status-ended", booking.status === "ended")
      .text(statusLabels[booking.status] || "Booking status unavailable");
    $("#countdown-label").text(labelText);
    $("#countdown-units").attr("aria-label", labelText);
    $("#countdown-note").text(notes[booking.status] || "");
    $("#timeout-actions").toggleClass("d-none", booking.status !== "expired");
    $customerStatus.removeClass("d-none");
    renderCountdown();
  }

  async function refreshCustomerStatus() {
    if (!customerSession || refreshing || actionInProgress) return false;
    refreshing = true;
    try {
      const booking = await apiRequest(
        apiBase + "/" + encodeURIComponent(customerSession.bookingId) + "/countdown",
        { method: "GET" },
        customerSession.accessToken
      );
      applyBookingStatus(booking);
      return true;
    } catch (error) {
      showMessage("Could not load booking status: " + error.message, "danger");
      if (error.status === 401 || error.status === 403 || error.status === 404) {
        sessionStorage.removeItem(sessionKey);
        customerSession = null;
        $customerStatus.addClass("d-none");
      }
      return false;
    } finally {
      refreshing = false;
    }
  }

  function startStatusTimers() {
    clearInterval(countdownTimer);
    clearInterval(statusPollTimer);
    countdownTimer = window.setInterval(renderCountdown, 1000);
    statusPollTimer = window.setInterval(function () {
      if (bookingStatus && bookingStatus.status !== "ended") refreshCustomerStatus();
    }, 15000);
  }

  async function performCustomerAction(action) {
    if (!customerSession || actionInProgress) return;
    actionInProgress = true;
    let refreshAfterAction = false;
    $("#continue-booking, #exit-parking").prop("disabled", true);
    try {
      const booking = await apiRequest(
        apiBase + "/" + encodeURIComponent(customerSession.bookingId) + "/" + action,
        { method: "POST" },
        customerSession.accessToken
      );
      applyBookingStatus(booking);
      if (action === "continue") {
        $("#countdown-note").text("Booking continued for another " + booking.durationHours + " hour(s).");
      }
    } catch (error) {
      showMessage("Could not update parking: " + error.message, "danger");
      refreshAfterAction = true;
    } finally {
      actionInProgress = false;
      $("#continue-booking, #exit-parking").prop("disabled", false);
    }
    if (refreshAfterAction) await refreshCustomerStatus();
  }

  $("#current-year").text(new Date().getFullYear());
  $bookingTime.attr("min", localDateTimeValue(new Date()));
  $("#continue-booking").on("click", function () { performCustomerAction("continue"); });
  $("#exit-parking").on("click", function () { performCustomerAction("exit"); });

  try {
    const savedSession = JSON.parse(sessionStorage.getItem(sessionKey) || "null");
    if (savedSession && savedSession.bookingId && savedSession.accessToken) {
      customerSession = savedSession;
      $customerStatus.removeClass("d-none");
      $("#status-badge").text("Loading status…");
      if (await refreshCustomerStatus()) startStatusTimers();
    }
  } catch (error) {
    showMessage("Could not restore the customer session. Please register again.", "danger");
  }

  $form.on("submit", async function (event) {
    event.preventDefault();
    const form = this;
    if (!form.checkValidity()) {
      form.reportValidity();
      return;
    }

    const localBookingTime = $bookingTime.val();
    if (new Date(localBookingTime).getTime() <= Date.now()) {
      showMessage("Please choose a booking time in the future.", "danger");
      $bookingTime.trigger("focus");
      return;
    }

    const $submit = $(form).find("[type=submit]").prop("disabled", true);
    try {
      const booking = await apiRequest(apiBase, {
        method: "POST",
        body: JSON.stringify({
          carNumber: $("#car-number").val().trim().toUpperCase(),
          carSize: $("#car-size").val(),
          phoneNumber: $("#phone-number").val().trim(),
          bookingTime: new Date(localBookingTime).toISOString(),
          durationHours: Number($parkingDuration.val())
        })
      });
      customerSession = { bookingId: booking.bookingId, accessToken: booking.accessToken };
      sessionStorage.setItem(sessionKey, JSON.stringify(customerSession));
      applyBookingStatus(booking);
      startStatusTimers();
      showMessage("Booking confirmed. Your reference is " + booking.reference + ".", "success");
      form.reset();
      $bookingTime.attr("min", localDateTimeValue(new Date()));
      document.getElementById("customer-status").scrollIntoView({ behavior: "smooth", block: "center" });
    } catch (error) {
      showMessage("Could not register your booking: " + error.message, "danger");
    } finally {
      $submit.prop("disabled", false);
    }
  });
});
