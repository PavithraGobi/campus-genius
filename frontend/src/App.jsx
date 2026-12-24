import { useCallback, useEffect, useRef, useState } from "react";
import Sidebar from "./components/Sidebar.jsx";
import StatusStrip from "./components/StatusStrip.jsx";
import UploadPanel from "./components/UploadPanel.jsx";
import LibraryPanel from "./components/LibraryPanel.jsx";
import AskPanel from "./components/AskPanel.jsx";
import SearchPanel from "./components/SearchPanel.jsx";
import VivaPanel from "./components/VivaPanel.jsx";
import SettingsPanel from "./components/SettingsPanel.jsx";
import { configError, getHealth } from "./api/client.js";
import { useDocumentLibrary } from "./hooks/useDocumentLibrary.js";
import { getStoredTheme, applyTheme } from "./lib/preferences.js";

export default function App() {
  const [tab, setTab] = useState("upload");
  const [health, setHealth] = useState("checking");
  const [lastUpload, setLastUpload] = useState(null);
  const [askDocumentId, setAskDocumentId] = useState("");
  const { documents, addDocument, refresh, reload } = useDocumentLibrary();

  useEffect(() => {
    applyTheme(getStoredTheme());
  }, []);

  // Free hosting sleeps when idle, so failures in the first 90 s mean "waking up".
  const failingSince = useRef(null);
  const checking = useRef(false);
  const check = useCallback(async () => {
    if (configError || checking.current) return;
    checking.current = true;
    try {
      await getHealth();
      failingSince.current = null;
      setHealth("ok");
    } catch {
      failingSince.current ??= Date.now();
      setHealth(Date.now() - failingSince.current < 90000 ? "waking" : "error");
    } finally {
      checking.current = false;
    }
  }, []);

  useEffect(() => {
    check();
    const timer = setInterval(check, health === "ok" ? 30000 : 5000);
    return () => clearInterval(timer);
  }, [check, health]);

  // Saved documents could not load while the server was asleep, so reload them.
  useEffect(() => {
    if (health === "ok") reload();
  }, [health, reload]);

  function retryHealth() {
    failingSince.current = null;
    setHealth("waking");
    check();
  }

  function goAskWithDocument(id) {
    setAskDocumentId(id);
    setTab("ask");
  }

  function handleUploaded(doc) {
    addDocument(doc);
    setLastUpload({ filename: doc.filename, uploadedAt: doc.created_at });
  }

  const readyCount = documents.filter((d) => d.status === "ready").length;

  if (configError) {
    return (
      <div className="error-state config-error" role="alert">
        <div className="error-state-message">The app is not configured</div>
        <div className="error-state-hint">{configError}</div>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <Sidebar
        active={tab}
        onChange={setTab}
        readyCount={readyCount}
        totalCount={documents.length}
      />
      <main className="app-main">
        <StatusStrip health={health} documents={documents} lastUpload={lastUpload} />
        {(health === "waking" || health === "error") && (
          <div className="server-banner" role="status">
            <span>
              {health === "waking"
                ? "Waking up server… this can take about a minute on the free tier."
                : "The server is not responding."}
            </span>
            <button type="button" className="ghost-button" onClick={retryHealth}>
              Retry
            </button>
          </div>
        )}
        {tab === "upload" && (
          <UploadPanel
            documents={documents}
            onUploaded={handleUploaded}
            onAsk={goAskWithDocument}
            onOpenLibrary={() => setTab("library")}
          />
        )}
        <div style={{ display: tab === "ask" ? "block" : "none" }}>
          <AskPanel documents={documents} presetDocumentId={askDocumentId} />
        </div>
        {tab === "search" && <SearchPanel documents={documents} />}
        {tab === "viva" && <VivaPanel documents={documents} />}
        {tab === "library" && (
          <LibraryPanel documents={documents} onRefresh={refresh} onAsk={goAskWithDocument} />
        )}
        {tab === "settings" && <SettingsPanel />}
      </main>
    </div>
  );
}
