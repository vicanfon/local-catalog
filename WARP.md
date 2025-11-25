# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project overview

This repository is a "Local Catalog" / validator application composed of:
- A Python FastAPI backend under `backend` that orchestrates interactions with an EDC/Dataspace environment, a MongoDB instance, and exposes a REST API under `/validator-api`.
- A Vue 3 + PrimeVue SPA frontend under `frontend` that provides subscriber, consumer, and provider UIs on top of the backend.
- A `docker-compose.yml` that wires the pre-built backend and frontend images together for local demo use.

The typical user flow is:
1. A user authenticates via the Keycloak-backed dash button and/or a simple username login handled by the backend.
2. As a **subscriber**, the user registers remote catalog endpoints and participant DIDs.
3. As a **consumer**, the app pulls a federated asset catalog from those endpoints, decorating assets with required credentials and policy metadata.
4. As a **provider**, the user registers and publishes assets into the provider catalog, optionally with custom policies.
5. The user negotiates contracts and triggers data transfers that are executed via the consumer control plane and provider DSP endpoints.

## How to run the project

### Top-level (Docker-based)

From the repo root:

```bash path=null start=null
docker-compose up -d
```

This starts the backend on port `8000` and frontend on `8080` using the images referenced in `docker-compose.yml` (`ds2/tester-backend:$APP_VERSION` and `ds2/tester-frontend:$APP_VERSION`).

Key configuration in `docker-compose.yml`:
- The backend receives all EDC- and catalog-related URLs and API keys via environment variables (e.g. `CONSUMER_CONTROL_PLANE`, `CONSUMER_FEDERATED_CATALOG`, `PROVIDER_DSP_URL`, `API_KEY`, `CATALOG_API_KEY`).
- The backend code is mounted into the container with `./backend:/app` for live code editing.
- The frontend source is mounted with `./frontend/src:/app/src` for live UI tweaks.

### Backend (FastAPI) local development

From the repo root:

```bash path=null start=null
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Notes for backend dev:
- The FastAPI app is defined in `backend/main.py` as `app`.
- The service assumes MongoDB is reachable at `mongodb://localhost:27017/` with database `validator_app` and a `users` collection; start MongoDB locally before using login/subscription endpoints.
- EDC- and dataspace-related URLs, IDs, and API keys are driven via environment variables and default to a `datashare.ds2.icelab.cloud` deployment (see `backend/config.py`). When pointing to a different environment, prefer overriding env vars rather than editing constants.
- Use `/validator-api/debug` to quickly verify that the backend is reachable.

### Frontend (Vue 3 + PrimeVue) local development

From the repo root:

```bash path=null start=null
cd frontend
npm install
npm run serve
```

Notes for frontend dev:
- The dev server runs on `http://localhost:8080`.
- For local dev, the frontend uses `frontend/src/config.js`, where `API_BASE_URL` defaults to `http://localhost:8000/validator-api`.
- When running via Docker, API URLs are also controlled via environment variables such as `VUE_APP_API_BASE_URL` and `VUE_APP_CONSUMER_FEDERATED_CATALOG` (see `docker-compose.yml`).

### Building images

Backend images are defined by:
- `backend/Dockerfile` (dev/"reload"-friendly image using `uvicorn ... --reload`).
- `backend/DockerfileProd` (production-oriented image without autoreload).

Example (from repo root):

```bash path=null start=null
# Dev-style image
docker build -t local/validator-backend -f backend/Dockerfile backend

# Production-style image
docker build -t local/validator-backend-prod -f backend/DockerfileProd backend
```

The frontend build is handled by Vue CLI:

```bash path=null start=null
cd frontend
npm run build
```

This uses `vue-cli-service build` as defined in `frontend/package.json`.

### Tests and linting

- The Python backend `requirements.txt` does not currently include a test runner (e.g. `pytest`) or linters (e.g. `ruff`, `flake8`), and there are no `tests/` modules checked in.
- The frontend `package.json` includes `eslint` as a dev dependency but defines no `npm run lint` or `npm test` scripts.

