const demos = {
  capture: [
    { text: "bash scripts/bt.sh capture --demo", className: "terminal-command" },
    { text: "CONTEXT CAPSULE", className: "terminal-heading" },
    { text: "✓ Payment retry state captured", className: "terminal-success" },
    { text: "  Branch      feature/payment-retry" },
    { text: "  Base        main @ 19a8d71" },
    { text: "  Key files   payments/retry.py" },
    { text: "              shared/user_schema.py" },
    { text: "HUMAN ATTENTION", className: "terminal-heading" },
    { text: "• Retry operations must remain idempotent." },
    { text: "• Shared user IDs are assumed to be integers." },
    { text: "✓ Capsule saved locally.", className: "terminal-success terminal-cursor" },
  ],
  change: [
    { text: "git switch main", className: "terminal-command" },
    { text: "Switched to branch 'main'", className: "terminal-success" },
    { text: "git show --stat --oneline HEAD", className: "terminal-command" },
    { text: "8f6c2a1 Migrate user identifiers to UUID" },
    { text: " shared/user_schema.py | 4 ++--", className: "terminal-warning" },
    { text: " migrations/024_user_uuid.sql | 18 ++++++++++++++++++" },
    { text: " 2 files changed, 20 insertions(+), 2 deletions(-)" },
    { text: "STATIC MEMORY IS NOW STALE", className: "terminal-heading" },
    { text: "The payment feature has not changed.", className: "terminal-evidence" },
    { text: "Its shared contract has.", className: "terminal-warning terminal-cursor" },
  ],
  resume: [
    { text: "bash scripts/bt.sh resume payment-retry --demo", className: "terminal-command" },
    { text: "× Payment Retry restored from its context capsule." },
    { text: "  Status: BLOCKED", className: "terminal-warning" },
    { text: "REPOSITORY DRIFT", className: "terminal-heading" },
    { text: "× A saved feature dependency changed:", className: "terminal-warning" },
    { text: "  shared/user_schema.py", className: "terminal-evidence" },
    { text: "YOU MUST UNDERSTAND", className: "terminal-heading" },
    { text: "1. Payment jobs depend on the shared User contract." },
    { text: "2. Existing retry payloads still contain integer IDs." },
    { text: "RECOMMENDED NEXT ACTION", className: "terminal-heading" },
    {
      text: "Review shared/user_schema.py before continuing.",
      className: "terminal-success terminal-cursor",
    },
  ],
};

const terminalBody = document.querySelector("[data-terminal-body]");
const terminalPanel = document.querySelector("#terminal-output");
const stageButtons = [...document.querySelectorAll("[data-stage]")];

function renderStage(stage) {
  terminalBody.replaceChildren();
  demos[stage].forEach((line, index) => {
    const item = document.createElement("p");
    item.className = `terminal-line ${line.className || ""}`;
    item.textContent = line.text;
    item.style.opacity = "0";
    item.style.transform = "translateY(3px)";
    terminalBody.appendChild(item);
    window.setTimeout(() => {
      item.style.transition = "opacity 160ms ease, transform 160ms ease";
      item.style.opacity = "1";
      item.style.transform = "translateY(0)";
    }, index * 42);
  });

  stageButtons.forEach((button) => {
    const active = button.dataset.stage === stage;
    button.classList.toggle("is-active", active);
    button.setAttribute("aria-selected", String(active));
    if (active) {
      terminalPanel.setAttribute("aria-labelledby", button.id);
    }
  });
}

stageButtons.forEach((button) => {
  button.addEventListener("click", () => renderStage(button.dataset.stage));
});

const copyButton = document.querySelector("[data-copy-command]");
const command = document.querySelector("[data-command]");

copyButton.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(command.textContent);
    copyButton.textContent = "Copied";
    window.setTimeout(() => {
      copyButton.textContent = "Copy";
    }, 1600);
  } catch {
    copyButton.textContent = "Select";
    const range = document.createRange();
    range.selectNodeContents(command);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
  }
});

renderStage("resume");
