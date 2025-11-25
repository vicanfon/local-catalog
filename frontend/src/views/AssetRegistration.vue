<template>
  <div class="asset-registration">
    <!-- Header Section -->
    <div class="header-section">
      <div class="header-content">
        <button
          class="back-btn"
          @click="$emit('update:modelValue', 'provider')"
        >
          <svg class="back-icon" viewBox="0 0 24 24" fill="none">
            <path
              d="M19 12H5M12 19l-7-7 7-7"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>
          Back to Catalog
        </button>
        <div class="header-title">
          <div class="title-icon">
            <svg viewBox="0 0 24 24" fill="none">
              <path
                d="M9 17V7M9 7L5 11M9 7L13 11"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
              <path
                d="M15 7V17M15 17L11 13M15 17L19 13"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </div>
          <div v-if="!editAsset" class="title-content">
            <h1>Register New Asset</h1>
            <p>Add a new data asset to your catalog</p>
          </div>
          <div v-else class="title-content">
            <h1>Edit Asset</h1>
            <p>Edit asset for your catalog</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Main Form -->
    <div class="registration-container">
      <div class="form-card">
        <div class="card-header">
          <h2>Asset Details</h2>
          <p>Fill in the information about your data asset</p>
        </div>

        <div class="form-content">
          <!-- Basic Information -->
          <div class="form-section">
            <h3 class="section-title">Basic Information</h3>
            <div class="form-grid">
              <div class="form-group">
                <label class="form-label">
                  Asset Name <span class="required">*</span>
                </label>
                <input
                  v-model="newAsset.name"
                  type="text"
                  class="form-input"
                  required
                />
              </div>

              <div class="form-group">
                <label class="form-label"> Owner </label>
                <input v-model="user" type="text" class="form-input" readonly />
              </div>

              <div class="form-group">
                <label class="form-label"> Category </label>
                <input
                  v-model="newAsset.catagory"
                  type="text"
                  class="form-input"
                />
              </div>

              <div class="form-group">
                <label class="form-label">Asset Type</label>
                <div class="select-wrapper">
                  <select v-model="newAsset.type" class="form-input">
                    <option value="" disabled selected>
                      Select asset type
                    </option>
                    <option value="HttpData">HttpData</option>
                  </select>
                  <div class="select-arrow">▼</div>
                </div>
              </div>

              <div class="form-group full-width">
                <label class="form-label">Description</label>
                <textarea
                  v-model="newAsset.description"
                  rows="5"
                  class="form-textarea"
                ></textarea>
              </div>
              <div class="form-group full-width">
                <label class="form-label">
                  Endpoint URL <span class="required">*</span>
                </label>
                <input
                  v-model="newAsset.endpoint"
                  type="url"
                  placeholder="https://api.example.com/data/orders"
                  class="form-input"
                  required
                />
              </div>
            </div>
          </div>

          <!-- Additional Attributes Metadata -->
          <div class="form-section">
            <div class="section-header">
              <div class="section-title-content">
                <h3 class="section-title">Additional Attributes Metadata</h3>
                <p class="section-description">
                  Define additional field attributes for your asset (optional)
                </p>
              </div>
              <button class="add-attribute-btn" @click="addAttribute">
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none">
                  <path
                    d="M12 5v14M5 12h14"
                    stroke="currentColor"
                    stroke-width="2"
                    stroke-linecap="round"
                  />
                </svg>
                Add Attribute
              </button>
            </div>

            <div v-if="attributes.length > 0" class="attributes-list">
              <div
                v-for="(attr, index) in attributes"
                :key="index"
                class="attribute-item"
              >
                <div class="attribute-inputs">
                  <!-- Field Name -->
                  <div class="form-group">
                    <label class="form-label">Field Name</label>
                    <input
                      v-model="attr.fieldName"
                      type="text"
                      placeholder="e.g., customer_id"
                      class="form-input"
                    />
                  </div>

                  <!-- Data Type -->
                  <div class="form-group">
                    <label class="form-label">Data Type</label>
                    <div class="select-wrapper">
                      <select v-model="attr.dataType" class="form-input">
                        <option value="" disabled selected>Select type</option>
                        <option value="VARCHAR">VARCHAR</option>
                        <option value="INTEGER">INTEGER</option>
                        <option value="DATE">DATE</option>
                        <option value="DATETIME">DATETIME</option>
                        <option value="BOOLEAN">BOOLEAN</option>
                        <option value="DECIMAL">DECIMAL</option>
                        <option value="TEXT">TEXT</option>
                        <option value="BLOB">BLOB</option>
                        <option value="FLOAT">FLOAT</option>
                        <option value="DOUBLE">DOUBLE</option>
                        <option value="TIMESTAMP">TIMESTAMP</option>
                      </select>
                      <div class="select-arrow">▼</div>
                    </div>
                  </div>

                  <!-- Value -->
                  <div class="form-group">
                    <label class="form-label">Value</label>
                    <input
                      v-model="attr.value"
                      type="text"
                      placeholder="Sample value"
                      class="form-input"
                    />
                  </div>

                  <!-- Size -->
                  <div class="form-group">
                    <label class="form-label">Size</label>
                    <input
                      v-model="attr.size"
                      type="text"
                      placeholder="e.g., 255"
                      class="form-input"
                    />
                  </div>

                  <!-- Description -->
                  <div class="form-group">
                    <label class="form-label">Description</label>
                    <input
                      v-model="attr.description"
                      type="text"
                      placeholder="Field description"
                      class="form-input"
                    />
                  </div>
                </div>
                <button
                  class="remove-attribute-btn"
                  @click="removeAttribute(index)"
                  title="Remove attribute"
                >
                  <svg class="remove-icon" viewBox="0 0 24 24" fill="none">
                    <path
                      d="M18 6L6 18M6 6l12 12"
                      stroke="currentColor"
                      stroke-width="2"
                      stroke-linecap="round"
                    />
                  </svg>
                </button>
              </div>
            </div>

            <div v-else class="empty-attributes">
              <div class="empty-icon">
                <svg viewBox="0 0 24 24" fill="none">
                  <path
                    d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"
                    stroke="currentColor"
                    stroke-width="2"
                  />
                  <path
                    d="M12 7v6l3 3"
                    stroke="currentColor"
                    stroke-width="2"
                  />
                </svg>
              </div>
              <h4>No attributes added</h4>
              <p>Click "Add Attribute" to define field metadata</p>
            </div>
          </div>

          <!-- Form Actions -->
          <div class="form-actions">
            <button
              class="btn btn-secondary"
              @click="$emit('update:modelValue', 'provider')"
            >
              Cancel
            </button>
            <div v-if="!editAsset">
              <button
                class="btn btn-primary"
                :disabled="isRegistering || !isFormValid"
                @click="registerAsset"
              >
                <span v-if="!isRegistering" class="btn-content">
                  <svg class="btn-icon" viewBox="0 0 24 24" fill="none">
                    <path
                      d="M5 13l4 4L19 7"
                      stroke="currentColor"
                      stroke-width="2"
                      stroke-linecap="round"
                    />
                  </svg>
                  Create Asset
                </span>
                <span v-else class="btn-content loading">
                  <div class="spinner"></div>
                  Creating Asset...
                </span>
              </button>
            </div>
            <div v-else>
              <button
                class="btn btn-primary"
                :disabled="isRegistering || !isFormValid"
                @click="editExistingAsset"
              >
                <span v-if="!isRegistering" class="btn-content">
                  <svg class="btn-icon" viewBox="0 0 24 24" fill="none">
                    <path
                      d="M5 13l4 4L19 7"
                      stroke="currentColor"
                      stroke-width="2"
                      stroke-linecap="round"
                    />
                  </svg>
                  Edit Asset
                </span>
                <span v-else class="btn-content loading">
                  <div class="spinner"></div>
                  Editing New Asset...
                </span>
              </button>
            </div>
          </div>

          <!-- Status Message -->
          <transition name="fade-slide">
            <div
              v-if="registrationStatus.message"
              class="status-message"
              :class="registrationStatus.type"
            >
              <svg class="status-icon" viewBox="0 0 24 24" fill="none">
                <path
                  v-if="registrationStatus.type === 'success'"
                  d="M22 11.08V12a10 10 0 1 1-5.93-9.14M22 4 12 14.01l-3-3"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                />
                <path
                  v-if="registrationStatus.type === 'error'"
                  d="M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                />
              </svg>
              {{ registrationStatus.message }}
            </div>
          </transition>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from "vue";
