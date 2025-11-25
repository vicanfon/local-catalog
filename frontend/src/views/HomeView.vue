<template>
  <header class="topbar glass-header">
    <div class="topbar__left">
      <div class="brand">
        <h1>Local Catalog</h1>
        <p>Discover & govern your data assets</p>
      </div>

      <!-- Role Selector -->
    </div>

    <div class="topbar__right">
      <!-- <div class="participant-select">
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
        </div> -->

      <!-- Show "Add Asset" button only in Provider view -->
      <button
        v-if="currentView === 'provider'"
        class="btn-header btn-primary"
        @click="assetForm()"
      >
        <svg class="i" viewBox="0 0 24 24" aria-hidden="true">
          <path d="M12 5v14M5 12h14" />
        </svg>
        Add Asset
      </button>
      <dash-button
        keycloak-uri="https://keycloak.ds2.icelab.cloud"
        client-id="dashbtn"
        realm="ds2"
        redirect-uri="http://localhost:48086/idm/dataspaces"
        auth-method="login-required"
      ></dash-button>
    </div>
  </header>
  <div
    class="provider-dashboard-container"
    :class="{
      'sidebar-collapsed': isSidebarCollapsed,
      displayNone: currentView === 'asset',
    }"
  >
    <!-- Top Bar with Role Switching -->
    <button
      v-if="isMobile"
      class="mobile-menu-toggle"
      @click="isMobileSidebarOpen = !isMobileSidebarOpen"
    >
      <i class="pi pi-bars"></i>
    </button>

    <Sidebar
      v-model="currentView"
      :collapsed="isSidebarCollapsed"
      :mobile-open="isMobileSidebarOpen"
      :page="'provider'"
      @toggle-collapse="isSidebarCollapsed = !isSidebarCollapsed"
    />
    <!-- Main Content based on View -->
    <main
      class="container"
      :class="{
        displayNone: currentView === 'asset',
      }"
    >
      <!-- <div class="tab-navigation">
        <button
          class="tab-btn"
          :class="{ active: currentView === 'subscriber' }"
          @click="switchView('subscriber')"
        >
          <i class="pi pi-users"></i> Subscriber View
        </button>
        <button
          class="tab-btn"
          :class="{ active: currentView === 'provider' }"
          @click="switchView('provider')"
        >
          <i class="pi pi-users"></i> Provider View
        </button>
        <button
          class="tab-btn"
          :class="{ active: currentView === 'consumer' }"
          @click="switchView('consumer')"
        >
          <i class="pi pi-users"></i> Consumer View
        </button>
      </div> -->

      <div v-if="currentView === 'subscriber'">
        <SubscriberView
          v-model:assets="assets"
          :user="user"
          :credentials="credentials"
          :selectedParticipant="selectedParticipant"
          @request-access="openContractModal"
          @toggle-requirements="toggleRequirements"
        />
      </div>

      <div v-if="currentView === 'provider'">
        <provider-view
          :providerAssets="providerAssets"
          @refresh-assets="loadProviderAssets"
          @publish-asset="openPublishModal"
          @edit-asset="assetForm"
        />
      </div>

      <div v-if="currentView === 'asset'">
        <AssetRegistration
          v-model="currentView"
          :existingAsset="existingAsset"
        />
      </div>
      <div v-if="currentView === 'consumer'">
        <ConsumerView
          v-model:assets="assets"
          :user="user"
          :credentials="credentials"
          :selectedParticipant="selectedParticipant"
          @request-access="openContractModal"
          @toggle-requirements="toggleRequirements"
        />
      </div>
    </main>

    <!-- Publish Asset Modal -->
    <transition name="modal">
      <div
        v-if="showPublishModal"
        class="modal-overlay"
        @click.self="closePublishModal"
      >
        <div class="modal modal-glass modal--lg">
          <div class="modal__header">
            <div class="modal__title">
              <div class="badge">
                <svg class="i" viewBox="0 0 24 24">
                  <path d="M4 7h16M4 12h16M4 17h16" />
                </svg>
              </div>
              <div>
                <h2>Publish Asset: {{ selectedAsset.id }}</h2>
                <p class="muted">
                  Choose how to publish this asset with access policies
                </p>
              </div>
            </div>
            <button
              class="icon-btn icon-btn--ghost"
              @click="closePublishModal"
              aria-label="Close"
            >
              <svg class="i" viewBox="0 0 24 24">
                <path d="M6 6l12 12M6 18L18 6" />
              </svg>
            </button>
          </div>

          <div class="modal__content">
            <div class="form-grid">
              <div class="form-item form-item--full">
                <label>Publishing Method</label>
                <select v-model="publishMethod" class="custom-input">
                  <option value="default">Use Default Policy</option>
                  <option value="custom">Create Custom Policy</option>
                </select>
              </div>

              <!-- Default Policy Selection -->
              <div
                v-if="publishMethod === 'default'"
                class="form-item form-item--full"
              >
                <label>Select Default Policy</label>
                <select v-model="selectedDefaultPolicy" class="custom-input">
                  <option
                    v-for="policy in defaultPolicies"
                    :key="policy.id"
                    :value="policy.id"
                  >
                    {{ policy.name }}
                  </option>
                </select>

                <div v-if="selectedDefaultPolicy" class="policy-preview">
                  <div class="policy-btn">
                    <button
                      class="btn btn-ghost-preview"
                      @click="toggleShowPreview"
                    >
                      <div v-if="!showPreview">
                        <i class="pi pi-eye"></i> Show Preview
                      </div>
                      <div v-else>
                        <i class="pi pi-eye-slash"></i> Show Preview
                      </div>
                    </button>
                  </div>
                  <div v-if="showPreview">
                    <h4>Policy Preview</h4>
                    <pre class="code-preview">{{
                      getPolicyPreview(selectedDefaultPolicy)
                    }}</pre>
                  </div>
                </div>
              </div>

              <!-- Custom Policy Form -->
              <div
                v-if="publishMethod === 'custom'"
                class="form-item form-item--full"
              >
                <div class="policy-form">
                  <div class="form-item">
                    <label>Policy ID <span class="req">*</span></label>
                    <input
                      v-model="customPolicy.id"
                      type="text"
                      placeholder="e.g., my-custom-policy"
                      class="custom-input"
                    />
                  </div>

                  <div class="form-item">
                    <label>Action Type</label>
                    <select v-model="customPolicy.action" class="custom-input">
                      <option value="use">Use</option>
                      <option value="transfer">Transfer</option>
                      <option value="read">Read</option>
                      <option value="write">Write</option>
                    </select>
                  </div>

                  <div class="form-item">
                    <label>Constraint Type</label>
                    <select
                      v-model="customPolicy.constraintType"
                      class="custom-input"
                    >
                      <option value="single">Single Condition</option>
                      <option value="and">Multiple Conditions (AND)</option>
                      <option value="or">Multiple Conditions (OR)</option>
                    </select>
                  </div>

                  <!-- Single Constraint -->
                  <div
                    v-if="customPolicy.constraintType === 'single'"
                    class="constraint-editor"
                  >
                    <div class="form-item">
                      <label>Left Operand</label>
                      <input
                        v-model="customPolicy.constraints[0].leftOperand"
                        type="text"
                        placeholder="e.g., DataAccess.level"
                        class="custom-input"
                      />
                    </div>

                    <div class="form-item">
                      <label>Operator</label>
                      <select
                        v-model="customPolicy.constraints[0].operator"
                        class="custom-input"
                      >
                        <option value="eq">Equals (eq)</option>
                        <option value="gt">Greater Than (gt)</option>
                        <option value="lt">Less Than (lt)</option>
                        <option value="neq">Not Equals (neq)</option>
                      </select>
                    </div>

                    <div class="form-item">
                      <label>Right Operand</label>
                      <input
                        v-model="customPolicy.constraints[0].rightOperand"
                        type="text"
                        placeholder="e.g., sensitive"
                        class="custom-input"
                      />
                    </div>
                  </div>

                  <!-- Multiple Constraints -->
                  <div
                    v-if="customPolicy.constraintType !== 'single'"
                    class="constraints-list"
                  >
                    <div
                      v-for="(constraint, index) in customPolicy.constraints"
                      :key="index"
                      class="constraint-item"
                    >
                      <h4>Condition {{ index + 1 }}</h4>
                      <div class="form-grid">
                        <div class="form-item">
                          <label>Left Operand</label>
                          <input
                            v-model="constraint.leftOperand"
                            type="text"
                            class="custom-input"
                          />
                        </div>
                        <div class="form-item">
                          <label>Operator</label>
                          <select
                            v-model="constraint.operator"
                            class="custom-input"
                          >
                            <option value="eq">Equals (eq)</option>
                            <option value="gt">Greater Than (gt)</option>
                            <option value="lt">Less Than (lt)</option>
                            <option value="neq">Not Equals (neq)</option>
                          </select>
                        </div>
                        <div class="form-item">
                          <label>Right Operand</label>
                          <input
                            v-model="constraint.rightOperand"
                            type="text"
                            class="custom-input"
                          />
                        </div>
                      </div>
                      <button
                        @click="removeConstraint(index)"
                        class="btn btn-ghost btn-sm"
                      >
                        Remove
                      </button>
                    </div>
                    <button @click="addConstraint" class="btn btn-ghost">
                      Add Condition
                    </button>
                  </div>

                  <div class="policy-preview">
                    <button class="btn btn-primary" @click="toggleShowPreview">
                      <i class="pi pi-users"></i> Show Preview
                    </button>
                    <div v-if="showPreview">
                      <h4>Generated Policy</h4>
                      <pre class="code-preview">{{ generateCustomPolicy }}</pre>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div class="modal__footer">
              <button class="btn btn-ghost" @click="closePublishModal">
                Cancel
              </button>
              <button
                class="btn btn-primary"
                @click="publishAsset"
                :disabled="isPublishing"
              >
                <span v-if="!isPublishing">Publish Asset</span>
                <span v-else class="inline-loading">
                  <div class="spinner spinner--sm"></div>
                  Publishing...
                </span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </transition>

    <!-- Request Access Modal -->
    <transition name="modal">
      <div
        v-if="showContractModal"
        class="modal-overlay"
        @click.self="closeModal"
      >
        <div class="modal modal-glass modal--xl">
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
    <!-- <transition name="modal">
      <div
        v-if="showAssetWizard"
        class="modal-overlay"
        @click.self="closeAssetWizard"
      >
        <div class="modal modal-glass modal--lg">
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
              <div class="wizard__step">
                <span>Asset Info</span>
              </div>
            </div>

            <div class="wizard__content">
              
              <transition name="slide" mode="out-in">
                <div class="form-grid">
                  <div class="form-item">
                    <label>Asset Name <span class="req">*</span></label>
                    <input
                      v-model="newAsset.name"
                      type="text"
                      placeholder="e.g., orders-api"
                      class="custom-input"
                    />
                  </div>
                  <div class="form-item">
                    <label>Type</label>
                    <input
                      v-model="newAsset.type"
                      type="text"
                      placeholder="e.g., API, Dataset, Stream"
                      class="custom-input"
                    />
                  </div>
                  <div class="form-item form-item--full">
                    <label>Endpoint URL <span class="req">*</span></label>
                    <input
                      v-model="newAsset.endpoint"
                      type="text"
                      placeholder="https://provider/api/orders"
                      class="custom-input"
                    />
                  </div>
                  <div class="form-item form-item--full">
                    <label>Description</label>
                    <textarea
                      v-model="newAsset.description"
                      rows="3"
                      placeholder="Short description of the asset"
                      class="custom-input"
                    ></textarea>
                  </div>
                </div>
              </transition>
            </div>

            <div class="wizard__footer">
              <button class="btn btn-ghost" @click="closeAssetWizard">
                Cancel
              </button>
              <div class="spacer"></div>
             
              <button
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
    </transition> -->
  </div>