There is therefore no standard, project-wide test or lint command defined yet; if you add tests or lint tooling, also add the corresponding CLI entry points here.

## Backend architecture (FastAPI)

### Core modules

- `backend/main.py`
  - Creates the `FastAPI` app, configures CORS, and defines all public REST endpoints under `/validator-api/...`.
  - Imports domain models from `backend/models.py` and EDC integration helpers from `backend/edc_client.py`.
  - Connects to MongoDB via `pymongo.MongoClient("mongodb://localhost:27017/")` and uses the `validator_app.users` collection for simple username-based accounts and catalog subscriptions.
  - Pulls all dataspace configuration from `backend/config.py`.

- `backend/config.py`
  - Central configuration module; all EDC and catalog URLs, IDs, and API keys are derived from environment variables with sensible defaults.
  - Key values include:
    - `HOST`: base host for provider public APIs.
    - `CONSUMER_CONTROL_PLANE`, `CONSUMER_FEDERATED_CATALOG`, `PROVIDER_FEDERATED_CATALOG`, `REQUESTED_CATALOG`.
    - `PROVIDER_DSP_URL`, `PROVIDER_ID`, `CONSUMER_ID`, `PROVIDER_PUBLIC_API`, `ASSET_REGISTRATION`, `PROVIDER_CATALOG_SERVER`.
    - Derived endpoints such as `CATALOG_URL`, `CONTRACT_NEGOTIATION_URL`, `TRANSFER_PROCESS_URL`, `POLICIES_URL`, `ASSETS_URL`.
    - Header templates for control-plane vs catalog calls (`CONTROL_PLANE_HEADERS`, `CATALOG_HEADERS`, `PROVIDER_HEADERS`).
  - When porting this app to a new dataspace, start by updating environment variables consumed here.

- `backend/models.py`
  - Pydantic models representing:
    - `CredentialSubject` and `Credential` structures returned by the identity hub/federated catalog.
    - `Permission` and `AssetWithPermissions` for representing an asset plus its required credentials and whether a contract can be established.
  - These models are distinct from the internal models in `edc_client.py`, which also defines its own `Credential` for raw VC payloads; be explicit about which `Credential` you import.

- `backend/edc_client.py`
  - Encapsulates all interaction with the consumer control plane and federated catalog.
  - Key responsibilities:
    - `get_consumer_credentials(participant_id)`: calls the consumer federated catalog `/api/identity/v1alpha/credentials`, filters credentials by `participantContextId`, and extracts verifiable credentials from the nested JSON structure.
    - `extract_assets_from_catalog(...)`: walks the EDC catalog response recursively (handling `dcat:dataset` and `dcat:catalog`) and normalizes out a flat list of dataset-like assets with stable IDs.
    - `extract_required_credentials(policy)`: parses ODRL policy structures (including nested `odrl:and`, `odrl:or`, `odrl:xone`) to compute the set of required credential types and human-readable constraint strings.
    - `has_credential(...)`: checks whether a user has a credential type and, optionally, that its subject claims satisfy a given constraint (e.g. `AgreementAccess.dataspace`).
    - `get_assets_with_permissions(consumer_did, end_point, did)`: uses `CATALOG_URL` and the EDC catalog request format to pull a catalog from a given provider endpoint, decorates each asset with required credentials and constraint metadata, and groups results by `end_point`. This returns a mapping `{endpoint -> [asset_entry, ...]}` where each `asset_entry` is what the frontend consumes.
    - `establish_contract_and_transfer(asset_id_or_obj, end_point, did)`: resolves an asset (by ID or full object) via `get_assets_with_permissions`, constructs a `ContractRequest` against the appropriate control plane URL, polls the control plane for negotiation completion, and ultimately returns a tuple of negotiation + contract agreement IDs. It does **not** itself initiate the transfer; that is handled by `main.py`.
    - `is_expiration_date_valid(...)`: utility for interpreting credential expiry dates.