import axios from "axios";
import { API_BASE_URL } from "../config";
import { userService } from "../services/UserService";
const props = defineProps({
  modelValue: { type: String },
  existingAsset: { type: Object, default: null },
});

const emit = defineEmits(["update:modelValue", "asset-created"]);
const user = userService.getCookieUser().given_name;
const editAsset = ref(false);

// State
const newAsset = ref({
  name: "",
  catagory: "",
  id: "",
  description: "",
  type: "",
  endpoint: "",
});
const attributes = ref([
  {
    fieldName: "",
    dataType: "",
    description: "",
    size: "",
    value: "",
  },
]);
const isRegistering = ref(false);
const registrationStatus = ref({ type: "", message: "" });

// Computed
const isFormValid = computed(() => {
  return newAsset.value.name.trim() && newAsset.value.endpoint.trim();
});

// Methods
function goBack() {
  emit("back");
}

watch(
  () => props.existingAsset,
  (newVal) => {
    if (newVal) {
      //newAsset.value = { ...newVal };
      console.log("New values are: ", newVal.properties.attributes);
      newAsset.value.name = newVal["properties"]["name"] || "";
      newAsset.value.description = newVal["properties"]["description"] || "";
      newAsset.value.type = newVal["dataAddress"]["type"] || "";
      newAsset.value.endpoint = newVal["dataAddress"]["baseUrl"] || "";
      editAsset.value = true;

      if (newVal.properties && newVal.properties.attributes) {
        attributes.value = [
          {
            fieldName: newVal.properties.attributes.fieldName,
            dataType: newVal.properties.attributes.dataType,
            description: newVal.properties.attributes.description,
            size: newVal.properties.attributes.size,
            value: newVal.properties.attributes.value,
          },
        ];
      }
    }
  },
  { immediate: true }
);