</template>

<script setup>
/**
 * Modern Vue redesign for Local Catalog:
 * - Keeps all existing functionality and endpoints.
 * - New Request Access modal + animated progress.
 * - New Add Asset Wizard (2 steps), sending policy_raw along with existing payload.
 */
import { ref, onMounted, watch, computed } from "vue";
import axios from "axios";
import { API_BASE_URL, CONSUMER_FEDERATED_CATALOG } from "../config";
import ProviderView from "./ProviderView.vue";
import AssetRegistration from "./AssetRegistration.vue";
import { userService } from "../services/UserService";
import SubscriberView from "./SubscriberView.vue";
import ConsumerView from "./ConsumerView.vue";
import Sidebar from "../component/Sidebar.vue";

// State
const currentView = ref("subscriber"); // 'consumer' or 'provider'
const retrievedData = ref(null);
const credentials = ref([]);
const assets = ref([]);
const providerAssets = ref([]); // Assets from provider's own catalog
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
// Publish modal state
const showPublishModal = ref(false);
const selectedAsset = ref(null);
const publishMethod = ref("default");
const selectedDefaultPolicy = ref("");
const isPublishing = ref(false);
const showPreview = ref(false);
const isSidebarCollapsed = ref(false);
const isMobileSidebarOpen = ref(false);
const isMobile = ref(false);
const customPolicy = ref({
  id: "",
  action: "use",
  constraintType: "single",
  constraints: [{ leftOperand: "", operator: "eq", rightOperand: "" }],
});
//const user = userService.getCookieUser().given_name;
const user = "Kronos";