The general pattern for new EDC integrations is:
1. Add configuration to `config.py` (URL, IDs, keys).
2. Implement an HTTPX-based helper in `edc_client.py` that speaks the EDC API.
3. Expose a small, typed endpoint in `main.py` that turns that helper into a REST API method consumed by the UI.

### Main API surface

All routes live in `backend/main.py` and are prefixed with `/validator-api`:

- **Diagnostics**
  - `GET /validator-api/debug`: simple health check for the backend.

- **Credentials and participants**
  - `GET /validator-api/credentials?participant_id=...`: returns a list of credentials for a given participant DID using `get_consumer_credentials`.
  - `GET /validator-api/participants`: lists participants from the consumer federated catalog.
  - `GET /validator-api/participants/filtered?role=provider|consumer`: wraps the participants endpoint with simple role-based filtering, and returns fallback participants if the control plane is unreachable.
  - `GET /validator-api/participants/roles/{participant_id}`: lightweight heuristic to classify a participant as `provider`, `consumer`, or default `consumer` based on ID/name substrings.

- **Assets – federated catalog**
  - `GET /validator-api/assets?consumer_did=...&endpoint=...&did=...`:
    - Invokes `get_assets_with_permissions` to fetch and decorate assets from a remote provider for the given consumer DID.
    - Returns assets grouped by `endpoint`; the frontend treats each `asset_entry` as a rich object containing permissions, required credentials, and policy constraints.

- **Assets – provider catalog management**
  - `POST /validator-api/assets/register`:
    - Accepts a simplified payload (`name`, `id`, `description`, `endpoint`, and optional `attributesMetadata`).
    - Creates an EDC asset in the provider control plane via `ASSET_REGISTRATION/api/management/v3/assets`.
    - Does **not** publish or attach a contract definition.
  - `PUT /validator-api/provider/assets/{asset_id}`: fetches the current EDC asset and updates it with a merged payload.
  - `DELETE /validator-api/provider/assets/{asset_id}`: deletes an asset from the provider control plane.
  - `GET /validator-api/provider/assets`: queries the provider’s own assets using EDC’s `QuerySpec` on `ASSET_REGISTRATION/api/management/v3/assets/request`.
  - `POST /validator-api/assets/publish/{asset_id}`:
    - Accepts the full asset object and either a reference to a default policy or a custom policy definition.
    - First toggles the asset’s `published` property to `"1"` via `PUT`.
    - Optionally creates a new `PolicyDefinition` for a custom policy.
    - Creates a `ContractDefinition` that binds the asset ID to the selected policy ID.

- **Contract negotiation and transfer**
  - `POST /validator-api/contract`:
    - Takes `asset_id`, `end_point`, and `did` in the body.
    - Delegates to `establish_contract_and_transfer(...)` to perform the contract negotiation against the provider via the consumer control plane.
    - Returns `negotiation_id` and `contract_agreement_id` on success.
  - `POST /validator-api/contract/transfer`:
    - Accepts a transfer initiation payload from the frontend (EDC `TransferRequest`-like structure).
    - Posts to `TRANSFER_PROCESS_URL` with `CATALOG_HEADERS` and returns a `transfer_id` extracted from the EDC response.
  - `GET /validator-api/contract/data/{transfer_id}/{provider}`:
    - Uses the consumer control plane’s `edrs/{transfer_id}/dataaddress` endpoint to obtain an authorization token.
    - Calls the provider’s public API `HOST/{provider}/public/api/public` with that token and returns the raw or JSON-parsed data.
  - `POST /validator-api/contract/full`:
    - Convenience endpoint that combines contract negotiation and transfer into one call, primarily for scripted or older flows.