function addAttribute() {
  attributes.value.push({
    fieldName: "",
    dataType: "",
    description: "",
    size: "",
    value: "",
  });
}

function removeAttribute(index) {
  attributes.value.splice(index, 1);
}

async function registerAsset() {
  if (!isFormValid.value) return;

  // Filter out completely empty attributes
  const filteredAttributes = attributes.value.filter(
    (attr) =>
      attr.fieldName.trim() !== "" ||
      attr.dataType.trim() !== "" ||
      attr.description.trim() !== "" ||
      attr.size.trim() !== "" ||
      attr.value.trim() !== ""
  );

  isRegistering.value = true;
  registrationStatus.value = { type: "", message: "" };
  const id = newAsset.value.name
    .toLowerCase()
    .replace(/\s+/g, "-")
    .replace(/[^a-z0-9\-]/g, "");

  try {
    const payload = {
      name: newAsset.value.name,
      id: id,
      description: newAsset.value.description,
      endpoint: newAsset.value.endpoint,
      type: newAsset.value.type,
    };

    // Add attributes if any
    if (filteredAttributes.length > 0) {
      payload.attributesMetadata = filteredAttributes;
    }
    console.log("Payload being sent: ", payload);

    const response = await axios.post(
      `${API_BASE_URL}/assets/register`,
      payload
    );

    if (response.data.success) {
      registrationStatus.value = {
        type: "success",
        message: "Asset registered successfully!",
      };

      // Reset form and notify parent
      setTimeout(() => {
        resetForm();
        emit("asset-created");
      }, 1500);
      emit("update:modelValue", "subscriber");
    } else {
      throw new Error(response.data.error || "Failed to register asset");
    }
  } catch (error) {
    console.error("Error registering asset:", error);
    registrationStatus.value = {
      type: "error",
      message:
        error.response?.data?.message ||
        error.message ||
        "An error occurred while registering the asset",
    };
  } finally {
    isRegistering.value = false;
  }
}