console.log("user:", userService.getCookieUser());

// Default policies
const defaultPolicies = ref([
  {
    id: "require-dataspace-agreement",
    name: "Dataspace Agreement",
    policy: {
      "@context": ["https://w3id.org/edc/connector/management/v0.0.1"],
      "@type": "PolicyDefinition",
      policy: {
        "@type": "Set",
        obligation: [
          {
            action: "use",
            constraint: {
              and: [
                {
                  leftOperand: "AgreementAccess.dataspace",
                  operator: "eq",
                  rightOperand: "DataspaceA",
                },
                {
                  leftOperand: "AgreementAccess.limit",
                  operator: "eq",
                  rightOperand: "100",
                },
              ],
            },
          },
        ],
      },
    },
  },
  {
    id: "require-dataprocessor",
    name: "Data Processor",
    policy: {
      "@context": ["https://w3id.org/edc/connector/management/v0.0.1"],
      "@type": "PolicyDefinition",
      policy: {
        "@type": "Set",
        obligation: [
          {
            action: "use",
            constraint: {
              leftOperand: "DataAccess.limit",
              operator: "eq",
              rightOperand: "100",
            },
          },
        ],
      },
    },
  },
  {
    id: "require-sensitive",
    name: "Sensitive Data",
    policy: {
      "@context": ["https://w3id.org/edc/connector/management/v0.0.1"],
      "@type": "PolicyDefinition",
      policy: {
        "@type": "Set",
        obligation: [
          {
            action: "use",
            constraint: {
              leftOperand: "DataAccess.level",
              operator: "eq",
              rightOperand: "sensitive",
            },
          },
        ],
      },
    },
  },
  {
    id: "require-agrifood-agreement",
    name: "AGRIFOOD Agreement",
    policy: {
      "@context": ["https://w3id.org/edc/connector/management/v0.0.1"],
      "@type": "PolicyDefinition",
      policy: {
        "@type": "Set",
        obligation: [
          {
            action: "use",
            constraint: {
              and: [
                {
                  leftOperand: "AgreementAccess.dataspace",
                  operator: "eq",
                  rightOperand: "DIH AGRIFOOD",
                },
                {
                  leftOperand: "AgreementAccess.limit",
                  operator: "eq",
                  rightOperand: "1000",
                },
              ],
            },
          },
        ],
      },
    },
  },
]);
//const policyRaw = ref(defaultPolicyRaw);
const policyError = ref("");
const registrationStatus = ref({ type: "", message: "" });

