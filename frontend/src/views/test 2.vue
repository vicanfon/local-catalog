<template>
  <div class="app">
    <!-- Top Bar -->
    <header class="topbar glass-header">
      <div class="topbar__left">
        <div class="logo-badge">
          <span>LC</span>
        </div>
        <div class="brand">
          <h1>Local Catalog</h1>
          <p>Discover & govern your data assets</p>
        </div>
      </div>

      <div class="topbar__right">
        <div class="participant-select">
          <label>Participant</label>
          <div class="select-wrap">
            <select v-model="selectedParticipant" @change="loadParticipantData">
              <option
                v-for="participant in participants"
                :key="participant.id"
                :value="participant.id"
              >
                {{ participant.name }}
              </option>
            </select>
            <div
              class="tiny-loading"
              v-if="
                loading.credentials || loading.assets || loading.participants
              "
            >
              <div class="dot"></div>
              <div class="dot"></div>
              <div class="dot"></div>
            </div>
          </div>
        </div>

        <button class="btn btn-primary" @click="openAssetWizard">
          <svg class="i" viewBox="0 0 24 24" aria-hidden="true">
            <path d="M12 5v14M5 12h14" />
          </svg>
          Add Asset
        </button>
      </div>
    </header>

    <!-- Main Content -->
    <main class="container">
      <section class="panel panel--header">
        <div class="panel__title">
          <h2>Available Data Assets</h2>
          <span class="chip chip--soft">Catalog</span>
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
                @click="
                  assetShowReq = assetShowReq === asset.id ? null : asset.id
                "
              >
                <svg class="i" viewBox="0 0 24 24">
                  <path d="M12 7v10M7 12h10" />
                </svg>
              </button>
            </div>

            <p class="desc">
              {{
                asset.description ||
                "This asset requires Membership to view and negotiate."
              }}
            </p>

            <transition name="fade">
              <div v-if="assetShowReq === asset.id" class="req glass-soft">
                <h4>Required Credentials</h4>
                <div
                  v-if="asset.required_credentials?.length"
                  class="req__list"
                >
                  <div
                    v-for="(credType, idx) in asset.required_credentials"
                    :key="idx"
                    class="req__item"
                    :class="{ missing: isMissingCredential(asset, credType) }"
                  >
                    <div class="req__icon">
                      <span v-if="hasCredential(credType)">✓</span>
                      <span v-else>✗</span>
                    </div>
                    <div class="req__info">
                      <div class="req__name">
                        {{ formatCredentialType(credType) }}
                      </div>
                      <div
                        v-if="getCredentialConstraint(asset, credType)"
                        class="req__constraint"
                      >
                        Required: {{ getCredentialConstraint(asset, credType) }}
                      </div>
                    </div>
                  </div>
                </div>
                <p v-else class="muted">No specific credentials required</p>
              </div>
            </transition>

            <div class="card__footer">
              <button
                class="btn btn-ghost"
                :disabled="!asset.can_contract"
                :class="!asset.can_contract ? 'btn-disabled' : ''"
                @click="openContractModal(asset)"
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
          <p class="muted">Add a new asset or check back later.</p>
        </div>
      </section>
    </main>

    <!-- Request Access Modal -->
    <transition name="modal">
      <div
        v-if="showContractModal"
        class="modal-overlay"
        @click.self="closeModal"
      >
        <div class="modal glass modal--xl">
          <div class="modal__header">
            <div class="modal__title">
              <div class="badge pulse">
                <svg class="i" viewBox="0 0 24 24">
                  <path
                    d="M12 2v4M12 18v4M2 12h4M18 12h4M4.9 4.9l2.8 2.8M16.3 16.3l2.8 2.8M4.9 19.1l2.8-2.8M16.3 7.7l2.8-2.8"
                  />
                </svg>
              </div>
              <div>
                <h2>{{ modalTitle }}</h2>
                <p class="muted">
                  We’ll negotiate a contract and pull data securely.
                </p>
              </div>
            </div>
            <button
              class="icon-btn icon-btn--ghost"
              @click="closeModal"
              aria-label="Close"
            >
              <svg class="i" viewBox="0 0 24 24">
                <path d="M6 6l12 12M6 18L18 6" />
              </svg>
            </button>
          </div>

          <div class="modal__content">
            <div
              v-if="
                contractStatus.step !== 'completed' &&
                contractStatus.step !== 'error'
              "
              class="progress"
            >
              <div
                class="progress__step"
                :class="{
                  active: contractStatus.step === 'initiating',
                  done: contractStatus.step !== 'initiating',
                }"
              >
                <div class="dot">1</div>
                <span>Initiating</span>
              </div>
              <div
                class="progress__step"
                :class="{
                  active: contractStatus.step === 'negotiating',
                  done: ['transferring', 'downloading'].includes(
                    contractStatus.step
                  ),
                }"
              >
                <div class="dot">2</div>
                <span>Negotiating</span>
              </div>
              <div
                class="progress__step"
                :class="{
                  active: contractStatus.step === 'transferring',
                  done: contractStatus.step === 'downloading',
                }"
              >
                <div class="dot">3</div>
                <span>Transfer Init</span>
              </div>
              <div
                class="progress__step"
                :class="{ active: contractStatus.step === 'downloading' }"
              >
                <div class="dot">4</div>
                <span>Downloading</span>
              </div>
            </div>

            <div
              v-if="
                contractStatus.step !== 'completed' &&
                contractStatus.step !== 'error'
              "
              class="status glass-soft"
            >
              <div class="spinner"></div>
              <p>{{ contractStatus.message }}</p>
            </div>

            <div
              v-if="contractStatus.step === 'error'"
              class="result result--error glass-soft"
            >
              <div class="big-icon">❌</div>
              <h3>Something went wrong</h3>
              <p class="muted">{{ contractStatus.message }}</p>
              <button class="btn btn-primary" @click="closeModal">Close</button>
            </div>

            <div
              v-if="contractStatus.step === 'completed'"
              class="result result--ok glass-soft"
            >
              <div class="big-icon ok">✓</div>
              <h3>Access granted & data retrieved</h3>
              <p class="muted">
                Contract finalized and data transfer completed.
              </p>

              <div v-if="retrievedData" class="data-preview">
                <h4>Data Preview</h4>
                <json-data-viewer
                  :data="retrievedData"
                  :rows-per-page="10"
                  :page-size-options="[5, 10, 25, 50]"
                />
              </div>

              <div class="actions">
                <button class="btn btn-ghost" @click="closeModal">Close</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </transition>

    <!-- Add Asset Wizard Modal -->
    <transition name="modal">
      <div
        v-if="showAssetWizard"
        class="modal-overlay"
        @click.self="closeAssetWizard"
      >
        <div class="modal glass modal--lg">
          <div class="modal__header">
            <div class="modal__title">
              <div class="badge">
                <svg class="i" viewBox="0 0 24 24">
                  <path d="M4 7h16M4 12h16M4 17h16" />
                </svg>
              </div>
              <div>
                <h2>Create New Asset</h2>
                <p class="muted">
                  Define the asset, then configure a policy for contracts.
                </p>
              </div>
            </div>
            <button
              class="icon-btn icon-btn--ghost"
              @click="closeAssetWizard"
              aria-label="Close"
            >
              <svg class="i" viewBox="0 0 24 24">
                <path d="M6 6l12 12M6 18L18 6" />
              </svg>
            </button>
          </div>

          <div class="wizard">
            <div class="wizard__steps">
              <div
                class="wizard__step"
                :class="{ active: wizardStep === 1, done: wizardStep > 1 }"
              >
                <span class="dot">1</span><span>Asset Info</span>
              </div>
              <div class="wizard__divider"></div>
              <div class="wizard__step" :class="{ active: wizardStep === 2 }">
                <span class="dot">2</span><span>Policy Creation</span>
              </div>
            </div>

            <div class="wizard__content">
              <!-- Step 1: Asset Info -->
              <transition name="slide" mode="out-in">
                <div v-if="wizardStep === 1" key="step1" class="form-grid">
                  <div class="form-item">
                    <label>Asset Name <span class="req">*</span></label>
                    <input
                      v-model="newAsset.name"
                      type="text"
                      placeholder="e.g., orders-api"
                    />
                  </div>
                  <div class="form-item">
                    <label>Type</label>
                    <input
                      v-model="newAsset.type"
                      type="text"
                      placeholder="e.g., API, Dataset, Stream"
                    />
                  </div>
                  <div class="form-item form-item--full">
                    <label>Endpoint URL <span class="req">*</span></label>
                    <input
                      v-model="newAsset.endpoint"
                      type="text"
                      placeholder="https://provider/api/orders"
                    />
                  </div>
                  <div class="form-item form-item--full">
                    <label>Description</label>
                    <textarea
                      v-model="newAsset.description"
                      rows="3"
                      placeholder="Short description of the asset"
                    ></textarea>
                  </div>
                </div>
              </transition>

              <!-- Step 2: Policy -->
              <transition name="slide" mode="out-in">
                <div v-if="wizardStep === 2" key="step2" class="policy-editor">
                  <div class="policy-head">
                    <div>
                      <h3>Policy JSON</h3>
                      <p class="muted">
                        Adjust as needed or keep the default below.
                      </p>
                    </div>
                    <button class="btn btn-ghost" @click="resetDefaultPolicy">
                      Reset to Default
                    </button>
                  </div>
                  <textarea
                    v-model="policyRaw"
                    class="codearea"
                    rows="12"
                    spellcheck="false"
                  ></textarea>
                  <p v-if="policyError" class="error-text">
                    Invalid JSON: {{ policyError }}
                  </p>
                </div>
              </transition>
            </div>

            <div class="wizard__footer">
              <button class="btn btn-ghost" @click="closeAssetWizard">
                Cancel
              </button>
              <div class="spacer"></div>
              <button
                v-if="wizardStep === 2"
                class="btn btn-ghost"
                @click="wizardStep = 1"
              >
                Back
              </button>
              <button
                v-if="wizardStep === 1"
                class="btn btn-primary"
                @click="goToPolicyStep"
              >
                Continue
              </button>
              <button
                v-else
                class="btn btn-primary"
                :disabled="isRegistering"
                @click="registerAssetWizard"
              >
                <span v-if="!isRegistering">Create Asset</span>
                <span v-else class="inline-loading">
                  <div class="spinner spinner--sm"></div>
                  Creating...
                </span>
              </button>
            </div>

            <transition name="fade">
              <div
                v-if="registrationStatus.message"
                class="alert"
                :class="
                  registrationStatus.type === 'success'
                    ? 'alert--ok'
                    : 'alert--err'
                "
              >
                {{ registrationStatus.message }}
              </div>
            </transition>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
