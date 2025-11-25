<template>
  <div class="provider-view">
    <!-- Header Section -->
    <div class="header-section">
      <div class="header-content">
        <div class="title-section">
          <h1 class="title">My Data Assets</h1>
          <span class="catalog-badge">Provider Catalog</span>
        </div>
      </div>
    </div>

    <!-- Assets Grid -->
    <section class="assets-section">
      <div v-if="providerAssets.length" class="assets-grid">
        <div v-for="asset in providerAssets" :key="asset.id" class="asset-card">
          <div class="card-header">
            <div class="asset-info">
              <h3 class="asset-id">{{ asset.properties?.name }}</h3>
              <div class="asset-meta">
                <span
                  class="status-badge"
                  :class="{
                    published: asset.properties?.published === '1',
                    draft: asset.properties?.published !== '1',
                  }"
                >
                  {{
                    asset.properties?.published === "1" ? "Published" : "Draft"
                  }}
                </span>
              </div>
            </div>
          </div>

          <p class="asset-description">
            {{ asset.properties?.description || "No description provided" }}
          </p>

          <div class="card-actions">
            <button
              v-if="asset.properties?.published === '1'"
              class="btn btn-secondary"
              @click="$emit('edit-asset', asset)"
            >
              <svg class="btn-icon" viewBox="0 0 24 24">
                <path
                  d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"
                />
                <path
                  d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"
                />
              </svg>
              Edit Asset
            </button>
            <button
              v-else
              class="btn btn-primary"
              @click="$emit('publish-asset', asset)"
            >
              <svg class="btn-icon" viewBox="0 0 24 24">
                <path d="M8 12h8m-4-4v8" />
              </svg>
              Publish Asset
            </button>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="empty-state">
        <div class="empty-icon">📁</div>
        <h3 class="empty-title">No assets published yet</h3>
        <p class="empty-description">
          Create your first asset to make it available to consumers.
        </p>
        <button class="btn btn-primary empty-action">
          <svg class="btn-icon" viewBox="0 0 24 24">
            <path d="M12 5v14m-7-7h14" />
          </svg>
          Create First Asset
        </button>
      </div>
    </section>
  </div>
</template>

<script setup>
defineProps({
  providerAssets: {
    type: Array,
    default: () => [],
  },
});

const emit = defineEmits(["publish-asset", "edit-asset"]);

const editAsset = (asset) => {
  // Implement asset editing
  console.log("Edit asset:", asset);
};
</script>

<style scoped>
.provider-view {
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

/* Assets Section */
.assets-section {
  margin-bottom: 2rem;
}

.assets-grid {
  display: grid;
  gap: 1.5rem;
  grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
}

/* Asset Card */
.asset-card {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  padding: 2rem;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  display: flex;
  flex-direction: column;
  height: 100%;
}

.asset-card:hover {
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  transform: translateY(-4px);
  border-color: #009688;
}

.card-header {
  margin-bottom: 1.5rem;
}

.asset-info {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.asset-id {
  font-size: 1.25rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
  line-height: 1.4;
  word-break: break-word;
}

.asset-meta {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.status-badge {
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.status-badge.published {
  background: #c6f6d5;
  color: #22543d;
}

.status-badge.draft {
  background: #fed7d7;
  color: #742a2a;
}

.asset-description {
  color: #718096;
  font-size: 0.95rem;
  line-height: 1.6;
  margin: 0 0 2rem 0;
  flex: 1;
}

.card-actions {
  margin-top: auto;
  display: flex;
  justify-content: flex-end;
}

/* Buttons */
.btn {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 10px;
  font-weight: 600;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.2s ease;
  text-decoration: none;
  white-space: nowrap;
}

.btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.btn-primary {
  background: #009688;
  color: white;
}

.btn-primary:hover {
  background: #5a67d8;
  box-shadow: 0 4px 16px rgba(102, 126, 234, 0.4);
}

.btn-secondary {
  background: #e2e8f0;
  color: #4a5568;
}

.btn-secondary:hover {
  background: #cbd5e0;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.btn-icon {
  width: 16px;
  height: 16px;
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  background: white;
  border: 2px dashed #e2e8f0;
  border-radius: 20px;
  margin: 2rem 0;
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 1.5rem;
  opacity: 0.7;
}

.empty-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0 0 0.5rem 0;
}

.empty-description {
  color: #718096;
  font-size: 1rem;
  margin: 0 0 2rem 0;
  max-width: 400px;
  margin-left: auto;
  margin-right: auto;
}

.empty-action {
  margin-top: 1rem;
}

/* Responsive Design */
@media (max-width: 1024px) {
  .assets-grid {
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
  }
}

@media (max-width: 768px) {
  .provider-view {
    padding: 1rem;
  }

  .header-section {
    padding: 2rem 1.5rem;
    margin-bottom: 2rem;
  }

  .header-content {
    flex-direction: column;
    align-items: flex-start;
    gap: 1.5rem;
  }

  .title {
    font-size: 1.75rem;
  }

  .endpoint-info {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.75rem;
  }

  .endpoint-url {
    font-size: 0.8rem;
    padding: 0.5rem 1rem;
  }

  .assets-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .asset-card {
    padding: 1.5rem;
  }
}

@media (max-width: 480px) {
  .header-section {
    padding: 1.5rem;
  }

  .title-section {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.75rem;
  }

  .asset-card {
    padding: 1.25rem;
  }

  .card-actions {
    justify-content: stretch;
  }

  .btn {
    flex: 1;
    justify-content: center;
  }
}

/* Animation for card entrance */
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.asset-card {
  animation: fadeInUp 0.5s ease forwards;
}

.asset-card:nth-child(1) {
  animation-delay: 0.1s;
}
.asset-card:nth-child(2) {
  animation-delay: 0.2s;
}
.asset-card:nth-child(3) {
  animation-delay: 0.3s;
}
.asset-card:nth-child(4) {
  animation-delay: 0.4s;
}
.asset-card:nth-child(5) {
  animation-delay: 0.5s;
}
</style>
