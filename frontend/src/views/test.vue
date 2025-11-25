<template>
  <div class="app-container">
    <!-- Modern Header -->
    <header class="modern-header">
      <div class="header-content">
        <div class="logo-section">
          <div class="logo">
            <svg
              width="32"
              height="32"
              viewBox="0 0 32 32"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                d="M16 2L28 8V24L16 30L4 24V8L16 2Z"
                stroke="currentColor"
                stroke-width="2"
              />
              <path
                d="M28 8L16 14L4 8"
                stroke="currentColor"
                stroke-width="2"
              />
              <path d="M16 14V30" stroke="currentColor" stroke-width="2" />
              <path d="M24 11V21" stroke="currentColor" stroke-width="2" />
              <path d="M8 11V21" stroke="currentColor" stroke-width="2" />
            </svg>
          </div>
          <h1>Local Catalog</h1>
        </div>
        <p class="header-subtitle">Discover and manage data assets</p>
      </div>
    </header>

    <div class="main-container">
      <!-- Sidebar -->
      <div class="modern-sidebar">
        <!-- Participant Selector -->
        <div class="modern-card">
          <h3 class="card-title">Select Participant</h3>
          <div class="selector-container">
            <div class="select-wrapper">
              <select
                v-model="selectedParticipant"
                @change="loadParticipantData"
                class="modern-select"
              >
                <option
                  v-for="participant in participants"
                  :key="participant.id"
                  :value="participant.id"
                >
                  {{ participant.name }}
                </option>
              </select>
              <div class="select-arrow">
                <svg
                  width="16"
                  height="16"
                  viewBox="0 0 16 16"
                  fill="none"
                  xmlns="http://www.w3.org/2000/svg"
                >
                  <path
                    d="M4 6L8 10L12 6"
                    stroke="currentColor"
                    stroke-width="1.5"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  />
                </svg>
              </div>
            </div>
            <div
              class="loading-indicator"
              v-if="loading.credentials || loading.assets"
            >
              <div class="spinner small"></div>
              <span>Loading...</span>
            </div>
          </div>
        </div>

        <!-- Add Asset Button -->
        <div class="modern-card">
          <h3 class="card-title">Data Assets</h3>
          <button class="modern-button primary" @click="showAssetForm = true">
            <svg
              width="16"
              height="16"
              viewBox="0 0 16 16"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                d="M8 3V13"
                stroke="white"
                stroke-width="2"
                stroke-linecap="round"
              />
              <path
                d="M13 8H3"
                stroke="white"
                stroke-width="2"
                stroke-linecap="round"
              />
            </svg>
            Register New Asset
          </button>
        </div>
      </div>

      <!-- Content Area -->
      <div class="content-area">
        <div class="modern-card">
          <div class="section-header">
            <h2 class="section-title">Available Data Assets</h2>
            <div class="catalog-info">
              <span class="info-label">Catalog URL:</span>
              <span class="info-value"
                >http://localhost/consumer/fc/api/catalog/v1alpha/catalog/query</span
              >
            </div>
          </div>

          <div v-if="assets.length > 0" class="assets-grid">
            <div
              v-for="asset in assets"
              :key="asset.id"
              class="modern-asset-card"
            >
              <div class="asset-header">
                <div
                  class="asset-badge"
                  :class="{
                    granted: asset.user_has_credentials,
                    restricted: !asset.user_has_credentials,
                  }"
                >
                  {{
                    asset.user_has_credentials
                      ? "Access Granted"
                      : "Access Restricted"
                  }}
                </div>
                <h3 class="asset-title">{{ asset.name || asset.id }}</h3>
                <span class="asset-type">{{ asset.type || "Data Asset" }}</span>
              </div>

              <p class="asset-description">
                {{
                  asset.description ||
                  "This asset requires Membership to view and negotiate."
                }}
              </p>

              <div class="requirements-section">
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
                    class="requirement-item"
                    :class="{ missing: isMissingCredential(asset, credType) }"
                  >
                    <div class="credential-icon">
                      <svg
                        v-if="hasCredential(credType)"
                        width="16"
                        height="16"
                        viewBox="0 0 16 16"
                        fill="none"
                        xmlns="http://www.w3.org/2000/svg"
                      >
                        <path
                          d="M13 4L6 12L3 9"
                          stroke="#10B981"
                          stroke-width="2"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                        />
                      </svg>
                      <svg
                        v-else
                        width="16"
                        height="16"
                        viewBox="0 0 16 16"
                        fill="none"
                        xmlns="http://www.w3.org/2000/svg"
                      >
                        <path
                          d="M12 4L4 12"
                          stroke="#EF4444"
                          stroke-width="2"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                        />
                        <path
                          d="M4 4L12 12"
                          stroke="#EF4444"
                          stroke-width="2"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                        />
                      </svg>
                    </div>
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
                <p v-else class="no-requirements">
                  No specific credentials required
                </p>
              </div>

              <button
                class="modern-button"
                :class="{
                  primary: asset.can_contract,
                  secondary: !asset.can_contract,
                }"
                :disabled="!asset.can_contract"
                @click="openContractModal(asset)"
                :title="
                  !asset.can_contract
                    ? 'Missing required credentials'
                    : 'Request access'
                "
              >
                {{
                  asset.can_contract ? "Request Access" : "Requirements Not Met"
                }}
              </button>
            </div>
          </div>
          <div v-else class="empty-state">
            <div class="empty-icon">
              <svg
                width="64"
                height="64"
                viewBox="0 0 64 64"
                fill="none"
                xmlns="http://www.w3.org/2000/svg"
              >
                <path
                  d="M48 16H16C12.6863 16 10 18.6863 10 22V42C10 45.3137 12.6863 48 16 48H48C51.3137 48 54 45.3137 54 42V22C54 18.6863 51.3137 16 48 16Z"
                  stroke="#9CA3AF"
                  stroke-width="2"
                />
                <path
                  d="M22 26H42"
                  stroke="#9CA3AF"
                  stroke-width="2"
                  stroke-linecap="round"
                />
                <path
                  d="M22 34H34"
                  stroke="#9CA3AF"
                  stroke-width="2"
                  stroke-linecap="round"
                />
              </svg>
            </div>
            <h3>No assets available</h3>
            <p>Register a new asset or check back later</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Asset Creation Modal -->
    <div
      v-if="showAssetForm"
      class="modal-overlay"
      @click.self="closeAssetModal"
    >
      <div class="modal-container large">
        <div class="modal-header">
          <h2>Register New Data Asset</h2>
          <button class="close-button" @click="closeAssetModal">
            <svg
              width="20"
              height="20"
              viewBox="0 0 20 20"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                d="M15 5L5 15"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
              <path
                d="M5 5L15 15"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </button>
        </div>
        <div class="modal-content">
          <div class="form-progress">
            <div class="progress-steps">
              <div
                class="step"
                :class="{
                  active: currentStep === 1,
                  completed: currentStep > 1,
                }"
              >
                <div class="step-number">1</div>
                <div class="step-label">Asset Details</div>
              </div>
              <div class="step-connector"></div>
              <div
                class="step"
                :class="{
                  active: currentStep === 2,
                  completed: currentStep > 2,
                }"
              >
                <div class="step-number">2</div>
                <div class="step-label">Policy Configuration</div>
              </div>
            </div>
          </div>

          <form class="asset-form" @submit.prevent="handleSubmit">
            <!-- Step 1: Asset Details -->
            <div v-if="currentStep === 1" class="form-step">
              <div class="form-group">
                <label for="asset-name">Asset Name *</label>
                <input
                  id="asset-name"
                  v-model="newAsset.name"
                  type="text"
                  placeholder="Enter a descriptive name"
                  required
                />
              </div>

              <div class="form-group">
                <label for="asset-description">Description</label>
                <textarea
                  id="asset-description"
                  v-model="newAsset.description"
                  placeholder="Describe what this asset contains"
                  rows="3"
                ></textarea>
              </div>

              <div class="form-group">
                <label for="asset-type">Asset Type</label>
                <input
                  id="asset-type"
                  v-model="newAsset.type"
                  type="text"
                  placeholder="e.g., Dataset, API, Document"
                />
              </div>

              <div class="form-group">
                <label for="asset-endpoint">Endpoint URL *</label>
                <input
                  id="asset-endpoint"
                  v-model="newAsset.endpoint"
                  type="url"
                  placeholder="https://example.com/api/data"
                  required
                />
              </div>

              <div class="form-actions">
                <button
                  type="button"
                  class="modern-button secondary"
                  @click="closeAssetModal"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  class="modern-button primary"
                  @click="currentStep = 2"
                >
                  Next: Policy Configuration
                  <svg
                    width="16"
                    height="16"
                    viewBox="0 0 16 16"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                  >
                    <path
                      d="M6 12L10 8L6 4"
                      stroke="white"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    />
                  </svg>
                </button>
              </div>
            </div>

            <!-- Step 2: Policy Configuration -->
            <div v-if="currentStep === 2" class="form-step">
              <div class="policy-info">
                <h4>Access Policy</h4>
                <p>Define the requirements for accessing this data asset</p>
              </div>

              <div class="policy-form">
                <div class="form-group">
                  <label for="policy-id">Policy ID</label>
                  <input
                    id="policy-id"
                    v-model="newAsset.policyId"
                    type="text"
                    placeholder="require-dataprocessor"
                  />
                </div>

                <div class="form-group">
                  <label>Policy Constraints</label>
                  <div class="constraints-list">
                    <div class="constraint-item">
                      <div class="constraint-details">
                        <div class="constraint-type">Data Usage Limit</div>
                        <div class="constraint-value">100 MB</div>
                      </div>
                      <div class="constraint-actions">
                        <button type="button" class="icon-button">
                          <svg
                            width="16"
                            height="16"
                            viewBox="0 0 16 16"
                            fill="none"
                            xmlns="http://www.w3.org/2000/svg"
                          >
                            <path
                              d="M12 4L4 12"
                              stroke="currentColor"
                              stroke-width="2"
                              stroke-linecap="round"
                              stroke-linejoin="round"
                            />
                            <path
                              d="M4 4L12 12"
                              stroke="currentColor"
                              stroke-width="2"
                              stroke-linecap="round"
                              stroke-linejoin="round"
                            />
                          </svg>
                        </button>
                      </div>
                    </div>
                  </div>
                  <button type="button" class="add-constraint">
                    <svg
                      width="16"
                      height="16"
                      viewBox="0 0 16 16"
                      fill="none"
                      xmlns="http://www.w3.org/2000/svg"
                    >
                      <path
                        d="M8 3V13"
                        stroke="currentColor"
                        stroke-width="2"
                        stroke-linecap="round"
                      />
                      <path
                        d="M13 8H3"
                        stroke="currentColor"
                        stroke-width="2"
                        stroke-linecap="round"
                      />
                    </svg>
                    Add Constraint
                  </button>
                </div>

                <div class="policy-preview">
                  <h5>Policy Preview</h5>
                  <pre>{{ policyPreview }}</pre>
                </div>
              </div>

              <div class="form-actions">
                <button
                  type="button"
                  class="modern-button secondary"
                  @click="currentStep = 1"
                >
                  <svg
                    width="16"
                    height="16"
                    viewBox="0 0 16 16"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                  >
                    <path
                      d="M10 12L6 8L10 4"
                      stroke="currentColor"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    />
                  </svg>
                  Back
                </button>
                <button
                  type="submit"
                  class="modern-button primary"
                  :disabled="isRegistering"
                >
                  <span v-if="!isRegistering">Register Asset</span>
                  <span v-else class="button-loading">
                    <div class="spinner small white"></div>
                    Registering...
                  </span>
                </button>
              </div>
            </div>
          </form>

          <div
            v-if="registrationStatus.message"
            class="registration-feedback"
            :class="registrationStatus.type"
          >
            {{ registrationStatus.message }}
          </div>
        </div>
      </div>
    </div>

    <!-- Contract Modal -->
    <div
      v-if="showContractModal"
      class="modal-overlay"
      @click.self="closeModal"
    >
      <div class="modal-container contract-modal">
        <div class="modal-header">
          <h2>{{ modalTitle }}</h2>
          <button class="close-button" @click="closeModal">
            <svg
              width="20"
              height="20"
              viewBox="0 0 20 20"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                d="M15 5L5 15"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
              <path
                d="M5 5L15 15"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </button>
        </div>
        <div class="modal-content">
          <!-- Visual Progress Indicator -->
          <div class="visual-progress">
            <div class="progress-visualization">
              <div
                class="progress-circle"
                :class="{
                  active: contractStatus.step === 'initiating',
                  completed: contractStatus.step !== 'initiating',
                }"
              >
                <div class="circle-content">
                  <span class="circle-number">1</span>
                  <svg
                    v-if="contractStatus.step !== 'initiating'"
                    width="16"
                    height="16"
                    viewBox="0 0 16 16"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                  >
                    <path
                      d="M13 4L6 12L3 9"
                      stroke="white"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    />
                  </svg>
                </div>
                <span class="circle-label">Initiation</span>
              </div>

              <div
                class="progress-connector"
                :class="{ active: contractStatus.step !== 'initiating' }"
              ></div>

              <div
                class="progress-circle"
                :class="{
                  active: contractStatus.step === 'negotiating',
                  completed:
                    contractStatus.step === 'transferring' ||
                    contractStatus.step === 'downloading' ||
                    contractStatus.step === 'completed',
                }"
              >
                <div class="circle-content">
                  <span class="circle-number">2</span>
                  <svg
                    v-if="
                      contractStatus.step === 'transferring' ||
                      contractStatus.step === 'downloading' ||
                      contractStatus.step === 'completed'
                    "
                    width="16"
                    height="16"
                    viewBox="0 0 16 16"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                  >
                    <path
                      d="M13 4L6 12L3 9"
                      stroke="white"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    />
                  </svg>
                </div>
                <span class="circle-label">Negotiation</span>
              </div>

              <div
                class="progress-connector"
                :class="{
                  active:
                    contractStatus.step === 'transferring' ||
                    contractStatus.step === 'downloading' ||
                    contractStatus.step === 'completed',
                }"
              ></div>

              <div
                class="progress-circle"
                :class="{
                  active: contractStatus.step === 'transferring',
                  completed:
                    contractStatus.step === 'downloading' ||
                    contractStatus.step === 'completed',
                }"
              >
                <div class="circle-content">
                  <span class="circle-number">3</span>
                  <svg
                    v-if="
                      contractStatus.step === 'downloading' ||
                      contractStatus.step === 'completed'
                    "
                    width="16"
                    height="16"
                    viewBox="0 0 16 16"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                  >
                    <path
                      d="M13 4L6 12L3 9"
                      stroke="white"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    />
                  </svg>
                </div>
                <span class="circle-label">Transfer</span>
              </div>

              <div
                class="progress-connector"
                :class="{
                  active:
                    contractStatus.step === 'downloading' ||
                    contractStatus.step === 'completed',
                }"
              ></div>

              <div
                class="progress-circle"
                :class="{
                  active: contractStatus.step === 'downloading',
                  completed: contractStatus.step === 'completed',
                }"
              >
                <div class="circle-content">
                  <span class="circle-number">4</span>
                  <svg
                    v-if="contractStatus.step === 'completed'"
                    width="16"
                    height="16"
                    viewBox="0 0 16 16"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                  >
                    <path
                      d="M13 4L6 12L3 9"
                      stroke="white"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    />
                  </svg>
                </div>
                <span class="circle-label">Download</span>
              </div>
            </div>
          </div>

          <!-- Status Message -->
          <div class="status-message">
            <div
              v-if="
                contractStatus.step !== 'completed' &&
                contractStatus.step !== 'error'
              "
              class="processing-status"
            >
              <div class="spinner large"></div>
              <h3>{{ statusTitles[contractStatus.step] }}</h3>
              <p>{{ contractStatus.message }}</p>
            </div>

            <!-- Error State -->
            <div v-if="contractStatus.step === 'error'" class="error-state">
              <div class="status-icon error">
                <svg
                  width="48"
                  height="48"
                  viewBox="0 0 48 48"
                  fill="none"
                  xmlns="http://www.w3.org/2000/svg"
                >
                  <path
                    d="M24 44C35.0457 44 44 35.0457 44 24C44 12.9543 35.0457 4 24 4C12.9543 4 4 12.9543 4 24C4 35.0457 12.9543 44 24 44Z"
                    stroke="#EF4444"
                    stroke-width="2"
                  />
                  <path
                    d="M30 18L18 30"
                    stroke="#EF4444"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  />
                  <path
                    d="M18 18L30 30"
                    stroke="#EF4444"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  />
                </svg>
              </div>
              <h3>Process Failed</h3>
              <p>{{ contractStatus.message }}</p>
              <button class="modern-button secondary" @click="closeModal">
                Close
              </button>
            </div>

            <!-- Success State -->
            <div
              v-if="contractStatus.step === 'completed'"
              class="success-state"
            >
              <div class="status-icon success">
                <svg
                  width="48"
                  height="48"
                  viewBox="0 0 48 48"
                  fill="none"
                  xmlns="http://www.w3.org/2000/svg"
                >
                  <path
                    d="M24 44C35.0457 44 44 35.0457 44 24C44 12.9543 35.0457 4 24 4C12.9543 4 4 12.9543 4 24C4 35.0457 12.9543 44 24 44Z"
                    stroke="#10B981"
                    stroke-width="2"
                  />
                  <path
                    d="M32 18L20 30L16 26"
                    stroke="#10B981"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  />
                </svg>
              </div>
              <h3>Access Granted!</h3>
              <p>
                Contract negotiated and data transfer completed successfully.
              </p>

              <div v-if="retrievedData" class="data-preview-section">
                <h4>Data Preview</h4>
                <div class="preview-container">
                  <json-data-viewer
                    :data="retrievedData"
                    :rows-per-page="10"
                    :page-size-options="[5, 10, 25, 50]"
                  />
                </div>
              </div>

              <div class="action-buttons">
                <button class="modern-button secondary">
                  <svg
                    width="16"
                    height="16"
                    viewBox="0 0 16 16"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                  >
                    <path
                      d="M14 10V12.6667C14 13.0203 13.8595 13.3594 13.6095 13.6095C13.3594 13.8595 13.0203 14 12.6667 14H3.33333C2.97971 14 2.64057 13.8595 2.39052 13.6095C2.14048 13.3594 2 13.0203 2 12.6667V10"
                      stroke="currentColor"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    />
                    <path
                      d="M4.66675 6.66667L8.00008 10L11.3334 6.66667"
                      stroke="currentColor"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    />
                    <path
                      d="M8 10V2"
                      stroke="currentColor"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    />
                  </svg>
                  Download Data
                </button>
                <button class="modern-button primary" @click="closeModal">
                  Continue Browsing
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from "vue";
import axios from "axios";
import { API_BASE_URL, CONSUMER_FEDERATED_CATALOG } from "../config";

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

