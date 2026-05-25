// Replace with your deployed API Gateway URL after running `sam deploy`
const API_BASE = "YOUR_API_GATEWAY_URL";

const form = document.getElementById("shorten-form");
const urlInput = document.getElementById("url-input");
const submitBtn = document.getElementById("submit-btn");
const errorMsg = document.getElementById("error-msg");
const result = document.getElementById("result");
const shortLink = document.getElementById("short-link");
const copyBtn = document.getElementById("copy-btn");
const copyConfirm = document.getElementById("copy-confirm");

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  setError("");
  result.classList.add("hidden");
  submitBtn.disabled = true;
  submitBtn.textContent = "Shortening…";

  try {
    const res = await fetch(`${API_BASE}/shorten`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: urlInput.value.trim() }),
    });

    const data = await res.json();

    if (!res.ok) {
      setError(data.error || "Something went wrong");
      return;
    }

    shortLink.href = data.shortUrl;
    shortLink.textContent = data.shortUrl;
    result.classList.remove("hidden");
    copyConfirm.classList.add("hidden");
  } catch {
    setError("Network error — is the API deployed?");
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Shorten";
  }
});

copyBtn.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(shortLink.href);
    copyConfirm.classList.remove("hidden");
    setTimeout(() => copyConfirm.classList.add("hidden"), 2000);
  } catch {
    copyConfirm.textContent = "Copy failed — select and copy manually";
    copyConfirm.classList.remove("hidden");
  }
});

function setError(msg) {
  errorMsg.textContent = msg;
  errorMsg.classList.toggle("hidden", !msg);
}