async function editExistingAsset() {
  if (!isFormValid.value) return;

  // Filter out completely empty attributes
  const filteredAttributes = attributes.value.filter(
    (attr) =>
      attr.fieldName.trim() !== "" ||
      attr.dataType.trim() !== "" ||
      attr.description.trim() !== "" ||
      attr.size.trim() !== "" ||
      attr.value.trim() !== ""
  );

  isRegistering.value = true;
  registrationStatus.value = { type: "", message: "" };
  const id = newAsset.value.name
    .toLowerCase()
    .replace(/\s+/g, "-")
    .replace(/[^a-z0-9\-]/g, "");

  try {
    const payload = {
      name: newAsset.value.name,
      id: id,
      description: newAsset.value.description,
      endpoint: newAsset.value.endpoint,
      type: newAsset.value.type,
    };

    // Add attributes if any
    if (filteredAttributes.length > 0) {
      payload.attributesMetadata = filteredAttributes;
    }
    console.log("Payload being sent: ", payload);

    const response = await axios.post(
      `${API_BASE_URL}/assets/register`,
      payload
    );

    if (response.data.success) {
      registrationStatus.value = {
        type: "success",
        message: "Asset registered successfully!",
      };

      // Reset form and notify parent
      setTimeout(() => {
        resetForm();
        emit("asset-created");
      }, 1500);
      emit("update:modelValue", "subscriber");
    } else {
      throw new Error(response.data.error || "Failed to register asset");
    }
  } catch (error) {
    console.error("Error registering asset:", error);
    registrationStatus.value = {
      type: "error",
      message:
        error.response?.data?.message ||
        error.message ||
        "An error occurred while registering the asset",
    };
  } finally {
    isRegistering.value = false;
  }
}

function resetForm() {
  newAsset.value = {
    name: "",
    description: "",
    type: "",
    endpoint: "",
  };
  attributes.value = [];
}
</script>

<style scoped>
.asset-registration {
  height: 100%;
  padding: 0;
}

/* Header Section */
.header-section {
  background: linear-gradient(135deg, #009688 0%, #00695c 100%);
  color: white;
  padding: 1rem 0;
}

.header-content {
  max-width: 100%;
  margin: 0 auto;
  padding: 0 2rem;
}

.back-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  background: rgba(255, 255, 255, 0.15);
  color: white;
  border: 1px solid rgba(255, 255, 255, 0.2);
  padding: 0.75rem 1.25rem;
  border-radius: 10px;
  font-weight: 500;
  font-size: 0.9rem;
  transition: all 0.3s ease;
  cursor: pointer;
  margin-bottom: 2rem;
}

.back-btn:hover {
  background: rgba(255, 255, 255, 0.25);
  transform: translateY(-1px);
}

.back-icon {
  width: 18px;
  height: 18px;
}

.header-title {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

.title-icon {
  width: 70px;
  height: 70px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(10px);
}

.title-icon svg {
  width: 32px;
  height: 32px;
}

.title-content h1 {
  font-size: 2.5rem;
  font-weight: 700;
  margin: 0 0 0.5rem 0;
  background: linear-gradient(135deg, #fff 0%, #e2e8f0 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.title-content p {
  margin: 0;
  font-size: 1.1rem;
  opacity: 0.9;
}

/* Main Container */
.registration-container {
  max-width: 100%;
  margin: 3rem auto 2rem;
  padding: 0 2rem;
}

.form-card {
  background: white;
  border-radius: 20px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.card-header {
  padding: 2.5rem 2.5rem 1.5rem;
  border-bottom: 1px solid #f1f5f9;
}

.card-header h2 {
  font-size: 1.75rem;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 0.5rem 0;
}

.card-header p {
  color: #64748b;
  margin: 0;
  font-size: 1rem;
}

.form-content {
  padding: 0 2.5rem 2.5rem;
}

/* Form Sections */
.form-section {
  margin: 2.5rem 0;
}

.section-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 1.5rem 0;
}

/* Form Grid */
.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
}

.form-group.full-width {
  grid-column: 1 / -1;
}

.form-label {
  font-weight: 500;
  color: #374151;
  font-size: 0.9rem;
  margin-left: 5px;
}

.required {
  color: #ef4444;
}

.form-input,
.form-textarea,
.select-wrapper select {
  width: 100%;
  padding: 0.75rem 1rem;
  border: 2px solid #e2e8f0;
  border-radius: 10px;
  font-size: 0.95rem;
  transition: all 0.3s ease;
  background: white;
  color: #1e293b;
  height: 50px;
  margin-top: 5px;
}

.form-input:focus,
.form-textarea:focus,
.select-wrapper select:focus {
  outline: none;
  border-color: #009688;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-textarea {
  resize: vertical;
  min-height: 100px;
  font-family: inherit;
}

.select-wrapper {
  position: relative;
}

.select-wrapper select {
  appearance: none;
  cursor: pointer;
}

.select-arrow {
  position: absolute;
  right: 1rem;
  top: 50%;
  transform: translateY(-50%);
  pointer-events: none;
  color: #64748b;
}

.input-hint {
  font-size: 0.8rem;
  color: #64748b;
}

/* Attributes Section */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.section-title-content {
  flex: 1;
}

.section-description {
  color: #64748b;
  margin: 0.25rem 0 0 0;
  font-size: 0.9rem;
}

.add-attribute-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: #009688;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 0.75rem 1.25rem;
  font-weight: 500;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.add-attribute-btn:hover {
  background: #5a67d8;
  transform: translateY(-1px);
}

.attributes-list {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.attribute-item {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  padding: 1.5rem;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
}

.attribute-inputs {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
  flex: 1;
}

.remove-attribute-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  background: #fef2f2;
  color: #dc2626;
  border: 2px solid #fecaca;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
  flex-shrink: 0;
  margin-top: -1.5rem;
  margin-right: -1.5rem;
}

.remove-attribute-btn:hover {
  background: #fecaca;
  transform: scale(1.05);
}

.remove-icon {
  width: 18px;
  height: 18px;
}

.empty-attributes {
  text-align: center;
  padding: 3rem 2rem;
  background: #f8fafc;
  border: 2px dashed #e2e8f0;
  border-radius: 12px;
  color: #64748b;
}

.empty-icon {
  width: 48px;
  height: 48px;
  margin: 0 auto 1rem;
  color: #94a3b8;
}

.empty-attributes h4 {
  margin: 0 0 0.5rem 0;
  font-size: 1.1rem;
  color: #475569;
}

.empty-attributes p {
  margin: 0;
  font-size: 0.9rem;
}

/* Form Actions */
.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
  margin-top: 3rem;
  padding-top: 2rem;
  border-top: 1px solid #f1f5f9;
}