// New state for multi-step form
const currentStep = ref(1);
const showAssetForm = ref(false);

// Default policy template
const defaultPolicy = {
  raw: `{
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
}`,
};

// Add policyId to newAsset
const newAsset = ref({
  name: "",
  description: "",
  type: "",
  endpoint: "",
  policyId: "require-dataprocessor",
});

// Computed property for policy preview
const policyPreview = computed(() => {
  try {
    const policy = JSON.parse(defaultPolicy.raw);
    policy["@id"] = newAsset.value.policyId;
    return JSON.stringify(policy, null, 2);
  } catch (e) {
    return defaultPolicy.raw;
  }
});

// Status titles for contract modal
const statusTitles = {
  initiating: "Initiating Contract",
  negotiating: "Negotiating Terms",
  transferring: "Transferring Data",
  downloading: "Downloading Content",
  completed: "Process Complete",
  error: "Process Failed",
};

// Methods for multi-step form
const openAssetModal = () => {
  showAssetForm.value = true;
  currentStep.value = 1;
  resetAssetForm();
};

const closeAssetModal = () => {
  showAssetForm.value = false;
  currentStep.value = 1;
  resetAssetForm();
};

const handleSubmit = async () => {
  // Register asset with policy
  await registerAsset();
};

const loading = ref({
  credentials: false,
  assets: false,
  contract: false,
  participants: false,
});

