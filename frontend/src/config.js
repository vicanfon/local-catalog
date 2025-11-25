// Load API base URL from environment variable or use default
export const API_BASE_URL = "http://localhost:8000/validator-api";
export const CONSUMER_FEDERATED_CATALOG =
  process.env.VUE_APP_CONSUMER_FEDERATED_CATALOG ||
  "http://127.0.0.1:8080/consumer/cs";
