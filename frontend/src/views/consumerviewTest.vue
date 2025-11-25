<template>
  <div>
    <section class="panel panel--header">
      <div class="panel__title">
        <h2>Available Data Assets</h2>
        <span class="chip chip--soft">Federated Catalog</span>
      </div>
      <div class="catalog-url">
        <span class="muted">Query endpoint</span>
        <code class="code-pill"
          >http://localhost/consumer/fc/api/catalog/v1alpha/catalog/query</code
        >
      </div>
    </section>

    <section class="grid">
      <template v-if="assets.length">
        <article
          v-for="asset in assets"
          :key="asset.id"
          class="card glass card--asset"
        >
          <!-- Asset card content (same as before) -->
          <div class="card__header">
            <div class="title">
              <h3>{{ asset.name || asset.id }}</h3>
              <div class="meta">
                <span class="chip">{{ asset.type || "Data Asset" }}</span>
                <span
                  class="chip"
                  :class="
                    asset.user_has_credentials ? 'chip--ok' : 'chip--warn'
                  "
                >
                  {{
                    asset.user_has_credentials
                      ? "Access Granted"
                      : "Access Restricted"
                  }}
                </span>
              </div>
            </div>
            <button
              class="icon-btn"
              :title="
                asset.user_has_credentials
                  ? 'You meet the requirements'
                  : 'View requirements'
              "
              @click="toggleShowCredentials(asset.id)"
            >
              <svg class="i" viewBox="0 0 24 24">
                <path d="M12 7v10M7 12h10" />
              </svg>
            </button>
          </div>

          <div v-if="expandedAssetId === asset.id" class="requirements-section">
            <h4>Required Credentials:</h4>
            <div
              v-if="
                asset.required_credentials &&
                asset.required_credentials.length > 0
              "
              class="requirements-list"
            >
              <div
                v-for="(credType, idx) in asset.required_credentials"
                :key="idx"
                class="requirement"
                :class="{
                  'missing-credential': isMissingCredential(asset, credType),
                }"
              >
                <span
                  class="requirement-icon"
                  :class="{
                    'missing-credential-icon': isMissingCredential(
                      asset,
                      credType
                    ),
                  }"
                >
                  {{ hasCredential(credType) ? "✓" : "✗" }}
                </span>
                <div class="credential-info">
                  <div class="credential-name">
                    {{ formatCredentialType(credType) }}
                  </div>
                  <div
                    v-if="getCredentialConstraint(asset, credType)"
                    class="credential-constraint"
                  >
                    Required: {{ getCredentialConstraint(asset, credType) }}
                  </div>
                </div>
              </div>
            </div>
            <p v-else>No specific credentials required</p>
          </div>

          <p class="desc">
            {{
              asset.description ||
              "This asset requires Membership to view and negotiate."
            }}
          </p>

          <div class="card__footer">
            <button
              class="btn btn-ghost"
              :disabled="!asset.can_contract"
              :class="!asset.can_contract ? 'btn-disabled' : ''"
              @click="$emit('request-access', asset)"
              :title="
                !asset.can_contract
                  ? 'Missing required credentials'
                  : 'Request access'
              "
            >
              Request Access
            </button>
          </div>
        </article>
      </template>

      <div v-else class="empty glass">
        <div class="emoji">📁</div>
        <h3>No assets available</h3>
        <p class="muted">No providers have shared assets with you yet.</p>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref } from "vue";

const expandedAssetId = ref(null);
const toggleShowCredentials = (assetId) => {
  expandedAssetId.value = expandedAssetId.value === assetId ? null : assetId;
};
const hasCredential = (credentialType) => {
  if (!credentialType) return false;
  return credentials.some((cred) => {
    const credTypes = Array.isArray(cred.type) ? cred.type : [cred.type];
    return credTypes.some((type) => type === credentialType);
  });
};