// Modal state
const showContractModal = ref(false);
const modalTitle = ref("Contract Negotiation");
const currentAsset = ref(null);

// Contract negotiation status tracking
const contractStatus = ref({
  step: "initiating", // initiating, negotiating, transferring, downloading, completed, error
  message: "Initiating contract negotiation...",
  negotiationId: null,
  contractAgreementId: null,
  transferId: null,
  error: null,
});

// Polling intervals
const pollIntervals = ref({
  negotiation: null,
  transfer: null,
});

// Helper functions
const getParticipantName = () => {
  const participant = participants.value.find(
    (p) => p.id === selectedParticipant.value
  );
  return participant ? participant.name : "Unknown Participant";
};

const getCredentialType = (cred) => {
  if (!cred.type) return "Unknown Credential";
  if (Array.isArray(cred.type)) {
    // Filter out 'VerifiableCredential' and return the specific type
    const types = cred.type.filter((t) => t !== "VerifiableCredential");
    return types.length > 0 ? types.join(", ") : "VerifiableCredential";
  }
  return cred.type;
};

// Check if a credential is of a specific type
const isCredentialType = (cred, typeName) => {
  //console.log(cred);
  if (!cred["type"]) return false;
  if (Array.isArray(cred.type)) {
    return cred.type.some((t) => t.includes(typeName));
  }
  return cred.type.includes(typeName);
};