// ----- Contract Modal -----
const showContractModal = ref(false);
const modalTitle = ref("Contract Negotiation");
const currentAsset = ref(null);
const existingAsset = ref(null);
const contractStatus = ref({
  step: "initiating", // initiating, negotiating, transferring, downloading, completed, error
  message: "Initiating contract negotiation...",
  negotiationId: null,
  contractAgreementId: null,
  transferId: null,
  error: null,
});
const pollIntervals = ref({ negotiation: null, transfer: null });

const assetForm = (item = null) => {
  existingAsset.value = item;
  console.log("Editing asset: ", existingAsset.value);
  switchView("asset");
};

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

const toggleRequirements = (assetId) => {
  console.log("Here", assetId);

  this.assetShowReq = this.assetShowReq === assetId ? null : assetId;
};

// Methods
function toggleShowPreview() {
  showPreview.value = !showPreview.value;
}
function openPublishModal(asset) {
  console.log("Selected asset: ", asset);

  selectedAsset.value = asset;
  showPublishModal.value = true;
  // Reset form
  publishMethod.value = "default";
  selectedDefaultPolicy.value = "";
  customPolicy.value = {
    id: `custom-policy-${asset["@id"].toLowerCase().replace(" ", "-")}`,
    action: "use",
    constraintType: "single",
    constraints: [{ leftOperand: "", operator: "eq", rightOperand: "" }],
  };
}