const isMissingCredential = (asset, credentialType) =>
  !!(
    asset &&
    credentialType &&
    asset.missing_credentials &&
    asset.missing_credentials.includes(credentialType)
  );

const getCredentialConstraint = (asset, credentialType) =>
  asset && credentialType && asset.credential_constraints
    ? asset.credential_constraints[credentialType]
    : null;

const formatCredentialType = (type) =>
  !type
    ? "Unknown"
    : type
        .split(/[_-]/)
        .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
        .join(" ");

const { assets, credentials, selectedParticipant } = defineProps({
  assets: {
    type: Array,
    default: () => [],
  },
  credentials: {
    type: Array,
    default: () => [],
  },
  selectedParticipant: {
    type: String,
    default: "",
  },
});

defineEmits(["request-access", "toggle-requirements"]);
</script>
<style>
:root {
  --bg: #0b1020;
  --bg2: #0e1428;
  --card: rgba(255, 255, 255, 0.06);
  --card-soft: rgba(255, 255, 255, 0.04);
  --stroke: rgba(255, 255, 255, 0.12);
  --txt: #e8eefc;
  --muted: black;
  --brand: #6cf3d6;
  --brand-2: #6cf3d6;
  --ok: #18c964;
  --warn: #ffb020;
  --err: #ff5d75;
  --shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
  --rad: 16px;
}
</style>

<style scoped>
/* ===== Base / Theme ===== */

* {
  box-sizing: border-box;
}
html,
body,
#app {
  height: 100%;
}
body {
  margin: 0;
  background: var(--bg);
  color: var(--txt);
  font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto,
    Helvetica, Arial;
}

.gradient-bg {
  background: radial-gradient(
      1200px 600px at 20% -10%,
      #1b2a4a 0%,
      transparent 60%
    ),
    radial-gradient(1000px 600px at 80% 10%, #0b2e2b 0%, transparent 60%),
    linear-gradient(180deg, var(--bg) 0%, var(--bg2) 100%);
  min-height: 100vh;
}

/* ===== Glass Surfaces ===== */
.glass {
  background: linear-gradient(
    180deg,
    rgba(255, 255, 255, 0.08),
    rgba(255, 255, 255, 0.04)
  );
  border: 1px solid var(--stroke);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-radius: var(--rad);
  box-shadow: var(--shadow);
}

.modal-glass {
  background: white;
  border: 1px solid var(--stroke);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-radius: var(--rad);
  box-shadow: var(--shadow);
}

.glass-header {
  background: #009688;
  border: 1px solid var(--stroke);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-radius: 0;
  box-shadow: var(--shadow);
}

.glass-soft {
  background: var(--card-soft);
  border: 1px dashed var(--stroke);
  border-radius: calc(var(--rad) - 4px);
}

/* ===== Topbar ===== */
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  gap: 16px;
  width: 100%; /* Full width */
  margin: 0; /* Remove margins */
  box-sizing: border-box; /* Include padding in width */
  padding: 30px;
}

.topbar__left {
  display: flex;
  gap: 12px;
  align-items: center;
}
.logo-badge {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, var(--brand), var(--brand-2));
  color: #0a0f1f;
  font-weight: 800;
  letter-spacing: 0.5px;
}
.brand h1 {
  font-size: 25px;
  margin: 0;
  color: white;
}
.brand p {
  margin: 2px 0 0;
  font-size: 12px;
  color: white;
}

.topbar__right {
  display: flex;
  gap: 12px;
  align-items: center;
}
.participant-select {
  display: grid;
  gap: 6px;
}
.participant-select label {
  font-size: 12px;
  color: white;
}
.select-wrap {
  position: relative;
}
.select-wrap select {
  appearance: none;
  background: var(--card);
  border: 1px solid var(--stroke);
  color: var(--txt);
  padding: 10px 36px 10px 12px;
  min-width: 260px;
  border-radius: 10px;
}
.tiny-loading {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  gap: 4px;
}
.tiny-loading .dot {
  width: 6px;
  height: 6px;
  background: var(--brand);
  border-radius: 50%;
  animation: blink 1.2s infinite;
}
.tiny-loading .dot:nth-child(2) {
  animation-delay: 0.2s;
}
.tiny-loading .dot:nth-child(3) {
  animation-delay: 0.4s;
}
@keyframes blink {
  0%,
  80%,
  100% {
    opacity: 0.2;
  }
  40% {
    opacity: 1;
  }
}