- **User and subscription management (MongoDB-backed)**
  - `POST /validator-api/login`:
    - Given a `username`, creates a user document with `subscriptions: []` if missing and returns the stored user.
  - `POST /validator-api/users/{username}/endpoints`:
    - Adds a `{endpoint, participant_did}` subscription entry for a user using `$addToSet` to avoid duplicates.
  - `GET /validator-api/users/{username}/endpoints`:
    - Returns all stored subscriptions for a user.

These user/subscription endpoints back the "Subscriber" and "Consumer" views in the frontend.

## Frontend architecture (Vue 3 + PrimeVue)

### App bootstrapping and global config

- `frontend/src/main.js`
  - Creates the Vue 3 application, registers PrimeVue with the Aura theme, and mounts the root `App.vue`.
  - Integrates two web components:
    - `dash-button-web` (used for Keycloak-based login in the header).
    - `json-data-viewer` (used to render retrieved datasets).

- `frontend/src/App.vue`
  - Thin wrapper that renders `HomeView` and sets some global styling.

- `frontend/src/config.js`
  - Defines `API_BASE_URL` (defaults to `http://localhost:8000/validator-api`) and `CONSUMER_FEDERATED_CATALOG` (read from `VUE_APP_CONSUMER_FEDERATED_CATALOG` or a localhost default).
  - Use this file as the single place to retarget the frontend to a different backend host when not relying on Docker env vars.

- `frontend/src/services/UserService.js`
  - Utility for reading a Keycloak JWT from the `ZDZW_cookie` cookie and decoding it client-side.
  - Also exposes helpers for working with a `keycloak` entry in `localStorage`.
  - The main Home view currently uses a hard-coded `user = "Kronos"` for login, but `AssetRegistration` uses `userService.getCookieUser().given_name` to populate the owner field when a cookie is present.

### High-level layout: HomeView and sub-views

- `frontend/src/views/HomeView.vue` is the main orchestrator component:
  - Renders the top navigation bar, Keycloak dash button, and a sidebar (`frontend/src/component/Sidebar.vue`) that controls the current view (`subscriber`, `consumer`, `provider`, or `asset`).
  - Maintains global reactive state for:
    - `currentView`: which role-specific view is active.
    - `participants`: list of known participants from `/validator-api/participants`.
    - `selectedParticipant`: which participant DID to query for credentials.
    - `credentials`: credentials for the selected participant from `/validator-api/credentials`.
    - `assets`: consumer-facing assets, hydrated via `/validator-api/assets`.
    - `providerAssets`: provider’s own assets from `/validator-api/provider/assets`.
    - Contract negotiation/transfer status and retrieved data for the request-access modal.
  - On mount:
    - Loads participants from `/validator-api/participants`.
    - Logs the user in via `/validator-api/login` (currently with the hard-coded name `Kronos`).
    - Fetches provider assets for the default participant.
  - Watches `selectedParticipant` and switches views based on roles returned by `/validator-api/participants/roles/{participant_id}`:
    - If the participant has a `provider` role, it activates the provider view and loads provider assets.
    - Otherwise, it defaults to the subscriber view and loads participant credentials.
  - Provides the main interaction flows:
    - **Publishing assets:**
      - Opens a "Publish Asset" modal with default policy options and a custom-policy builder.
      - For default policies, it uses pre-built ODRL-like policy templates defined inline (`defaultPolicies`).
      - For custom policies, it builds a `PolicyDefinition` JSON from the UI state.
      - Calls `POST /validator-api/assets/publish/{asset_id}` with `{ asset, policy_type, selected_policy_id, custom_policy }`.
    - **Registering assets (wizard):**
      - Maintains `newAsset` state and optional attributes metadata.
      - Calls `POST /validator-api/assets/register` with `name`, `description`, and `endpoint` (and, in the `AssetRegistration` view, also `id`, `type`, and `attributesMetadata`).
      - Upon success, refreshes participants and/or assets.
    - **Contract negotiation and transfer:**
      - `openContractModal(asset)` sets modal state and triggers `establishContract`.
      - `establishContract` posts to `/validator-api/contract` with `asset_id`, `end_point`, and `did`.
      - On success, it calls `initiateTransfer` which posts to `/validator-api/contract/transfer` and then polls `/validator-api/contract/data/{transfer_id}/{provider}` via `pollTransferStatus` and `getTransferredData` until data is available.
      - Retrieved data is passed into the `json-data-viewer` component for inspection.