.btn {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.875rem 2rem;
  border: none;
  border-radius: 10px;
  font-weight: 600;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.3s ease;
  text-decoration: none;
}

.btn-primary {
  background: linear-gradient(135deg, #009688 0%, #00695c 100%);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.btn-secondary {
  background: white;
  color: #64748b;
  border: 2px solid #e2e8f0;
}

.btn-secondary:hover {
  background: #f8fafc;
  border-color: #cbd5e1;
}

.btn-content {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.btn-content.loading {
  opacity: 0.8;
}

.btn-icon {
  width: 18px;
  height: 18px;
}

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top: 2px solid white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* Status Message */
.status-message {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem 1.5rem;
  border-radius: 10px;
  margin-top: 1.5rem;
  font-weight: 500;
}

.status-message.success {
  background: #f0fdf4;
  color: #16a34a;
  border: 1px solid #bbf7d0;
}

.status-message.error {
  background: #fef2f2;
  color: #dc2626;
  border: 1px solid #fecaca;
}

.status-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

/* Animations */
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.3s ease;
}

.fade-slide-enter-from,
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* Responsive Design */
@media (max-width: 1200px) {
  .attribute-inputs {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .header-content {
    padding: 0 1.5rem;
  }

  .header-title {
    flex-direction: column;
    text-align: center;
    gap: 1rem;
  }

  .title-content h1 {
    font-size: 2rem;
  }

  .registration-container {
    padding: 0 1.5rem;
    margin: -2rem auto 2rem;
  }

  .card-header,
  .form-content {
    padding: 2rem 1.5rem;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }

  .section-header {
    flex-direction: column;
    align-items: stretch;
  }

  .attribute-item {
    flex-direction: column;
  }

  .attribute-inputs {
    grid-template-columns: 1fr;
    width: 100%;
  }

  .remove-attribute-btn {
    align-self: flex-end;
    margin-top: 1rem;
  }

  .form-actions {
    flex-direction: column;
  }

  .btn {
    justify-content: center;
  }
}

@media (max-width: 480px) {
  .header-section {
    padding: 1.5rem 0;
  }

  .title-content h1 {
    font-size: 1.75rem;
  }

  .card-header h2 {
    font-size: 1.5rem;
  }

  .attribute-inputs {
    grid-template-columns: 1fr;
  }
}
</style>