function closePublishModal() {
  showPublishModal.value = false;
}

function getPolicyPreview(policyId) {
  const policy = defaultPolicies.value.find((p) => p.id === policyId);
  return policy ? JSON.stringify(policy.policy, null, 2) : "";
}

function addConstraint() {
  customPolicy.value.constraints.push({
    leftOperand: "",
    operator: "eq",
    rightOperand: "",
  });
}

function removeConstraint(index) {
  if (customPolicy.value.constraints.length > 1) {
    customPolicy.value.constraints.splice(index, 1);
  }
}

const generateCustomPolicy = computed(() => {
  const policy = {
    "@context": ["https://w3id.org/edc/connector/management/v0.0.1"],
    "@type": "PolicyDefinition",
    "@id": customPolicy.value.id,
    policy: {
      "@type": "Set",
      obligation: [
        {
          action: customPolicy.value.action,
          constraint:
            customPolicy.value.constraintType === "single"
              ? customPolicy.value.constraints[0]
              : {
                  [customPolicy.value.constraintType]:
                    customPolicy.value.constraints,
                },
        },
      ],
    },
  };
  return JSON.stringify(policy, null, 2);
});

async function publishAsset() {
  isPublishing.value = true;
  try {
    let policyPayload = null;

    if (publishMethod.value === "default") {
      const selectedPolicy = defaultPolicies.value.find(
        (p) => p.id === selectedDefaultPolicy.value
      );
      if (!selectedPolicy) {
        throw new Error("Please select a default policy");
      }
      policyPayload = selectedPolicy.policy;
    } else {
      // Validate custom policy
      if (!customPolicy.value.id) {
        throw new Error("Policy ID is required");
      }
      if (
        customPolicy.value.constraints.some(
          (c) => !c.leftOperand || !c.rightOperand
        )
      ) {
        throw new Error("All constraint fields are required");
      }

      policyPayload = JSON.parse(generateCustomPolicy.value);
    }

    console.log("selected asset: ", selectedAsset.value);

    const response = await axios.post(
      `${API_BASE_URL}/assets/publish/${selectedAsset.value["@id"]}`,
      {
        asset: selectedAsset.value,
        policy_type: publishMethod.value,
        selected_policy_id:
          publishMethod.value === "default"
            ? selectedDefaultPolicy.value
            : null,
        custom_policy: publishMethod.value === "custom" ? policyPayload : null,
      }
    );

    if (response.data.success) {
      // Refresh assets list
      await loadProviderAssets();
      closePublishModal();
      alert("Asset published successfully!");
    } else {
      throw new Error(response.data.error || "Failed to publish asset");
    }
  } catch (error) {
    console.error("Error publishing asset:", error);
    alert(
      error.response?.data?.detail || error.message || "Failed to publish asset"
    );
  } finally {
    isPublishing.value = false;
  }
}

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
    const [credsRes] = await Promise.all([
      axios.get(
        `${API_BASE_URL}/credentials?participant_id=${encodeURIComponent(
          selectedParticipant.value
        )}`
      ),
    ]);
    credentials.value = credsRes.data;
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
  //resetDefaultPolicy();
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
  console.log("Here");

  isRegistering.value = true;
  registrationStatus.value = { type: "", message: "" };

  try {
    // keep existing payload fields; also attach policy_raw for your backend
    const response = await axios.post(`${API_BASE_URL}/assets/register`, {
      name: newAsset.value.name,
      description: newAsset.value.description,
      endpoint: newAsset.value.endpoint,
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
  const hostname = new URL(asset.endpoint).hostname;
  const provider = hostname.replace("-controlplane", "");

  console.log("asset: ", provider);

  establishContract(asset.id, asset.endpoint, provider, asset.did);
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

async function establishContract(assetId, endpoint, provider, did) {
  try {
    loading.value.contract = true;
    contractStatus.value.step = "initiating";
    contractStatus.value.message = "Initiating contract negotiation...";

    const res = await axios.post(`${API_BASE_URL}/contract`, {
      asset_id: assetId,
      end_point: endpoint,
      did: did,
    });

    if (res.data.success) {
      contractStatus.value.negotiationId = res.data.negotiation_id;
      contractStatus.value.step = "negotiating";
      contractStatus.value.message = "Contract negotiation in progress...";
      pollNegotiationStatus(
        res.data.contract_agreement_id,
        assetId,
        endpoint,
        provider,
        did
      );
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

async function pollNegotiationStatus(
  contractAgreementId,
  assetId,
  endpoint,
  provider,
  did
) {
  if (pollIntervals.value.negotiation) {
    clearInterval(pollIntervals.value.negotiation);
    pollIntervals.value.negotiation = null;
  }
  contractStatus.value.contractAgreementId = contractAgreementId;
  contractStatus.value.step = "transferring";
  contractStatus.value.message = "Initiating data transfer...";
  await initiateTransfer(
    contractAgreementId,
    currentAsset.value,
    endpoint,
    provider,
    did
  );
}

async function initiateTransfer(
  contractAgreementId,
  asset,
  endpoint,
  provider,
  did
) {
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
      connectorId: did,
      connectorAddress: `${endpoint}/api/dsp`,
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
      pollTransferStatus(res.data.transfer_id, provider);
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

async function pollTransferStatus(transferId, provider) {
  if (pollIntervals.value.transfer) clearInterval(pollIntervals.value.transfer);
  pollIntervals.value.transfer = setInterval(async () => {
    try {
      await getTransferredData(transferId, provider);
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

async function getTransferredData(transferId, provider) {
  try {
    const dataRes = await axios.get(
      `${API_BASE_URL}/contract/data/${transferId}/${provider}`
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

// Switch between views
const switchView = async (view) => {
  currentView.value = view;
  if (view === "subscriber") {
    loadParticipantData();
  } else {
    await loadProviderAssets();
  }
};

// Load provider's own assets
const loadProviderAssets = async () => {
  try {
    loading.value.assets = true;
    const response = await axios.get(`${API_BASE_URL}/provider/assets`);
    providerAssets.value = response.data;
    console.log("Provider asset data: ", providerAssets.value);
  } catch (error) {
    console.error("Error fetching provider assets:", error);
    alert("Failed to load provider assets.");
  } finally {
    loading.value.assets = false;
  }
};

const loadUser = async () => {
  try {
    const res = await axios.post(`${API_BASE_URL}/login`, {
      username: user,
    });
    //user.value = res.data;
    console.log("User logged in:", res.data);
  } catch (err) {
    console.log("Login error:", err);
  }
};

// Watch for participant changes to determine default view
watch(selectedParticipant, async (newParticipantId) => {
  try {
    const response = await axios.get(
      `${API_BASE_URL}/participants/roles/${encodeURIComponent(
        newParticipantId
      )}`
    );
    const roles = response.data.roles;

    // Switch to provider view if participant has provider role
    if (roles.includes("provider")) {
      currentView.value = "provider";
      loadProviderAssets();
    } else {
      currentView.value = "subscriber";
      loadParticipantData();
    }
  } catch (error) {
    console.error("Error determining roles:", error);
    // Default to consumer view on error
    currentView.value = "subscriber";
    loadParticipantData();
  }
});

// ----- Mount -----
// Load data based on current view
onMounted(async () => {
  await loadParticipants();
  console.log(userService.getCookieUser());

  await loadUser();
  await loadProviderAssets();

  // Determine initial view based on selected participant
  // try {
  //   const response = await axios.get(
  //     `${API_BASE_URL}/participants/roles/${encodeURIComponent(
  //       selectedParticipant.value
  //     )}`
  //   );
  //   const roles = response.data.roles;

  //   if (roles.includes("provider")) {
  //     currentView.value = "provider";
  //     await loadProviderAssets();
  //   } else {
  //     currentView.value = "subscriber";
  //     await loadParticipantData();
  //   }
  // } catch (error) {
  //   console.error("Error determining initial role:", error);
  //   // Default to consumer view
  //   await loadParticipantData();
  // }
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
body {
  margin: 0;
  background: var(--bg);
  color: var(--txt);
  font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto,
    Helvetica, Arial;
}
.provider-dashboard-container {
  font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
  color: var(--dark);
  background-color: #f5f7fa;
  min-height: 100vh;
  margin-left: 250px; /* Default sidebar width */
  width: calc(100% - 250px);
  transition: all 0.3s ease;
}

.provider-dashboard-container.sidebar-collapsed {
  margin-left: 70px;
  width: calc(100% - 70px);
}

.provider-dashboard-container.displayNone {
  margin-left: 0;
  width: 100%;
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
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  z-index: 1000; /* Higher than sidebar */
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
.btn-ghost-preview {
  background: #009688;
  color: white;
  border-color: var(--stroke);
  margin-left: auto; /* pushes it to the far right */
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
  width: 100%;
  margin-left: 0px;
  padding: 2rem;
  min-height: calc(100vh - 80px);
  margin-top: 80px; /* Account for navbar height */
}
.container.displayNone {
  width: 100%;
  height: 100%;
  margin-top: 100px; /* Account for navbar height */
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
.modal__footer {
  padding-top: 16px;
}
.modal {
  width: 100%;
  max-width: 980px;
}
.modal--xl {
  max-width: 1040px;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
}
.modal--lg {
  max-width: 860px;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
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
.policy-preview {
  padding-top: 16px;
}
.policy-btn {
  display: flex;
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
  overflow-y: auto;
  padding-right: 0.5rem;
  overflow-x: auto;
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

/* Tabs styling */
.tab-navigation {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1.5rem;
  border-bottom: 1px solid var(--light-gray);
  padding-bottom: 0.5rem;
  margin: 20px;
}

.tab-btn {
  padding: 0.8rem 1.5rem;
  border-radius: 8px 8px 0 0;
  border: none;
  background: transparent;
  color: var(--gray);
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.tab-btn:hover {
  color: #108e8a;
  background: rgba(67, 97, 238, 0.05);
}

.tab-btn.active {
  color: #108e8a;
  background: white;
  box-shadow: 0 -2px 0 #108e8a inset;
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
