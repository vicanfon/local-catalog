<template>
  <div class="consumer-view">
    <!-- Header -->
    <div class="header-section">
      <div class="header-content">
        <div class="title-section">
          <h1 class="title">Available Data Assets</h1>
          <span class="catalog-badge">Consumer Catalog</span>
        </div>
      </div>
    </div>

    <!-- Assets Section -->
    <section class="assets-section">
      <!-- Assets Grid -->
      <div v-if="catalogAssets.length > 0" class="assets-container">
        <div v-for="(item, index) in catalogAssets" :key="index">
          <div
            v-for="(assets, header) in item"
            :key="header"
            class="category-section"
          >
            <Panel class="category-panel" toggleable :collapsed="true">
              <template #header>
                <div class="panel-header">
                  <h3 class="category-title">{{ header }}</h3>
                  <span class="category-count">{{ assets.length }} assets</span>
                </div>
              </template>

              <div class="assets-grid">
                <div
                  v-for="asset in assets"
                  :key="asset.id"
                  class="asset-card"
                  :class="{ expanded: expandedAssetId === asset.id }"
                >
                  <!-- Asset Header -->
                  <div class="asset-header">
                    <div class="asset-info">
                      <h4 class="asset-name">{{ asset.id }}</h4>
                      <div class="asset-meta">
                        <span class="asset-type">{{
                          asset.type || "Data Asset"
                        }}</span>
                        <span
                          class="access-badge"
                          :class="
                            asset.user_has_credentials
                              ? 'granted'
                              : 'restricted'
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
                      class="expand-btn"
                      @click="toggleAssetDetails(asset.id)"
                      :title="
                        asset.user_has_credentials
                          ? 'You meet the requirements'
                          : 'View requirements'
                      "
                    >
                      <svg
                        class="expand-icon"
                        :class="{ rotated: expandedAssetId === asset.id }"
                        viewBox="0 0 24 24"
                      >
                        <path d="M7 10l5 5 5-5z" />
                      </svg>
                    </button>
                  </div>

                  <!-- Asset Description -->
                  <p class="asset-description">
                    {{
                      asset.description ||
                      "This asset requires Membership to view and negotiate."
                    }}
                  </p>

                  <!-- Requirements Section -->
                  <div
                    v-if="expandedAssetId === asset.id"
                    class="requirements-section"
                  >
                    <h5 class="requirements-title">Required Credentials</h5>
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
                        :class="{
                          missing: isMissingCredential(asset, credType),
                        }"
                      >
                        <div class="requirement-icon">
                          {{ hasCredential(credType) ? "✓" : "✗" }}
                        </div>
                        <div class="requirement-details">
                          <div class="credential-name">
                            {{ formatCredentialType(credType) }}
                          </div>
                          <div
                            v-if="getCredentialConstraint(asset, credType)"
                            class="credential-constraint"
                          >
                            Required:
                            {{ getCredentialConstraint(asset, credType) }}
                          </div>
                        </div>
                      </div>
                    </div>
                    <div v-else class="no-requirements">
                      No specific credentials required
                    </div>
                  </div>

                  <!-- Action Button -->
                  <div class="asset-actions">
                    <button
                      class="request-btn"
                      :class="{ disabled: !asset.can_contract }"
                      :disabled="!asset.can_contract"
                      @click="toggleAssetDetails(asset.id)"
                      :title="
                        !asset.can_contract
                          ? 'Missing required credentials'
                          : 'Details'
                      "
                    >
                      Details
                    </button>
                    <button
                      class="request-btn"
                      :class="{ disabled: !asset.can_contract }"
                      :disabled="!asset.can_contract"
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
                </div>
              </div>
            </Panel>
            <!-- Modal -->
            <transition name="modal">
              <div
                v-if="showAssetModal"
                class="modal-overlay"
                @click.self="closeModal"
              >
                <div class="modal modal--lg">
                  <div class="modal__header">
                    <div class="modal__title">
                      <div class="badge pulse">📊</div>
                      <h1>Asset Details</h1>
                    </div>
                    <button class="close-btn" @click="closeModal" title="Close">
                      <svg
                        width="24"
                        height="24"
                        viewBox="0 0 24 24"
                        fill="none"
                      >
                        <path
                          d="M18 6L6 18M6 6l12 12"
                          stroke="currentColor"
                          stroke-width="2"
                          stroke-linecap="round"
                        />
                      </svg>
                    </button>
                  </div>
                  <div class="modal__content">
                    <div v-if="selectedAsset" class="asset-details">
                      <div class="detail-section">
                        <h3>Asset Information</h3>
                        <div class="detail-grid">
                          <div class="detail-item">
                            <label>Asset ID:</label>
                            <span>{{ selectedAsset["@id"] || "N/A" }}</span>
                          </div>
                          <div class="detail-item">
                            <label>Asset Name:</label>
                            <span>{{
                              selectedAsset["properties"]["name"] || "N/A"
                            }}</span>
                          </div>
                          <div class="detail-item">
                            <label>Type:</label>
                            <span>{{
                              selectedAsset["dataAddress"]["type"] ||
                              "Data Asset"
                            }}</span>
                          </div>
                          <div class="detail-item">
                            <label>Description:</label>
                            <span>{{
                              selectedAsset["properties"]["description"] ||
                              "No description available"
                            }}</span>
                          </div>
                        </div>
                      </div>
                      <div
                        v-if="selectedAsset['properties']['attributes']"
                        class="detail-section"
                      >
                        <div class="section-header">
                          <h3>Field Attributes</h3>
                          <div class="section-divider"></div>
                        </div>
                        <div class="attributes-container">
                          <div
                            v-if="
                              Array.isArray(selectedAsset.properties.attributes)
                            "
                          >
                            <div
                              v-for="(attribute, index) in selectedAsset[
                                'properties'
                              ]['attributes']"
                              :key="index"
                              class="attribute-card"
                            >
                              <div class="attribute-header">
                                <h4 class="field-name">
                                  {{ attribute.fieldName || "Unnamed Field" }}
                                </h4>
                                <span class="data-type">{{
                                  attribute.dataType || "Unknown Type"
                                }}</span>
                              </div>

                              <div class="attribute-details">
                                <div class="detail-row">
                                  <span class="detail-label">Description:</span>
                                  <span class="detail-value">{{
                                    attribute.description || "No description"
                                  }}</span>
                                </div>
                                <div class="detail-row">
                                  <span class="detail-label">Size:</span>
                                  <span class="detail-value">{{
                                    attribute.size || "N/A"
                                  }}</span>
                                </div>
                                <div class="detail-row">
                                  <span class="detail-label">Value:</span>
                                  <span class="detail-value">{{
                                    attribute.value || "N/A"
                                  }}</span>
                                </div>
                              </div>
                            </div>
                          </div>
                          <div v-else>
                            <div class="attribute-header">
                              <h4 class="field-name">
                                {{
                                  selectedAsset.properties.attributes
                                    .fieldName || "Unnamed Field"
                                }}
                              </h4>
                              <span class="data-type">{{
                                selectedAsset.properties.attributes.dataType ||
                                "Unknown Type"
                              }}</span>
                            </div>

                            <div class="attribute-details">
                              <div class="detail-row">
                                <span class="detail-label">Description:</span>
                                <span class="detail-value">{{
                                  selectedAsset.properties.attributes
                                    .description || "No description"
                                }}</span>
                              </div>
                              <div class="detail-row">
                                <span class="detail-label">Size:</span>
                                <span class="detail-value">{{
                                  selectedAsset.properties.attributes.size ||
                                  "N/A"
                                }}</span>
                              </div>
                              <div class="detail-row">
                                <span class="detail-label">Value:</span>
                                <span class="detail-value">{{
                                  selectedAsset.properties.attributes.value ||
                                  "N/A"
                                }}</span>
                              </div>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                    <div v-else class="loading-state">
                      <p>Loading asset details...</p>
                    </div>
                  </div>
                  <div class="modal__footer">
                    <div class="modal-actions">
                      <button class="btn btn--secondary" @click="closeModal">
                        Close
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </transition>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="empty-state">
        <div class="empty-icon">📁</div>
        <h3 class="empty-title">No assets available</h3>
        <p class="empty-description">
          Add a catalog endpoint to discover data assets
        </p>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from "vue";
