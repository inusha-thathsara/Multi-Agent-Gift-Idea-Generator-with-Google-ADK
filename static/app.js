const presets = {
  sister: {
    description: "29-year-old sister who loves specialty pour-over coffee, indoor botanical plants, and cozy fiction books, but dislikes clutter, plastic knick-knacks, and electronics.",
    relationship: "Sister",
    occasion: "Birthday",
    budget: 45,
    currency: "USD"
  },
  tech: {
    description: "24-year-old roommate who is a software engineer, loves mechanical keyboards, roguelike indie games, and minimalist desk setups. Dislikes bulky decorative items and generic gift cards.",
    relationship: "Best Friend",
    occasion: "Graduation / Promotion",
    budget: 75,
    currency: "USD"
  },
  eco: {
    description: "55-year-old mother who is passionate about zero-waste living, sourdough baking, herbal tea blending, and gardening. Strictly avoids synthetic fragrances and single-use packaging.",
    relationship: "Mom / Mother",
    occasion: "Mother's Day / Birthday",
    budget: 35,
    currency: "USD"
  },
  dad: {
    description: "60-year-old father who loves hiking national parks, bird watching, and backyard BBQ grilling. Dislikes delicate indoor decorations and novelty gag gifts.",
    relationship: "Dad / Father",
    occasion: "Father's Day / Christmas",
    budget: 100,
    currency: "USD"
  }
};

let currentResults = null;

function updateBudgetValue(value) {
  const currency = document.getElementById("currency-input").value;
  const currencySymbols = {
    USD: "$",
    EUR: "€",
    GBP: "£",
    CAD: "C$",
    AUD: "A$",
    INR: "₹"
  };
  const sym = currencySymbols[currency] || `${currency} `;
  document.getElementById("budget-value-display").innerText = `${sym}${value}`;
}

function loadPreset(key) {
  const preset = presets[key];
  if (!preset) return;

  document.getElementById("recipient-input").value = preset.description;
  document.getElementById("relationship-input").value = preset.relationship;
  document.getElementById("occasion-input").value = preset.occasion;
  document.getElementById("budget-slider").value = preset.budget;
  document.getElementById("currency-input").value = preset.currency;
  updateBudgetValue(preset.budget);
}

function setPipelineStepState(stepIndex, state) {
  // state: 'ready', 'active', 'completed', 'waiting'
  const node = document.getElementById(`node-step-${stepIndex}`);
  const status = document.getElementById(`status-step-${stepIndex}`);
  if (!node || !status) return;

  node.classList.remove("active", "completed");

  if (state === "active") {
    node.classList.add("active");
    status.innerText = "In Progress...";
  } else if (state === "completed") {
    node.classList.add("completed");
    status.innerText = "Done ✓";
  } else if (state === "waiting") {
    status.innerText = "Waiting";
  } else {
    status.innerText = "Ready";
  }

  // Update connector lines
  const conn12 = document.getElementById("conn-1-2");
  const conn23 = document.getElementById("conn-2-3");
  if (conn12) {
    if (stepIndex >= 2 && state !== "waiting") conn12.classList.add("active");
    else if (stepIndex === 1 && state !== "completed") conn12.classList.remove("active");
  }
  if (conn23) {
    if (stepIndex >= 3 && state !== "waiting") conn23.classList.add("active");
    else if (stepIndex <= 2) conn23.classList.remove("active");
  }
}

function switchTab(tabKey) {
  const tabs = ["final", "ideas", "profile"];
  tabs.forEach(t => {
    const btn = document.getElementById(`tab-btn-${t}`);
    const content = document.getElementById(`tab-content-${t}`);
    if (t === tabKey) {
      btn?.classList.add("active");
      content?.classList.remove("hidden");
      content?.classList.add("active");
    } else {
      btn?.classList.remove("active");
      content?.classList.add("hidden");
      content?.classList.remove("active");
    }
  });
}