/**
 * Modern Vue redesign for Local Catalog:
 * - Keeps all existing functionality and endpoints.
 * - New Request Access modal + animated progress.
 * - New Add Asset Wizard (2 steps), sending policy_raw along with existing payload.
 */
import { ref, onMounted } from "vue";
import axios from "axios";
import { API_BASE_URL, CONSUMER_FEDERATED_CATALOG } from "../config";

// ----- State -----
const credentials = ref([]);
const assets = ref([]);
const retrievedData = ref(null);
const selectedParticipant = ref("did:web:consumer-identityhub%3A7083:consumer");
const participants = ref([
  {
    id: "did:web:consumer-identityhub%3A7083:consumer",
    name: "Default Consumer",
  },
]);

const loading = ref({
  credentials: false,
  assets: false,
  contract: false,
  participants: false,
});

// show requirements per-asset toggle
const assetShowReq = ref(null);

// ----- Add Asset Wizard -----
const showAssetWizard = ref(false);
const wizardStep = ref(1);
const isRegistering = ref(false);
const newAsset = ref({ name: "", description: "", type: "", endpoint: "" });

const defaultPolicyRaw = `{
  "@context": [
    "https://w3id.org/edc/connector/management/v0.0.1"
  ],
  "@type": "PolicyDefinition",
  "@id": "require-dataprocessor",
  "policy": {
    "@type": "Set",
    "obligation": [
      {
        "action": "use",
        "constraint": {
          "leftOperand": "DataAccess.limit",
          "operator": "eq",
          "rightOperand": "100"
        }
      }
    ]
  }
}`;
const policyRaw = ref(defaultPolicyRaw);
const policyError = ref("");
const registrationStatus = ref({ type: "", message: "" });