// Get a property from the credential subject
const getSubjectProperty = (cred, propertyName) => {
  if (!cred.credentialSubject || cred.credentialSubject.length === 0)
    return null;

  //console.log(cred.credentialSubject);

  // First try direct property access
  for (var i = 0; i < cred.credentialSubject.length; i++) {
    var subject = cred.credentialSubject[i];

    //if (subject[propertyName] !== undefined && subject[propertyName] !== null) {
    //  return subject[propertyName];
    //}
    var claim = subject["claims"];
    //console.log("propertyName: ", propertyName, "claim: ", claim);
    //console.log("propertyName: ", propertyName, "return value: ", claim[propertyName], "claim !== undefined: ", claim !== undefined, "claim !== null: ", claim !== null, "typeof claim === 'object': ", typeof claim === 'object', "claim[propertyName] !== undefined: ", claim[propertyName] !== undefined);
    // Check for nested properties (like membership.membershipType)
    //for (const [key, value] of Object.entries(subject)) {
    //  if (typeof value === 'object' && value !== null && value[propertyName] !== undefined) {
    //    return value[propertyName];
    //  }
    //}
    if (
      claim !== undefined &&
      claim !== null &&
      typeof claim === "object" &&
      claim[propertyName] !== undefined
    ) {
      return claim[propertyName];
    }
  }
  return null;
};