import axios from "axios";
import Panel from "primevue/panel";
import { API_BASE_URL } from "../config";

const props = defineProps({
  credentials: {
    type: Array,
    default: () => [],
  },
  assets: {
    type: Array,
    required: true,
  },
  user: {
    type: String,
    required: true,
  },
});

const emit = defineEmits(["request-access"]);

// Refs
const expandedAssetId = ref(null);
const selectedParticipant = ref("did:web:provider-identityhub%3A7083:provider");
const catalogAssets = ref([]);
const localAssets = ref([...props.assets]);
const subscribedEndpoints = ref([]);
const selectedAsset = ref([]);
const showAssetModal = ref(false);

// Computed
const filteredAssets = computed(() => {
  return localAssets.value;
});

const providerAssets = ref([]); // Provider's own assets

const hasCredential = (credentialType) => {
  if (!credentialType) return false;
  return props.credentials.some((cred) => {
    const credTypes = Array.isArray(cred.type) ? cred.type : [cred.type];
    return credTypes.some((type) => type === credentialType);
  });
};

const isMissingCredential = (asset, credentialType) => {
  return !!(
    asset &&
    credentialType &&
    asset.missing_credentials &&
    asset.missing_credentials.includes(credentialType)
  );
};

const getCredentialConstraint = (asset, credentialType) => {
  return asset && credentialType && asset.credential_constraints
    ? asset.credential_constraints[credentialType]
    : null;
};

