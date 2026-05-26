import { createStore } from "/js/AlpineStore.js";
import { toastFrontendSuccess, toastFrontendError } from "/components/notifications/notification-store.js";

export const store = createStore("wildArbStore", {
    status: "idle",
    init() { this.loadSettings(); },
    loadSettings() { console.log("Wild Arb Settings loaded"); },
    onSave() { toastFrontendSuccess("Wild Arb settings saved", "Wild Arbitrage Bot"); },
    onError(msg) { toastFrontendError(msg, "Wild Arbitrage Bot"); },
});
