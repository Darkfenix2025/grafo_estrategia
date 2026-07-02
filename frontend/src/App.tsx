import { useState } from "react";
import ClientPanel from "./components/ClientPanel";
import CaseDetail from "./components/CaseDetail";
import GraphView from "./components/GraphView";
import HallazgosBoard from "./components/HallazgosBoard";
import PatternCards from "./components/PatternCards";
import SearchBar from "./components/SearchBar";
import IngestForm from "./components/IngestForm";
import type { Case } from "./api/client";

type Tab = "graph" | "hallazgos" | "patrones" | "buscar" | "ingresar";

const TABS: { id: Tab; label: string }[] = [
  { id: "graph", label: "Grafo" },
  { id: "hallazgos", label: "Hallazgos" },
  { id: "patrones", label: "Patrones" },
  { id: "buscar", label: "Búsqueda" },
  { id: "ingresar", label: "Ingresar" },
];

export default function App() {
  const [selectedCase, setSelectedCase] = useState<Case | null>(null);
  const [tab, setTab] = useState<Tab>("graph");
  const [clientId, setClientId] = useState<number | null>(null);
  // Usamos un contador para refrescar el ClientPanel tras una ingesta
  const [refreshKey, setRefreshKey] = useState(0);

  const handleSelectCase = (c: Case) => {
    setSelectedCase(c);
    setClientId(c.client_id);
  };

  return (
    <div style={{ display: "flex", height: "100vh", fontFamily: "system-ui, sans-serif", overflow: "hidden" }}>
      {/* Sidebar */}
      <aside style={{ width: 280, borderRight: "1px solid #ddd", overflow: "auto", padding: 16, flexShrink: 0 }}>
        <h1 style={{ margin: "0 0 2px", fontSize: 20, color: "#1e293b" }}>JurisGraph</h1>
        <p style={{ margin: "0 0 16px", fontSize: 11, color: "#94a3b8", letterSpacing: "0.05em", textTransform: "uppercase" }}>
          Grafo de Conocimiento Judicial
        </p>
        <ClientPanel
          key={refreshKey}
          onSelectCase={handleSelectCase}
          selectedCaseId={selectedCase?.id ?? null}
        />
      </aside>

      {/* Main content */}
      <main style={{ flex: 1, display: "flex", flexDirection: "column", overflow: "hidden" }}>
        {/* Tabs */}
        <nav style={{ display: "flex", borderBottom: "1px solid #e5e7eb", padding: "0 16px", background: "#fff", flexShrink: 0 }}>
          {TABS.map((t) => (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              style={{
                padding: "12px 16px",
                border: "none",
                background: "none",
                cursor: "pointer",
                borderBottom: tab === t.id ? "2px solid #2563eb" : "2px solid transparent",
                fontWeight: tab === t.id ? 600 : 400,
                color: tab === t.id ? "#2563eb" : "#6b7280",
                fontSize: 13,
                transition: "color 0.15s",
              }}
            >
              {t.label}
            </button>
          ))}
        </nav>

        {/* Content */}
        <div style={{ flex: 1, overflow: "auto", padding: 16 }}>
          {/* Grafo */}
          {tab === "graph" && (
            <div style={{ display: "flex", gap: 16, height: "100%" }}>
              <div style={{ flex: 1, minHeight: 0 }}>
                {clientId ? (
                  <GraphView clientId={clientId} key={clientId} />
                ) : (
                  <EmptyState text="Seleccioná un cliente en el panel izquierdo para ver el grafo" />
                )}
              </div>
              {selectedCase && (
                <div style={{ width: 400, overflow: "auto", flexShrink: 0 }}>
                  <CaseDetail caseData={selectedCase} />
                </div>
              )}
            </div>
          )}

          {/* Hallazgos */}
          {tab === "hallazgos" && <HallazgosBoard />}

          {/* Patrones */}
          {tab === "patrones" && (
            clientId ? (
              <PatternCards clientId={clientId} />
            ) : (
              <EmptyState text="Seleccioná un cliente para ver sus patrones detectados" />
            )
          )}

          {/* Búsqueda */}
          {tab === "buscar" && <SearchBar />}

          {/* Ingresar expediente */}
          {tab === "ingresar" && (
            <div style={{ maxWidth: 700 }}>
              <IngestForm
                onIngested={() => setRefreshKey((k) => k + 1)}
              />
              <div style={{ padding: 16, border: "1px solid #fde68a", borderRadius: 8, background: "#fffbeb", fontSize: 13 }}>
                <p style={{ margin: "0 0 6px", fontWeight: 600, color: "#92400e" }}>Formato esperado</p>
                <p style={{ margin: 0, color: "#78350f", lineHeight: 1.5 }}>
                  El archivo debe ser un <code>.md</code> generado por el <strong>concateneitor</strong>,
                  con el contenido completo del expediente. El sistema detectará automáticamente el número
                  de expediente, tipo de caso y fuente (PJN / SCBA) a partir del contenido.
                </p>
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

function EmptyState({ text }: { text: string }) {
  return (
    <div style={{
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      height: "100%",
      minHeight: 300,
      color: "#9ca3af",
      textAlign: "center",
      fontSize: 14,
    }}>
      <p style={{ maxWidth: 300 }}>{text}</p>
    </div>
  );
}