// ----- Contract Modal -----
const showContractModal = ref(false);
const modalTitle = ref("Contract Negotiation");
const currentAsset = ref(null);
const contractStatus = ref({
  step: "initiating", // initiating, negotiating, transferring, downloading, completed, error
  message: "Initiating contract negotiation...",
  negotiationId: null,
  contractAgreementId: null,
  transferId: null,
  error: null,
});
const pollIntervals = ref({ negotiation: null, transfer: null });

// ----- Helpers (unchanged logic) -----
const formatKey = (key) =>
  key
    .replace(/([A-Z])/g, " $1")
    .replace(/^./, (str) => str.toUpperCase())
    .replace("Odrl", "ODRL")
    .replace("Dct", "DCT");

const formatCredentialType = (type) =>
  !type
    ? "Unknown"
    : type
        .split(/[_-]/)
        .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
        .join(" ");

const hasCredential = (credentialType) => {
  if (!credentialType) return false;
  return credentials.value.some((cred) => {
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

// ----- Data Fetch -----
const loadParticipantData = async () => {
  try {
    loading.value.credentials = true;
    loading.value.assets = true;
    const [credsRes, assetsRes] = await Promise.all([
      axios.get(
        `${API_BASE_URL}/credentials?participant_id=${encodeURIComponent(
          selectedParticipant.value
        )}`
      ),
      axios.get(
        `${API_BASE_URL}/assets?consumer_did=${encodeURIComponent(
          selectedParticipant.value
        )}`
      ),
    ]);
    credentials.value = credsRes.data;
    assets.value = assetsRes.data;
  } catch (error) {
    console.error("Error fetching data:", error);
    alert(
      "Failed to load data. Make sure the backend server is running on " +
        API_BASE_URL
    );
  } finally {
    loading.value.credentials = false;
    loading.value.assets = false;
  }
};

const loadParticipants = async () => {
  try {
    loading.value.participants = true;
    const response = await axios.get(`${API_BASE_URL}/participants`);
    if (response.data && Array.isArray(response.data)) {
      participants.value = response.data.map((p) => ({
        id: p.participantContextId,
        name: p.did.split(":").pop() || p.participantContextId,
      }));
      if (!participants.value.length) {
        participants.value = [
          {
            id: "did:web:consumer-identityhub%3A7083:consumer",
            name: "Default Consumer",
          },
        ];
      }
      const exists = participants.value.some(
        (p) => p.id === selectedParticipant.value
      );
      if (!exists && participants.value.length)
        selectedParticipant.value = participants.value[0].id;
    }
  } catch (error) {
    console.error("Error fetching participants:", error);
    participants.value = [
      {
        id: "did:web:consumer-identityhub%3A7083:consumer",
        name: "Default Consumer",
      },
    ];
  } finally {
    loading.value.participants = false;
  }
};

// ----- Add Asset Wizard Controls -----
function openAssetWizard() {
  resetAssetForm();
  showAssetWizard.value = true;
}
function closeAssetWizard() {
  showAssetWizard.value = false;
}

function resetDefaultPolicy() {
  policyRaw.value = defaultPolicyRaw;
  policyError.value = "";
}

function resetAssetForm() {
  wizardStep.value = 1;
  newAsset.value = { name: "", description: "", type: "", endpoint: "" };
  registrationStatus.value = { type: "", message: "" };
  resetDefaultPolicy();
}

function goToPolicyStep() {
  // basic validation
  if (!newAsset.value.name || !newAsset.value.endpoint) {
    registrationStatus.value = {
      type: "error",
      message: "Name and Endpoint are required fields",
    };
    return;
  }
  registrationStatus.value = { type: "", message: "" };
  wizardStep.value = 2;
}

async function registerAssetWizard() {
  // validate JSON
  policyError.value = "";
  try {
    JSON.parse(policyRaw.value);
  } catch (e) {
    policyError.value = String(e.message || e);
    return;
  }

  isRegistering.value = true;
  registrationStatus.value = { type: "", message: "" };

  try {
    // keep existing payload fields; also attach policy_raw for your backend
    const response = await axios.post(`${API_BASE_URL}/assets/register`, {
      name: newAsset.value.name,
      description: newAsset.value.description,
      type: newAsset.value.type,
      endpoint: newAsset.value.endpoint,
      participant_id: selectedParticipant.value,
      policy_raw: policyRaw.value, // <— new: you can start using this in backend
    });

    if (response.data.success) {
      registrationStatus.value = {
        type: "success",
        message: "Asset registered successfully!",
      };
      await loadParticipants();
      await loadParticipantData();
      setTimeout(() => {
        closeAssetWizard();
        resetAssetForm();
      }, 1200);
    } else {
      registrationStatus.value = {
        type: "error",
        message: response.data.error || "Failed to register asset",
      };
    }
  } catch (error) {
    console.error("Error registering asset:", error);
    registrationStatus.value = {
      type: "error",
      message:
        error.response?.data?.message ||
        "An error occurred while registering the asset",
    };
  } finally {
    isRegistering.value = false;
  }
}

// ----- Contract Modal Flow (kept, re-skinned) -----
function openContractModal(asset) {
  currentAsset.value = asset;
  modalTitle.value = `Request Access: ${asset.name || asset.id}`;
  showContractModal.value = true;

  contractStatus.value = {
    step: "initiating",
    message: "Initiating contract negotiation...",
    negotiationId: null,
    contractAgreementId: null,
    transferId: null,
    error: null,
  };

  clearPollingIntervals();
  establishContract(asset.id);
}

function closeModal() {
  showContractModal.value = false;
  clearPollingIntervals();
}

function clearPollingIntervals() {
  if (pollIntervals.value.negotiation) {
    clearInterval(pollIntervals.value.negotiation);
    pollIntervals.value.negotiation = null;
  }
  if (pollIntervals.value.transfer) {
    clearInterval(pollIntervals.value.transfer);
    pollIntervals.value.transfer = null;
  }
}

async function establishContract(assetId) {
  try {
    loading.value.contract = true;
    contractStatus.value.step = "initiating";
    contractStatus.value.message = "Initiating contract negotiation...";

    const res = await axios.post(`${API_BASE_URL}/contract`, {
      asset_id: assetId,
    });

    if (res.data.success) {
      contractStatus.value.negotiationId = res.data.negotiation_id;
      contractStatus.value.step = "negotiating";
      contractStatus.value.message = "Contract negotiation in progress...";
      pollNegotiationStatus(res.data.contract_agreement_id, assetId);
    } else {
      contractStatus.value.step = "error";
      contractStatus.value.message =
        res.data.error || "Failed to establish contract";
    }
  } catch (error) {
    console.error("Error establishing contract:", error);
    contractStatus.value.step = "error";
    contractStatus.value.message =
      error.response?.data?.detail ||
      error.message ||
      "An unknown error occurred";
  } finally {
    loading.value.contract = false;
  }
}

async function pollNegotiationStatus(contractAgreementId, assetId) {
  if (pollIntervals.value.negotiation) {
    clearInterval(pollIntervals.value.negotiation);
    pollIntervals.value.negotiation = null;
  }
  contractStatus.value.contractAgreementId = contractAgreementId;
  contractStatus.value.step = "transferring";
  contractStatus.value.message = "Initiating data transfer...";
  await initiateTransfer(contractAgreementId, currentAsset.value);
}

async function initiateTransfer(contractAgreementId, asset) {
  const assetId = asset.id;
  try {
    const transferRequest = {
      "@context": {
        "@vocab": "https://w3id.org/edc/v0.0.1/ns/",
        edc: "https://w3id.org/edc/v0.0.1/ns/",
        tx: "https://w3id.org/tractusx/v0.0.1/ns/",
      },
      "@type": "TransferRequest",
      assetId,
      contractId: contractAgreementId,
      connectorId: "provider",
      connectorAddress: "http://provider-qna-controlplane:8082/api/dsp",
      protocol: "dataspace-protocol-http",
      dataDestination: {
        "@type": "DataAddress",
        type: "HttpProxy",
      },
    };

    const res = await axios.post(
      `${API_BASE_URL}/contract/transfer`,
      transferRequest
    );

    if (res.data.success) {
      contractStatus.value.transferId = res.data.transfer_id;
      contractStatus.value.step = "downloading";
      contractStatus.value.message =
        "Transfer initiated, checking transfer status...";
      pollTransferStatus(res.data.transfer_id);
    } else {
      contractStatus.value.step = "error";
      contractStatus.value.message =
        res.data.error || "Failed to initiate transfer";
    }
  } catch (error) {
    console.error("Error initiating transfer:", error);
    contractStatus.value.step = "error";
    contractStatus.value.message =
      error.response?.data?.detail ||
      error.message ||
      "Error initiating transfer";
  }
}

async function pollTransferStatus(transferId) {
  if (pollIntervals.value.transfer) clearInterval(pollIntervals.value.transfer);
  pollIntervals.value.transfer = setInterval(async () => {
    try {
      await getTransferredData(transferId);
    } catch (error) {
      console.error("Error polling transfer status:", error);
      clearInterval(pollIntervals.value.transfer);
      pollIntervals.value.transfer = null;
      contractStatus.value.step = "error";
      contractStatus.value.message =
        error.response?.data?.detail ||
        error.message ||
        "Error checking transfer status";
    }
  }, 2000);
}

async function getTransferredData(transferId) {
  try {
    const dataRes = await axios.get(
      `${API_BASE_URL}/contract/data/${transferId}`
    );
    retrievedData.value = dataRes.data;
    contractStatus.value.step = "completed";
    contractStatus.value.message = "Data transfer completed successfully";
    if (typeof retrievedData.value === "object") {
      contractStatus.value.data = JSON.stringify(retrievedData.value, null, 2);
    } else {
      contractStatus.value.data = retrievedData.value;
    }
  } catch (error) {
    console.error("Error getting transferred data:", error);
    contractStatus.value.step = "error";
    contractStatus.value.message =
      error.response?.data?.detail || error.message || "Error retrieving data";
  }
}

// ----- Mount -----
onMounted(async () => {
  await loadParticipants();
  await loadParticipantData();
});
</script>

<style>
:root {
  --bg: #0b1020;
  --bg2: #0e1428;
  --card: rgba(255, 255, 255, 0.06);
  --card-soft: rgba(255, 255, 255, 0.04);
  --stroke: rgba(255, 255, 255, 0.12);
  --txt: #e8eefc;
  --muted: #a9b4d2;
  --brand: #6cf3d6;
  --brand-2: #7aa2ff;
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

.glass-header {
  background: #009688;
  border: 1px solid var(--stroke);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-radius: var(--rad);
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
  margin: 16px;
  gap: 16px;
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
  font-size: 18px;
  margin: 0;
}
.brand p {
  margin: 2px 0 0;
  font-size: 12px;
  color: var(--muted);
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
  color: var(--muted);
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
  color: var(--txt);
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
  background: rgba(24, 201, 100, 0.12);
  border-color: rgba(24, 201, 100, 0.35);
  color: #8cf8bd;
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
  color: var(--muted);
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
}
.req__name {
  font-weight: 700;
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
}
.badge {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, var(--brand), var(--brand-2));
  color: #06111d;
  font-weight: 800;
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
  color: var(--txt);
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
  margin-top: 10px;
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