async function handleFormSubmit(event) {
  event.preventDefault();

  const recipientInput = document.getElementById("recipient-input").value.trim();
  const occasion = document.getElementById("occasion-input").value;
  const relationship = document.getElementById("relationship-input").value;
  const budget = parseFloat(document.getElementById("budget-slider").value);
  const currency = document.getElementById("currency-input").value;
  const generateBtn = document.getElementById("generate-button");

  if (!recipientInput) {
    alert("Please provide a description of who you are shopping for.");
    return;
  }

  // UI Updates: Loading state
  generateBtn.disabled = true;
  document.getElementById("empty-state").classList.add("hidden");
  document.getElementById("results-view").classList.add("hidden");
  document.getElementById("loading-state").classList.remove("hidden");

  // Step 1: Active
  setPipelineStepState(1, "active");
  setPipelineStepState(2, "waiting");
  setPipelineStepState(3, "waiting");

  // Step progression updates for UI responsiveness while backend processes
  const timer1 = setTimeout(() => {
    setPipelineStepState(1, "completed");
    setPipelineStepState(2, "active");
    document.getElementById("loading-step-title").innerText = "Brainstorming creative gift ideas...";
    document.getElementById("loading-step-desc").innerText = "Exploring unique and tailored gift concepts.";
  }, 3500);

  const timer2 = setTimeout(() => {
    setPipelineStepState(2, "completed");
    setPipelineStepState(3, "active");
    document.getElementById("loading-step-title").innerText = "Auditing prices & curating final picks...";
    document.getElementById("loading-step-desc").innerText = `Verifying items strictly fit your ${currency} ${budget} budget ceiling.`;
  }, 7500);

  try {
    const response = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        recipient_input: recipientInput,
        occasion: occasion,
        relationship: relationship,
        budget_limit: budget,
        currency: currency
      })
    });

    clearTimeout(timer1);
    clearTimeout(timer2);

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || "Unable to generate gift recommendations.");
    }

    const data = await response.json();
    currentResults = data;

    // Complete all step nodes
    setPipelineStepState(1, "completed");
    setPipelineStepState(2, "completed");
    setPipelineStepState(3, "completed");

    // Render markdown results
    const profileMd = data.steps?.profile_analyzer?.output || "No profile details available.";
    const ideasMd = data.steps?.idea_finder?.output || "No candidate ideas available.";
    const finalMd = data.steps?.budget_filter?.output || "No final recommendations available.";

    document.getElementById("profile-analysis-content").innerHTML = marked.parse(profileMd);
    document.getElementById("candidate-ideas-content").innerHTML = marked.parse(ideasMd);
    document.getElementById("final-report-content").innerHTML = marked.parse(finalMd);

    // Show export toolbar
    document.getElementById("export-toolbar")?.classList.remove("hidden");

    // Switch view
    document.getElementById("loading-state").classList.add("hidden");
    document.getElementById("results-view").classList.remove("hidden");
    switchTab("final");

  } catch (error) {
    clearTimeout(timer1);
    clearTimeout(timer2);
    setPipelineStepState(1, "ready");
    setPipelineStepState(2, "waiting");
    setPipelineStepState(3, "waiting");
    document.getElementById("loading-state").classList.add("hidden");
    document.getElementById("empty-state").classList.remove("hidden");
    alert(`Could not generate gifts: ${error.message}`);
  } finally {
    generateBtn.disabled = false;
  }
}

// Toast Notification Helper
function showToast(message, duration = 3000) {
  const toast = document.getElementById("toast-notification");
  if (!toast) return;
  toast.innerText = message;
  toast.classList.remove("hidden");
  setTimeout(() => {
    toast.classList.add("hidden");
  }, duration);
}

// Copy Results to Clipboard
async function copyResultsToClipboard() {
  if (!currentResults) {
    alert("No recommendations generated yet to copy.");
    return;
  }

  const finalMd = currentResults.steps?.budget_filter?.output || "";
  const profileMd = currentResults.steps?.profile_analyzer?.output || "";
  
  const textToCopy = `🎁 GIFT RECOMMENDATIONS REPORT\nRecipient: ${currentResults.recipient_input}\nOccasion: ${currentResults.occasion} (${currentResults.relationship})\nBudget Limit: ${currentResults.budget_limit} ${currentResults.currency}\n\n${finalMd}`;

  try {
    await navigator.clipboard.writeText(textToCopy);
    showToast("📋 Report copied to clipboard!");
  } catch (err) {
    // Fallback for non-HTTPS or older browsers
    const textarea = document.createElement("textarea");
    textarea.value = textToCopy;
    document.body.appendChild(textarea);
    textarea.select();
    document.execCommand("copy");
    document.body.removeChild(textarea);
    showToast("📋 Report copied to clipboard!");
  }
}

// Export as Markdown File
function exportResultsAsMarkdown() {
  if (!currentResults) {
    alert("No recommendations generated yet to export.");
    return;
  }

  const recipient = currentResults.recipient_input;
  const occasion = currentResults.occasion;
  const relationship = currentResults.relationship;
  const budget = currentResults.budget_limit;
  const currency = currentResults.currency;
  const profileMd = currentResults.steps?.profile_analyzer?.output || "";
  const ideasMd = currentResults.steps?.idea_finder?.output || "";
  const finalMd = currentResults.steps?.budget_filter?.output || "";

  const fileContent = `# Gift Recommendations Report

**Recipient Details:** ${recipient}
**Relationship:** ${relationship}
**Occasion:** ${occasion}
**Budget Ceiling:** ${budget} ${currency}
**Generated Date:** ${new Date().toLocaleDateString()}

---

${finalMd}

---

## 💡 Candidate Ideation Log
${ideasMd}

---

## 👤 Recipient Persona Profile
${profileMd}
`;

  const blob = new Blob([fileContent], { type: "text/markdown;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  const filename = `Gift_Recommendations_${relationship}_${Date.now()}.md`;
  link.setAttribute("href", url);
  link.setAttribute("download", filename);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
  showToast(`📥 Exported ${filename}`);
}

// Export as JSON File
function exportResultsAsJSON() {
  if (!currentResults) {
    alert("No recommendations generated yet to export.");
    return;
  }

  const exportPayload = {
    metadata: {
      generator: "GiftAdvisor AI",
      exportedAt: new Date().toISOString(),
    },
    ...currentResults
  };

  const blob = new Blob([JSON.stringify(exportPayload, null, 2)], { type: "application/json;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  const filename = `gift_recommendations_${Date.now()}.json`;
  link.setAttribute("href", url);
  link.setAttribute("download", filename);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
  showToast(`💾 Exported ${filename}`);
}

// Initial setup
document.addEventListener("DOMContentLoaded", () => {
  updateBudgetValue(document.getElementById("budget-slider").value);
});
