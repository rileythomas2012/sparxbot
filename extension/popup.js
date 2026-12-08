const button = document.querySelector("#answer-button");
const status = document.querySelector("#status");
const answer = document.querySelector("#answer");
const endpoint = "http://127.0.0.1:8765/answer";

button.addEventListener("click", async () => {
  button.disabled = true;
  answer.textContent = "";
  status.textContent = "Reading the visible tab…";

  try {
    const screenshot = await chrome.tabs.captureVisibleTab(undefined, {
      format: "png",
    });
    status.textContent = "Getting the answer…";

    const response = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ image: screenshot }),
    });
    const result = await response.json();
    if (!response.ok) {
      throw new Error(result.error || `Request failed (${response.status}).`);
    }

    answer.textContent = result.answer;
    status.textContent = "";
  } catch (error) {
    status.textContent = error.message || "Could not get an answer.";
  } finally {
    button.disabled = false;
  }
});
