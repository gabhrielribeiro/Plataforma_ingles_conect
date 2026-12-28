(() => {
  if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
      navigator.serviceWorker.register("/service-worker.js", { scope: "/" })
        .catch((error) => console.error("Falha ao ativar o modo PWA:", error));
    });
  }

  let installPrompt = null;
  const installButton = document.getElementById("pwa-install-button");

  if (!installButton) return;

  const isInstalled = window.matchMedia("(display-mode: standalone)").matches
    || window.navigator.standalone === true;

  if (isInstalled) {
    installButton.hidden = true;
    return;
  }

  window.addEventListener("beforeinstallprompt", (event) => {
    event.preventDefault();
    installPrompt = event;
    installButton.hidden = false;
  });

  window.addEventListener("appinstalled", () => {
    installPrompt = null;
    installButton.hidden = true;
  });

  installButton.addEventListener("click", async () => {
    if (!installPrompt) return;

    installPrompt.prompt();
    await installPrompt.userChoice;
    installPrompt = null;
    installButton.hidden = true;
  });
})();