const formatCredentialType = (type) => {
  return !type
    ? "Unknown"
    : type
        .split(/[_-]/)
        .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
        .join(" ");
};

const fetchEndpoints = async (user) => {
  try {
    const res = await axios.get(`${API_BASE_URL}/users/${user}/endpoints`);
    subscribedEndpoints.value = res.data;
  } catch (error) {
    console.error("Error fetching endpoints:", error);
  }
};

const fetchAssets = async (endpoint, did) => {
  try {
    const response = await axios.get(
      `${API_BASE_URL}/assets?consumer_did=${encodeURIComponent(
        selectedParticipant.value
      )}&endpoint=${encodeURIComponent(endpoint)}&did=${encodeURIComponent(
        did
      )}`
    );
    console.log("Fetched assets from", endpoint, ":", response.data);

    localAssets.value = response.data;
    return response.data;
  } catch (error) {
    console.error("Error fetching assets:", error);
    return [];
  }
};

// Load provider's own assets
const loadProviderAssets = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/provider/assets`);
    providerAssets.value = response.data;
    console.log("Provider asset data: ", providerAssets.value);
  } catch (error) {
    console.error("Error fetching provider assets:", error);
    alert("Failed to load provider assets.");
  } finally {
  }
};

const toggleAssetDetails = (assetId) => {
  console.log("Toggle asset details for:", assetId);
  const asset = providerAssets.value.find((p) => p["@id"] === assetId);
  console.log("Asset details:", asset);
  selectedAsset.value = asset;
  showAssetModal.value = true;
};

const closeModal = () => {
  showAssetModal.value = false;
  selectedAsset.value = null;
};

const fetchNewAssets = async () => {
  const assetsList = await Promise.all(
    subscribedEndpoints.value.map((ep) =>
      fetchAssets(ep.endpoint, ep.participant_did)
    )
  );
  catalogAssets.value = assetsList.flat();
};

// Watchers
watch(
  () => props.assets,
  (newAssets) => {
    localAssets.value = [...newAssets];
  },
  { deep: true }
);

// Lifecycle
onMounted(async () => {
  await fetchEndpoints(props.user);
  await fetchNewAssets();
  await loadProviderAssets();
});
</script>

<style scoped>
.consumer-view {
  padding: 2rem;
  max-width: 1400px;
  margin: 0 auto;
  font-family: "Inter", -apple-system, BlinkMacSystemFont, sans-serif;
  color: #2d3748;
}

/* Header Section */
.header-section {
  background: linear-gradient(135deg, #009688 0%, #00695c 100%);
  border-radius: 16px;
  padding: 2.5rem;
  margin-bottom: 3rem;
  color: white;
  box-shadow: 0 8px 32px rgba(102, 126, 234, 0.2);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: 2rem;
}

.title-section {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.title {
  font-size: 2.25rem;
  font-weight: 700;
  margin: 0;
  color: white;
}

.catalog-badge {
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: white;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 600;
}

.endpoint-info {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.endpoint-label {
  font-size: 0.9rem;
  opacity: 0.9;
}

.endpoint-url {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  padding: 0.75rem 1.25rem;
  border-radius: 12px;
  font-family: "Fira Code", "Monaco", "Cascadia Code", monospace;
  font-size: 0.85rem;
  color: white;
  backdrop-filter: blur(10px);
}

/* Section Header */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid #e2e8f0;
}

.section-title {
  font-size: 1.75rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
}

.assets-count {
  font-size: 1rem;
  font-weight: 600;
  color: #718096;
  background: #f7fafc;
  padding: 0.5rem 1rem;
  border-radius: 20px;
}

/* Category Panel */
.category-panel {
  margin-bottom: 2rem;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  padding: 1rem 1.5rem;
}

.category-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
}

.category-count {
  font-size: 0.9rem;
  color: #718096;
  background: #edf2f7;
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
}

/* Assets Grid */
.assets-grid {
  display: grid;
  gap: 1.5rem;
  grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
  padding: 1.5rem;
}

/* Asset Card */
.asset-card {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 1.5rem;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.asset-card:hover {
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.asset-card.expanded {
  border-color: #009688;
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.15);
}

/* Asset Header */
.asset-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1rem;
}

.asset-info {
  flex: 1;
}

.asset-name {
  font-size: 1.1rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0 0 0.75rem 0;
  line-height: 1.4;
}

.asset-meta {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.asset-type {
  background: #edf2f7;
  color: #4a5568;
  padding: 0.25rem 0.75rem;
  border-radius: 8px;
  font-size: 0.8rem;
  font-weight: 500;
}

.access-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 8px;
  font-size: 0.8rem;
  font-weight: 600;
}

.access-badge.granted {
  background: #c6f6d5;
  color: #22543d;
}

.access-badge.restricted {
  background: #fed7d7;
  color: #742a2a;
}

.expand-btn {
  background: #f7fafc;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 0.5rem;
  cursor: pointer;
  transition: all 0.2s ease;
  flex-shrink: 0;
  margin-left: 0.5rem;
}

.expand-btn:hover {
  background: #edf2f7;
  border-color: #cbd5e0;
}

.expand-icon {
  width: 16px;
  height: 16px;
  fill: #4a5568;
  transition: transform 0.3s ease;
}

.expand-icon.rotated {
  transform: rotate(180deg);
}

/* Asset Description */
.asset-description {
  color: #718096;
  font-size: 0.95rem;
  line-height: 1.5;
  margin: 0 0 1.5rem 0;
}

/* Requirements Section */
.requirements-section {
  margin: 1.5rem 0;
  padding: 1.25rem;
  background: #f7fafc;
  border-radius: 8px;
  border-left: 4px solid #009688;
}

.requirements-title {
  font-size: 0.95rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0 0 1rem 0;
}

.requirements-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.requirement-item {
  display: flex;
  align-items: center;
  padding: 0.75rem;
  background: white;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
  transition: all 0.2s ease;
}

.requirement-item.missing {
  background: #fff5f5;
  border-color: #fed7d7;
}

.requirement-icon {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  background: #c6f6d5;
  color: #22543d;
  font-size: 0.8rem;
  font-weight: 600;
  margin-right: 0.75rem;
  flex-shrink: 0;
}

.requirement-item.missing .requirement-icon {
  background: #fed7d7;
  color: #742a2a;
}

.requirement-details {
  flex: 1;
}

.credential-name {
  font-weight: 600;
  color: #2d3748;
  font-size: 0.9rem;
  margin-bottom: 0.25rem;
}

.credential-constraint {
  font-size: 0.8rem;
  color: #718096;
  font-style: italic;
}

.no-requirements {
  text-align: center;
  color: #a0aec0;
  font-style: italic;
  padding: 1rem;
}

/* Asset Actions */
.asset-actions {
  margin-top: auto;
  display: flex;
  justify-content: flex-end;
}

.request-btn {
  background: #009688;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 0.75rem 1.5rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: 0.9rem;
  margin-right: 10px;
}

.request-btn:hover:not(.disabled) {
  background: #5a67d8;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.request-btn.disabled {
  background: #a0aec0;
  cursor: not-allowed;
  opacity: 0.6;
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  background: white;
  border: 2px dashed #e2e8f0;
  border-radius: 12px;
  margin: 2rem 0;
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 1.5rem;
}

.empty-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0 0 0.5rem 0;
}

.empty-description {
  color: #718096;
  margin: 0;
  font-size: 1rem;
}

.p-panel {
  background-color: white;
}

/* Responsive Design */
@media (max-width: 768px) {
  .consumer-view {
    padding: 1rem;
  }

  .title {
    font-size: 2rem;
  }

  .section-header {
    flex-direction: column;
    gap: 1rem;
    align-items: flex-start;
  }

  .assets-grid {
    grid-template-columns: 1fr;
    padding: 1rem;
  }

  .asset-header {
    flex-direction: column;
    gap: 1rem;
  }

  .expand-btn {
    align-self: flex-end;
  }

  .panel-header {
    flex-direction: column;
    gap: 0.5rem;
    align-items: flex-start;
  }
}

@media (max-width: 480px) {
  .asset-meta {
    flex-direction: column;
    align-items: flex-start;
  }

  .requirements-section {
    padding: 1rem;
  }

  .requirement-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }

  .requirement-icon {
    margin-right: 0;
  }
}
/* ===== Modal Styles ===== */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(205, 208, 219, 0.6);
  display: grid;
  place-items: center;
  z-index: 50;
  padding: 16px;
  backdrop-filter: blur(4px);
}

.modal {
  background: white;
  border-radius: 12px;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1),
    0 10px 10px -5px rgba(0, 0, 0, 0.04);
  width: 100%;
  max-width: 980px;
  display: flex;
  flex-direction: column;
  max-height: 70vh;
}

.modal--lg {
  max-width: 860px;
}

.modal--xl {
  max-width: 1040px;
}

.modal__header {
  padding: 20px 24px;
  border-bottom: 1px solid #e2e8f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-shrink: 0;
}

.modal__title {
  display: flex;
  gap: 12px;
  align-items: center;
  color: #1a202c;
}

.modal__title h1 {
  margin: 0;
  font-size: 1.5rem;
  font-weight: 600;
  color: #2d3748;
}

.close-btn {
  background: none;
  border: none;
  padding: 8px;
  border-radius: 6px;
  cursor: pointer;
  color: #718096;
  transition: all 0.2s ease;
}

.close-btn:hover {
  background: #f7fafc;
  color: #2d3748;
}

.modal__content {
  padding: 24px;
  overflow-y: auto;
  flex: 1;
}

.modal__footer {
  padding: 20px 24px;
  border-top: 1px solid #e2e8f0;
  flex-shrink: 0;
}

.modal-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

.btn {
  padding: 10px 20px;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  border: none;
  font-size: 0.9rem;
}

.btn--primary {
  background: #009688;
  color: white;
}

.btn--primary:hover:not(.disabled) {
  background: #00796b;
  transform: translateY(-1px);
}

.btn--secondary {
  background: #f7fafc;
  color: #4a5568;
  border: 1px solid #e2e8f0;
}

.btn--secondary:hover {
  background: #edf2f7;
}

.btn.disabled {
  background: #a0aec0;
  cursor: not-allowed;
  opacity: 0.6;
}

/* Asset Details Styles */
.asset-details {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.detail-section h3 {
  margin: 0 0 16px 0;
  font-size: 1.1rem;
  font-weight: 600;
  color: #2d3748;
}

.detail-grid {
  display: grid;
  gap: 16px;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.detail-item label {
  font-weight: 600;
  color: #4a5568;
  font-size: 0.9rem;
}

.detail-item span {
  color: #2d3748;
  line-height: 1.5;
}

.loading-state {
  text-align: center;
  padding: 40px;
  color: #718096;
}

/* Badge Styles */
.badge {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  background-color: #ecfdf5;
  color: #047857;
  font-size: 1.2rem;
}

.badge.pulse {
  box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.6);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0% {
    box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.6);
  }
  70% {
    box-shadow: 0 0 0 16px rgba(16, 185, 129, 0);
  }
  100% {
    box-shadow: 0 0 0 0 rgba(16, 185, 129, 0);
  }
}

/* Modal Transition */
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.3s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-active .modal,
.modal-leave-active .modal {
  transition: transform 0.3s ease;
}

.modal-enter-from .modal,
.modal-leave-to .modal {
  transform: scale(0.95) translateY(-10px);
}

/* Responsive Design */
@media (max-width: 768px) {
  .modal {
    margin: 16px;
    max-height: 90vh;
  }

  .modal__header {
    padding: 16px 20px;
  }

  .modal__content {
    padding: 20px;
  }

  .modal__footer {
    padding: 16px 20px;
  }

  .modal-actions {
    flex-direction: column-reverse;
  }

  .btn {
    width: 100%;
  }
}

@media (max-width: 480px) {
  .modal__title {
    flex-direction: column;
    gap: 8px;
    align-items: flex-start;
  }

  .modal__title h1 {
    font-size: 1.25rem;
  }
}

.attributes-container {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.attribute-card {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 1.5rem;
  transition: all 0.2s ease;
}

.attribute-card:hover {
  background: #f1f5f9;
  border-color: #cbd5e1;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.attribute-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 0.75rem;
  border-bottom: 1px solid #e2e8f0;
}

.field-name {
  margin: 0;
  font-size: 1.1rem;
  font-weight: 600;
  color: #1e293b;
}

.data-type {
  background: #3b82f6;
  color: white;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.attribute-details {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
}

.detail-label {
  font-weight: 600;
  color: #475569;
  font-size: 0.875rem;
  min-width: 100px;
  flex-shrink: 0;
}

.detail-value {
  color: #1e293b;
  font-size: 0.875rem;
  text-align: right;
  flex: 1;
  word-break: break-word;
}

/* Responsive */
@media (max-width: 768px) {
  .attribute-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }

  .detail-row {
    flex-direction: column;
    gap: 0.25rem;
  }

  .detail-label {
    min-width: auto;
  }

  .detail-value {
    text-align: left;
  }
}
</style>