/* ===== Buttons ===== */
.btn {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  border-radius: 12px;
  padding: 10px 14px;
  font-weight: 600;
  border: 1px solid transparent;
  transition: transform 0.06s ease, background 0.2s ease, border-color 0.2s ease;
}

.btn-header {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  border-radius: 12px;
  padding: 10px 14px;
  font-weight: 600;
  border: 1px solid transparent;
  transition: transform 0.06s ease, background 0.2s ease, border-color 0.2s ease;
  margin-top: 20px;
}

.btn-primary {
  background: white;
  color: #06111d;
}
.btn-ghost {
  background: #009688;
  color: white;
  border-color: var(--stroke);
}
.btn:hover {
  transform: translateY(-1px);
}
.btn-disabled {
  opacity: 0.55;
  cursor: not-allowed;
}
.inline-loading {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

/* icon */
.i {
  width: 18px;
  height: 18px;
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
}
.icon-btn {
  width: 38px;
  height: 38px;
  display: grid;
  place-items: center;
  border-radius: 10px;
  background: var(--card);
  border: 1px solid var(--stroke);
  color: black;
}
.icon-btn--ghost {
  background: transparent;
  border-color: transparent;
}

/* ===== Layout ===== */
.container {
  padding: 0 16px 40px;
  max-width: 1280px;
  margin: 0 auto;
}
.panel {
  padding: 16px;
  margin: 10px 0 14px;
}
.panel--header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}
.panel__title {
  display: flex;
  align-items: center;
  gap: 10px;
}
.panel__title h2 {
  margin: 0;
  font-size: 18px;
}
.catalog-url {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.code-pill {
  background: var(--card);
  padding: 6px 10px;
  border-radius: 10px;
  border: 1px solid var(--stroke);
}
.muted {
  color: var(--muted);
}

/* Chips */
.chip {
  background: var(--card);
  border: 1px solid var(--stroke);
  padding: 4px 8px;
  border-radius: 999px;
  font-size: 12px;
}
.chip--soft {
  background: var(--card-soft);
}
.chip--ok {
  background-color: #ecfdf5;
  color: #047857;
}
.chip--warn {
  background: rgba(255, 176, 32, 0.14);
  border-color: rgba(255, 176, 32, 0.35);
  color: #ffdca3;
}

/* ===== Grid & Cards ===== */
.grid {
  display: grid;
  gap: 16px;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  align-items: start; /* 👈 Important: prevents equal-height stretching */
}
.card {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.card--asset {
  min-height: 220px;
}
.card__header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}
.card__header .title h3 {
  margin: 0 0 4px;
  font-size: 16px;
}
.card__header .meta {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.desc {
  margin: 2px 0 8px;
}

.req {
  padding: 12px;
  margin-top: 4px;
}
.req h4 {
  margin: 0 0 10px;
  font-size: 13px;
  color: var(--txt);
}
.req__list {
  display: grid;
  gap: 8px;
}
.req__item {
  display: grid;
  grid-template-columns: 28px 1fr;
  gap: 8px;
  padding: 10px;
  border-radius: 12px;
  background: rgba(0, 0, 0, 0.2);
  border: 1px solid var(--stroke);
}
.req__item.missing {
  background: rgba(255, 93, 117, 0.12);
  border-color: rgba(255, 93, 117, 0.35);
}
.req__icon {
  width: 28px;
  height: 28px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: var(--card);
  color: green;
}
.req__name {
  font-weight: 700;
  color: green;
}
.req__constraint {
  font-size: 12px;
  color: var(--muted);
  margin-top: 4px;
}

.card__footer {
  margin-top: auto;
  display: flex;
  justify-content: flex-end;
}

/* Empty */
.empty {
  padding: 40px;
  text-align: center;
}
.empty .emoji {
  font-size: 40px;
  margin-bottom: 8px;
}

/* ===== Modal ===== */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(2, 6, 23, 0.6);
  display: grid;
  place-items: center;
  z-index: 50;
  padding: 16px;
}
.modal {
  width: 100%;
  max-width: 980px;
}
.modal--xl {
  max-width: 1040px;
}
.modal--lg {
  max-width: 860px;
}
.modal__header {
  padding: 16px;
  border-bottom: 1px solid var(--stroke);
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.modal__title {
  display: flex;
  gap: 12px;
  align-items: center;
  color: black;
}
.badge {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  background-color: #ecfdf5;
  color: #047857;
}
.badge.pulse {
  box-shadow: 0 0 0 0 rgba(108, 243, 214, 0.6);
  animation: pulse 2s infinite;
}
@keyframes pulse {
  0% {
    box-shadow: 0 0 0 0 rgba(108, 243, 214, 0.6);
  }
  70% {
    box-shadow: 0 0 0 16px rgba(108, 243, 214, 0);
  }
  100% {
    box-shadow: 0 0 0 0 rgba(108, 243, 214, 0);
  }
}

.modal__content {
  padding: 16px;
}

/* Contract progress */
.progress {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
  margin-bottom: 16px;
}
.progress__step {
  text-align: center;
  display: grid;
  gap: 6px;
  justify-items: center;
}
.progress__step .dot {
  width: 28px;
  height: 28px;
  border-radius: 999px;
  display: grid;
  place-items: center;
  background: var(--card);
  border: 1px solid var(--stroke);
}
.progress__step.active .dot {
  background: linear-gradient(135deg, var(--brand), var(--brand-2));
  color: #06111d;
  font-weight: 800;
}
.progress__step.done .dot {
  background: rgba(24, 201, 100, 0.22);
  border-color: rgba(24, 201, 100, 0.35);
}
.status {
  display: grid;
  place-items: center;
  gap: 8px;
  padding: 20px;
}
.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid rgba(255, 255, 255, 0.15);
  border-top-color: var(--brand);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}
.spinner--sm {
  width: 18px;
  height: 18px;
  border-width: 2px;
}
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.result {
  padding: 16px;
  border-radius: var(--rad);
}
.result--error {
  border: 1px solid rgba(255, 93, 117, 0.35);
  background: rgba(255, 93, 117, 0.08);
}
.result--ok {
  border: 1px solid rgba(24, 201, 100, 0.35);
  background: rgba(24, 201, 100, 0.08);
}
.big-icon {
  font-size: 42px;
  margin-bottom: 6px;
}
.big-icon.ok {
  color: var(--ok);
}

.data-preview {
  margin-top: 16px;
}
.data-preview h4 {
  margin: 0 0 8px;
}

/* Wizard */
.wizard {
  padding: 8px 16px 16px;
}
.wizard__steps {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: 10px;
  margin: 12px 0 10px;
}
.wizard__divider {
  height: 2px;
  background: var(--stroke);
  border-radius: 2px;
}
.wizard__step {
  display: flex;
  gap: 8px;
  align-items: center;
  color: var(--muted);
}
.wizard__step .dot {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  border: 1px solid var(--stroke);
  background: var(--card);
}
.wizard__step.active {
  color: black;
}
.wizard__step.active .dot {
  background: linear-gradient(135deg, var(--brand), var(--brand-2));
  color: #06111d;
  font-weight: 800;
}
.wizard__step.done .dot {
  background: rgba(24, 201, 100, 0.22);
  border-color: rgba(24, 201, 100, 0.35);
}
.wizard__content {
  margin-top: 20px;
}

.form-grid {
  display: grid;
  gap: 12px;
  grid-template-columns: 1fr 1fr;
}
.form-item {
  display: grid;
  gap: 6px;
}
.custom-input {
  border: 1px solid black; /* Border color */
  border-radius: 10px; /* Rounded corners */
  padding: 0.5rem 0.75rem; /* Spacing inside the input */
  font-size: 0.875rem;
  color: #333; /* Text color */
  background-color: #fff; /* Background color */
  outline: none; /* Remove default outline */
  transition: border-color 0.2s, box-shadow 0.2s;
}

.custom-input:focus {
  border-color: #00796b; /* Darker border on focus */
  box-shadow: 0 0 0 2px rgba(0, 150, 136, 0.2); /* Optional focus glow */
}
.form-item--full {
  grid-column: 1 / -1;
}
label {
  font-size: 12px;
  color: var(--muted);
}
.req {
  color: var(--err);
}
input,
textarea {
  width: 100%;
  background: var(--card);
  border: 1px solid var(--stroke);
  color: var(--txt);
  padding: 10px 12px;
  border-radius: 10px;
}
textarea {
  resize: vertical;
}

.policy-editor {
  display: grid;
  gap: 8px;
}
.policy-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.codearea {
  width: 100%;
  background: #0b0f1e;
  color: #c8e6ff;
  border: 1px solid #1c2a4c;
  border-radius: 12px;
  padding: 12px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas,
    "Liberation Mono", "Courier New", monospace;
  line-height: 1.4;
  outline: none;
}
.error-text {
  color: var(--err);
  font-size: 13px;
}

.wizard__footer {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 12px;
}
.wizard__footer .spacer {
  flex: 1;
}

.alert {
  margin-top: 12px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--stroke);
}
.alert--ok {
  background: rgba(24, 201, 100, 0.12);
  border-color: rgba(24, 201, 100, 0.35);
}
.alert--err {
  background: rgba(255, 93, 117, 0.12);
  border-color: rgba(255, 93, 117, 0.35);
}