Sub-views are responsible for role-specific UI and additional backend calls:

- `frontend/src/views/SubscriberView.vue`
  - UI for managing catalog subscriptions per user.
  - For the current `user`, it calls:
    - `POST /validator-api/users/{user}/endpoints` to add a new `{endpoint, participant_did}` subscription (with basic URL/DID validation and deduplication).
    - `GET /validator-api/users/{user}/endpoints` to list active subscriptions.
  - Maintains `subscribedEndpoints` locally and provides an "unsubscribe" UI (in-memory removal only; server-side delete is noted as a TODO in comments).

- `frontend/src/views/ConsumerView.vue`
  - Given the user’s subscriptions, fetches available assets per subscription via:
    - `GET /validator-api/users/{user}/endpoints` for the list of subscriptions.
    - `GET /validator-api/assets?consumer_did=...&endpoint=...&did=...` per subscription.
  - Flattens responses into `catalogAssets` and renders them grouped by endpoint.
  - For each asset, shows description, required credentials, whether the current user possesses them, and provides "Details" and "Request Access" actions.
  - Asset details are resolved using provider-side metadata from `/validator-api/provider/assets` and shown in a modal.

- `frontend/src/views/ProviderView.vue`
  - Displays the provider’s own catalog as a grid of cards from the `providerAssets` prop supplied by `HomeView`.
  - Shows whether each asset is in `Published` or `Draft` state based on the EDC `properties.published` flag.
  - Emits `publish-asset` for draft assets and `edit-asset` for published ones; those events are handled in `HomeView` to open the publish modal or the `AssetRegistration` view.

- `frontend/src/views/AssetRegistration.vue`
  - Implements a full-screen wizard for creating or editing a single asset.
  - When creating a new asset:
    - Derives an `id` from `name` (lowercase, dashed, alphanumeric-only).
    - Sends `name`, `id`, `description`, `endpoint`, `type`, and optional `attributesMetadata` to `POST /validator-api/assets/register`.
  - When editing an existing asset passed via the `existingAsset` prop:
    - Pre-populates the form from `properties` and `dataAddress` of the EDC asset object.
    - Sends an equivalent payload to the same `/assets/register` endpoint and treats it as an update.
  - Emits `update:modelValue` to navigate back to the provider or subscriber view on completion.

Other notable components:
- `frontend/src/component/Sidebar.vue` (not detailed here) controls navigation and the collapsed state of the left sidebar that determines `currentView`.

## Data and external dependencies

- **MongoDB**
  - Required for user login and subscription storage. Without a running MongoDB on `localhost:27017`, the `/validator-api/login` and `/validator-api/users/...` endpoints will fail.

- **EDC / dataspace services**
  - The backend expects a running EDC-like deployment for:
    - Consumer control plane (`CONSUMER_CONTROL_PLANE`).
    - Consumer federated catalog (`CONSUMER_FEDERATED_CATALOG`).
    - Provider control plane (`ASSET_REGISTRATION`, `PROVIDER_DSP_URL`).
  - Defaults in `config.py` point to `https://datashare.ds2.icelab.cloud/...` and will need to be adjusted if you run against a different dataspace.

- **Keycloak / identity**
  - The frontend embeds a `dash-button` web component configured to hit a `keycloak.ds2.icelab.cloud` realm.
  - `UserService` can derive the user from a JWT stored in the `ZDZW_cookie` cookie; if that cookie is missing, some views fall back to a hard-coded username.

When modifying flows that depend on any of these external systems, prefer adjusting `backend/config.py` and `frontend/src/config.js` (plus the dash-button props in `HomeView.vue`) rather than scattering new constants through the codebase.