const formatKey = (key) => {
  // Convert camelCase to Title Case
  return key
    .replace(/([A-Z])/g, " $1")
    .replace(/^./, (str) => str.toUpperCase())
    .replace("Odrl", "ODRL")
    .replace("Dct", "DCT");
};

const formatCredentialType = (type) => {
  if (!type) return "Unknown";
  // Convert snake_case or kebab-case to Title Case
  return type
    .split(/[_-]/)
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
};

const formatConstraint = (constraint) => {
  if (!constraint) return "";
  const { leftOperand, operator, rightOperand } = constraint;
  if (leftOperand && operator && rightOperand) {
    return `${formatKey(leftOperand)} ${operator} ${rightOperand}`;
  }
  return JSON.stringify(constraint);
};

const hasCredential = (credentialType) => {
  if (!credentialType) return false;
  return credentials.value.some((cred) => {
    const credTypes = Array.isArray(cred.type) ? cred.type : [cred.type];
    return credTypes.some((type) => type === credentialType);
  });
};

const isMissingCredential = (asset, credentialType) => {
  if (!asset || !credentialType) return false;
  return (
    asset.missing_credentials &&
    asset.missing_credentials.includes(credentialType)
  );
};

const getCredentialConstraint = (asset, credentialType) => {
  if (!asset || !credentialType || !asset.credential_constraints) return null;
  return asset.credential_constraints[credentialType];
};

// Load data for the selected participant
const loadParticipantData = async () => {
  try {
    loading.credentials = true;
    loading.assets = true;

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
    console.log(assetsRes.data);
  } catch (error) {
    console.error("Error fetching data:", error);
    alert(
      "Failed to load data. Make sure the backend server is running on " +
        API_BASE_URL
    );
  } finally {
    loading.credentials = false;
    loading.assets = false;
  }
};

// Load participants from API
const loadParticipants = async () => {
  try {
    loading.participants = true;
    //const response = await axios.get(`${CONSUMER_FEDERATED_CATALOG}/api/identity/v1alpha/participants`, {
    //  headers: {
    //    'X-Api-Key': 'c3VwZXItdXNlcg==.c3VwZXItc2VjcmV0LWtleQo='
    //  }
    //});
    console.log("Getting participants: ", `${API_BASE_URL}/participants`);

    const response = await axios.get(`${API_BASE_URL}/participants`);

    if (response.data && Array.isArray(response.data)) {
      // Transform the API response to the format we need
      participants.value = response.data.map((p) => ({
        id: p.participantContextId,
        name: p.did.split(":").pop() || p.participantContextId, // Use the last part of DID as name or fallback to ID
      }));

      // Make sure we have at least one participant
      if (participants.value.length === 0) {
        participants.value = [
          {
            id: "did:web:consumer-identityhub%3A7083:consumer",
            name: "Default Consumer",
          },
        ];
      }

      // Set default selected participant if current one doesn't exist in the list
      const exists = participants.value.some(
        (p) => p.id === selectedParticipant.value
      );
      if (!exists && participants.value.length > 0) {
        selectedParticipant.value = participants.value[0].id;
      }
    }
  } catch (error) {
    console.error("Error fetching participants:", error);
    console.log(
      "URL attempted:",
      `${API_BASE_URL}/api/identity/v1alpha/participants`
    );
    // Fallback to default participant
    participants.value = [
      {
        id: "did:web:consumer-identityhub%3A7083:consumer",
        name: "Default Consumer",
      },
    ];
  } finally {
    loading.participants = false;
  }
};

// Fetch data on mount
onMounted(async () => {
  await loadParticipants();
  await loadParticipantData();
});

// Modal management functions
function openContractModal(asset) {
  currentAsset.value = asset;
  modalTitle.value = `Requesting Access: ${asset.name || asset.id}`;
  showContractModal.value = true;

  // Reset contract status
  contractStatus.value = {
    step: "initiating",
    message: "Initiating contract negotiation...",
    negotiationId: null,
    contractAgreementId: null,
    transferId: null,
    error: null,
  };

  // Clear any existing polling intervals
  clearPollingIntervals();

  // Start the contract negotiation process
  establishContract(asset.id);
}

function closeModal() {
  showContractModal.value = false;
  clearPollingIntervals();
}