/* ===== Transitions ===== */
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.18s ease;
}
.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.18s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
.slide-enter-active,
.slide-leave-active {
  transition: all 0.22s ease;
}
.slide-enter-from {
  transform: translateY(6px);
  opacity: 0;
}
.slide-leave-to {
  transform: translateY(6px);
  opacity: 0;
}
.grid {
  display: grid;
  gap: 16px;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
}

.card {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.card--asset {
  min-height: 220px;
}

.card__header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}
/* Requirements Section */
.requirements-section {
  margin: 1.25rem 0;
}

.requirements-section h4 {
  margin: 0 0 0.75rem 0;
  color: #24292f;
  font-size: 0.95em;
  font-weight: 600;
}

.requirements-list {
  margin-left: 0.5rem;
}

.requirement {
  display: flex;
  align-items: center;
  margin: 0.5rem 0;
  padding: 0.75rem;
  background-color: #f6f8fa;
  border-radius: 6px;
  font-size: 0.9em;
}

.requirement.missing-credential {
  background-color: #ffebe9;
  border-left: 3px solid #cf222e;
}

.requirement-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  margin-right: 0.75rem;
  border-radius: 50%;
  background-color: #e6f7e6;
  color: #1a7f37;
  font-weight: bold;
  font-size: 0.8em;
  flex-shrink: 0;
}

.requirement-icon.missing-credential-icon {
  background-color: #ffebe9;
  color: #cf222e;
}

.credential-info {
  display: flex;
  flex-direction: column;
}

.credential-name {
  font-weight: 600;
  margin-bottom: 0.25rem;
}

.credential-constraint {
  font-size: 0.8em;
  color: #57606a;
  font-style: italic;
}

/* Small screens */
@media (max-width: 820px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
  .topbar {
    flex-direction: column;
    align-items: stretch;
  }
  .topbar__right {
    justify-content: space-between;
  }
}
</style>
