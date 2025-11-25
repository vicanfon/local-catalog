import { createApp } from "vue";
import "primeicons/primeicons.css";
import { defineCustomElements as defineDashButton } from "dash-button-web/loader";
import { defineCustomElements as defineDataPreviewer } from "json-data-viewer/loader";
import "@fortawesome/fontawesome-free/css/all.css";
import PrimeVue from "primevue/config";
import Aura from "@primeuix/themes/aura";

import App from "./App.vue";
const app = createApp(App);
app.use(defineDashButton);
app.use(defineDataPreviewer);
app.use(PrimeVue, {
  theme: {
    preset: Aura,
  },
});

app.mount("#app");