function clearPollingIntervals() {
  // Clear negotiation polling
  if (pollIntervals.value.negotiation) {
    clearInterval(pollIntervals.value.negotiation);
    pollIntervals.value.negotiation = null;
  }

  // Clear transfer polling
  if (pollIntervals.value.transfer) {
    clearInterval(pollIntervals.value.transfer);
    pollIntervals.value.transfer = null;
  }
}

// Contract negotiation and data transfer functions
async function establishContract(assetId) {
  try {
    loading.contract = true;

    // Step 1: Initiate contract negotiation
    contractStatus.value.step = "initiating";
    contractStatus.value.message = "Initiating contract negotiation...";

    // Use the backend proxy endpoint to initiate the contract negotiation
    const res = await axios.post(`${API_BASE_URL}/contract`, {
      asset_id: assetId,
    });

    if (res.data.success) {
      // Update negotiation ID
      contractStatus.value.negotiationId = res.data.negotiation_id;
      contractStatus.value.step = "negotiating";
      contractStatus.value.message = "Contract negotiation in progress...";

      // Start polling for negotiation status
      pollNegotiationStatus(res.data.contract_agreement_id, assetId);
    } else {
      // If there's an error from the backend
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
    loading.contract = false;
  }
}

// Poll for negotiation status
async function pollNegotiationStatus(contractAgreementId, assetId) {
  // Clear any existing polling interval
  if (pollIntervals.value.negotiation) {
    clearInterval(pollIntervals.value.negotiation);
    pollIntervals.value.negotiation = null;
  }

  // Update status
  contractStatus.value.contractAgreementId = contractAgreementId;
  contractStatus.value.step = "transferring";
  contractStatus.value.message = "Initiating data transfer...";

  // Start the transfer process
  await initiateTransfer(contractAgreementId, currentAsset.value);
}

// Initiate data transfer
async function initiateTransfer(contractAgreementId, asset) {
  const assetId = asset.id;
  try {
    console.log(
      `Initiating transfer for agreement: ${contractAgreementId}, asset: ${JSON.stringify(
        asset
      )}`
    );

    // Create transfer request based on EDC API
    const transferRequest = {
      "@context": {
        "@vocab": "https://w3id.org/edc/v0.0.1/ns/",
        edc: "https://w3id.org/edc/v0.0.1/ns/",
        tx: "https://w3id.org/tractusx/v0.0.1/ns/",
      },
      "@type": "TransferRequest",
      assetId: assetId,
      contractId: contractAgreementId,
      connectorId: "provider", // This should match your provider ID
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

      // Poll for transfer completion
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

// Poll for transfer status
async function pollTransferStatus(transferId) {
  // Clear any existing polling interval
  if (pollIntervals.value.transfer) {
    clearInterval(pollIntervals.value.transfer);
  }

  // Set up polling interval
  pollIntervals.value.transfer = setInterval(async () => {
    try {
      // Get the EDR data address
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
  }, 2000); // Poll every 2 seconds
}

// Get transferred data
async function getTransferredData(transferId) {
  try {
    // Get the data endpoint from the transfer process using the new EDR data address endpoint
    const dataRes = await axios.get(
      `${API_BASE_URL}/contract/data/${transferId}`
    );

    // Update status
    retrievedData.value = dataRes.data;
    contractStatus.value.step = "completed";
    contractStatus.value.message = "Data transfer completed successfully";

    // Format the data for display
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
</script>

<style>
:root {
  --primary: #6366f1;
  --primary-dark: #4f46e5;
  --primary-light: #818cf8;
  --secondary: #94a3b8;
  --success: #10b981;
  --warning: #f59e0b;
  --error: #ef4444;
  --background: #f8fafc;
  --surface: #ffffff;
  --text-primary: #1e293b;
  --text-secondary: #64748b;
  --border: #e2e8f0;
  --border-light: #f1f5f9;
  --shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1),
    0 2px 4px -1px rgba(0, 0, 0, 0.06);
  --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1),
    0 4px 6px -2px rgba(0, 0, 0, 0.05);
}
</style>

<style scoped>
* {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
    sans-serif;
  background-color: var(--background);
  color: var(--text-primary);
}

.app-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

/* Modern Header */
.modern-header {
  background: linear-gradient(
    135deg,
    var(--primary) 0%,
    var(--primary-dark) 100%
  );
  color: white;
  padding: 1.5rem 2rem;
  box-shadow: var(--shadow);
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.5rem;
}

.logo {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 48px;
  height: 48px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  color: white;
}

.modern-header h1 {
  font-size: 1.875rem;
  font-weight: 700;
  margin: 0;
}

.header-subtitle {
  font-size: 1rem;
  opacity: 0.9;
  font-weight: 400;
  margin: 0;
}

/* Main Layout */
.main-container {
  display: flex;
  flex: 1;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
  padding: 1.5rem;
  gap: 1.5rem;
}

.modern-sidebar {
  flex: 0 0 300px;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.content-area {
  flex: 1;
}

/* Modern Card */
.modern-card {
  background-color: var(--surface);
  border-radius: 12px;
  box-shadow: var(--shadow);
  padding: 1.5rem;
  border: 1px solid var(--border);
}

.card-title {
  color: var(--text-primary);
  margin-bottom: 1rem;
  font-size: 1.125rem;
  font-weight: 600;
}

/* Modern Select */
.select-wrapper {
  position: relative;
  width: 100%;
}

.modern-select {
  width: 100%;
  padding: 0.75rem 1rem;
  border: 1px solid var(--border);
  border-radius: 8px;
  font-size: 0.875rem;
  color: var(--text-primary);
  background-color: var(--surface);
  appearance: none;
}

.modern-select:focus {
  outline: none;
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.select-arrow {
  position: absolute;
  right: 1rem;
  top: 50%;
  transform: translateY(-50%);
  pointer-events: none;
  color: var(--text-secondary);
}

/* Modern Button */
.modern-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  border: none;
}

.modern-button.primary {
  background-color: var(--primary);
  color: white;
}

.modern-button.primary:hover {
  background-color: var(--primary-dark);
}

.modern-button.secondary {
  background-color: transparent;
  color: var(--text-secondary);
  border: 1px solid var(--border);
}

.modern-button.secondary:hover {
  background-color: var(--border-light);
  color: var(--text-primary);
}

/* Asset Cards */
.assets-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

.modern-asset-card {
  background-color: var(--surface);
  border-radius: 12px;
  box-shadow: var(--shadow);
  padding: 1.5rem;
  border: 1px solid var(--border);
  transition: transform 0.2s, box-shadow 0.2s;
}

.modern-asset-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

.asset-header {
  margin-bottom: 1rem;
}

.asset-badge {
  display: inline-block;
  padding: 0.25rem 0.5rem;
  border-radius: 9999px;
  font-size: 0.75rem;
  font-weight: 600;
  margin-bottom: 0.75rem;
}

.asset-badge.granted {
  background-color: #ecfdf5;
  color: #047857;
}

.asset-badge.restricted {
  background-color: #fef2f2;
  color: #b91c1c;
}

.asset-title {
  font-size: 1.125rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 0.25rem 0;
}

.asset-type {
  font-size: 0.875rem;
  color: var(--text-secondary);
}

.asset-description {
  font-size: 0.875rem;
  color: var(--text-secondary);
  line-height: 1.5;
  margin-bottom: 1.5rem;
}

/* Requirements */
.requirements-section h4 {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 0.75rem;
}

.requirements-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.requirement-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem;
  background-color: var(--background);
  border-radius: 8px;
}

.requirement-item.missing {
  background-color: #fef2f2;
  border-left: 3px solid var(--error);
}

.credential-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.credential-info {
  flex: 1;
}

.credential-name {
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--text-primary);
}

.credential-constraint {
  font-size: 0.75rem;
  color: var(--text-secondary);
}

.no-requirements {
  font-size: 0.875rem;
  color: var(--text-secondary);
  font-style: italic;
  margin: 0;
}

/* Empty State */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 3rem 2rem;
  text-align: center;
  color: var(--text-secondary);
}

.empty-icon {
  margin-bottom: 1rem;
  opacity: 0.5;
}

.empty-state h3 {
  font-size: 1.125rem;
  font-weight: 600;
  margin-bottom: 0.5rem;
  color: var(--text-primary);
}

.empty-state p {
  font-size: 0.875rem;
  margin: 0;
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  padding: 1rem;
}

.modal-container {
  background-color: var(--surface);
  border-radius: 16px;
  box-shadow: var(--shadow-lg);
  width: 100%;
  max-width: 600px;
  max-height: 90vh;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.modal-container.large {
  max-width: 800px;
}

.modal-container.contract-modal {
  max-width: 700px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  border-bottom: 1px solid var(--border);
}

.modal-header h2 {
  margin: 0;
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--text-primary);
}

.close-button {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--text-secondary);
  padding: 0.25rem;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.close-button:hover {
  background-color: var(--border-light);
  color: var(--text-primary);
}

.modal-content {
  padding: 1.5rem;
  overflow-y: auto;
}

/* Form Progress */
.form-progress {
  margin-bottom: 2rem;
}

.progress-steps {
  display: flex;
  align-items: center;
  justify-content: center;
}

.step {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
}

.step-number {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 0.875rem;
  margin-bottom: 0.5rem;
  background-color: var(--background);
  color: var(--text-secondary);
  border: 2px solid var(--border);
}

.step.active .step-number {
  background-color: var(--primary);
  color: white;
  border-color: var(--primary);
}

.step.completed .step-number {
  background-color: var(--success);
  color: white;
  border-color: var(--success);
}

.step-label {
  font-size: 0.75rem;
  font-weight: 500;
  color: var(--text-secondary);
}

.step.active .step-label {
  color: var(--primary);
  font-weight: 600;
}

.step.completed .step-label {
  color: var(--success);
}

.step-connector {
  height: 2px;
  width: 60px;
  background-color: var(--border);
  margin: 0 0.5rem;
}

.step-connector.active {
  background-color: var(--success);
}

/* Form Styles */
.asset-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.form-step {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-group label {
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--text-primary);
}

.form-group input,
.form-group textarea {
  padding: 0.75rem 1rem;
  border: 1px solid var(--border);
  border-radius: 8px;
  font-size: 0.875rem;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.form-group textarea {
  min-height: 100px;
  resize: vertical;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 1rem;
}

/* Policy Form */
.policy-info {
  margin-bottom: 1.5rem;
}

.policy-info h4 {
  font-size: 1.125rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 0.5rem 0;
}

.policy-info p {
  font-size: 0.875rem;
  color: var(--text-secondary);
  margin: 0;
}

.constraints-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.constraint-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.75rem;
  background-color: var(--background);
  border-radius: 8px;
  border: 1px solid var(--border);
}

.constraint-details {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.constraint-type {
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--text-primary);
}

.constraint-value {
  font-size: 0.75rem;
  color: var(--text-secondary);
}

.constraint-actions {
  display: flex;
  gap: 0.5rem;
}

.icon-button {
  background: none;
  border: none;
  cursor: pointer;
  padding: 0.25rem;
  border-radius: 4px;
  color: var(--text-secondary);
  display: flex;
  align-items: center;
  justify-content: center;
}

.icon-button:hover {
  background-color: var(--border-light);
  color: var(--text-primary);
}

.add-constraint {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  background: none;
  border: 1px dashed var(--border);
  padding: 0.5rem 1rem;
  border-radius: 6px;
  color: var(--text-secondary);
  font-size: 0.875rem;
  cursor: pointer;
  transition: all 0.2s;
}

.add-constraint:hover {
  border-color: var(--primary);
  color: var(--primary);
}

.policy-preview {
  margin-top: 1.5rem;
}

.policy-preview h5 {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 0.75rem 0;
}

.policy-preview pre {
  background-color: var(--background);
  padding: 1rem;
  border-radius: 8px;
  overflow-x: auto;
  font-size: 0.75rem;
  line-height: 1.5;
  font-family: "Monaco", "Menlo", "Ubuntu Mono", monospace;
  max-height: 200px;
  border: 1px solid var(--border);
  margin: 0;
}

/* Registration Feedback */
.registration-feedback {
  padding: 0.75rem 1rem;
  border-radius: 8px;
  font-size: 0.875rem;
  margin-top: 1rem;
}

.registration-feedback.success {
  background-color: #ecfdf5;
  color: #065f46;
  border: 1px solid #a7f3d0;
}

.registration-feedback.error {
  background-color: #fef2f2;
  color: #991b1b;
  border: 1px solid #fecaca;
}

/* Contract Modal Styles */
.visual-progress {
  margin-bottom: 2rem;
}

.progress-visualization {
  display: flex;
  align-items: center;
  justify-content: space-between;
  position: relative;
}

.progress-circle {
  display: flex;
  flex-direction: column;
  align-items: center;
  z-index: 2;
  flex: 1;
}

.circle-content {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 0.5rem;
  background-color: var(--background);
  border: 2px solid var(--border);
  color: var(--text-secondary);
  font-weight: 600;
}

.progress-circle.active .circle-content {
  background-color: var(--primary);
  border-color: var(--primary);
  color: white;
}

.progress-circle.completed .circle-content {
  background-color: var(--success);
  border-color: var(--success);
  color: white;
}

.circle-label {
  font-size: 0.75rem;
  font-weight: 500;
  color: var(--text-secondary);
  text-align: center;
}

.progress-circle.active .circle-label,
.progress-circle.completed .circle-label {
  color: var(--text-primary);
  font-weight: 600;
}

.progress-connector {
  height: 2px;
  flex: 1;
  background-color: var(--border);
  margin: 0 0.5rem;
  position: relative;
  top: -20px;
}

.progress-connector.active {
  background-color: var(--success);
}

/* Status Message */
.status-message {
  text-align: center;
}

.processing-status {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
  padding: 2rem 0;
}

.processing-status h3 {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.processing-status p {
  font-size: 0.875rem;
  color: var(--text-secondary);
  margin: 0;
}

.error-state,
.success-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
  padding: 2rem 0;
}

.status-icon {
  margin-bottom: 1rem;
}

.error-state h3,
.success-state h3 {
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0;
}

.error-state h3 {
  color: var(--error);
}

.success-state h3 {
  color: var(--success);
}

.error-state p,
.success-state p {
  font-size: 0.875rem;
  color: var(--text-secondary);
  text-align: center;
  margin: 0 0 1.5rem 0;
}

/* Data Preview */
.data-preview-section {
  width: 100%;
  margin-top: 2rem;
  text-align: left;
}

.data-preview-section h4 {
  font-size: 1rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 1rem 0;
}

.preview-container {
  background-color: var(--background);
  border-radius: 8px;
  padding: 1rem;
  border: 1px solid var(--border);
  max-height: 300px;
  overflow-y: auto;
}

/* Action Buttons */
.action-buttons {
  display: flex;
  gap: 0.75rem;
  justify-content: center;
  margin-top: 2rem;
}

/* Spinner */
.spinner {
  width: 24px;
  height: 24px;
  border: 2px solid transparent;
  border-radius: 50%;
  border-top-color: var(--primary);
  animation: spin 1s linear infinite;
}

.spinner.small {
  width: 16px;
  height: 16px;
  border-width: 2px;
}

.spinner.large {
  width: 48px;
  height: 48px;
  border-width: 3px;
}

.spinner.white {
  border-top-color: white;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* Button Loading */
.button-loading {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

/* Responsive Design */
@media (max-width: 768px) {
  .main-container {
    flex-direction: column;
  }

  .modern-sidebar {
    flex: 0 0 auto;
    width: 100%;
  }

  .assets-grid {
    grid-template-columns: 1fr;
  }

  .modal-container {
    margin: 1rem;
  }

  .progress-visualization {
    flex-wrap: wrap;
    justify-content: center;
    gap: 1rem;
  }

  .progress-connector {
    display: none;
  }

  .action-buttons {
    flex-direction: column;
  }

  .form-actions {
    flex-direction: column;
  }
}

/* Section Header */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.catalog-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.info-label {
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--text-secondary);
}

.info-value {
  font-size: 0.75rem;
  color: var(--text-secondary);
  font-family: monospace;
  word-break: break-all;
}

/* Loading Indicator */
.loading-indicator {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.875rem;
  color: var(--text-secondary);
}

/* Selector Container */
.selector-container {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}
</style>
