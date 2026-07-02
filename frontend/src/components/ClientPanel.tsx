import { useEffect, useState } from "react";
import { getClients, getCases } from "../api/client";
import type { Client, Case } from "../api/client";

interface Props {
  onSelectCase: (c: Case) => void;
  selectedCaseId: number | null;
}

export default function ClientPanel({ onSelectCase, selectedCaseId }: Props) {
  const [clients, setClients] = useState<Client[]>([]);
  const [casesMap, setCasesMap] = useState<Record<number, Case[]>>({});
  const [expanded, setExpanded] = useState<Set<number>>(new Set());

  useEffect(() => {
    getClients().then(setClients).catch(console.error);
  }, []);

  const toggleClient = async (clientId: number) => {
    const next = new Set(expanded);
    if (next.has(clientId)) {
      next.delete(clientId);
    } else {
      next.add(clientId);
      if (!casesMap[clientId]) {
        const cases = await getCases({ client_id: clientId });
        setCasesMap((prev) => ({ ...prev, [clientId]: cases }));
      }
    }
    setExpanded(next);
  };

  return (
    <div>
      <h3 style={{ margin: "0 0 8px", fontSize: 14, color: "#888" }}>Clientes</h3>
      {clients.length === 0 && <p style={{ fontSize: 13, color: "#aaa" }}>No hay clientes cargados</p>}
      {clients.map((client) => (
        <div key={client.id} style={{ marginBottom: 8 }}>
          <button
            onClick={() => toggleClient(client.id)}
            style={{
              width: "100%",
              textAlign: "left",
              padding: "8px 10px",
              border: "1px solid #e5e7eb",
              borderRadius: 6,
              background: expanded.has(client.id) ? "#f0f4ff" : "#fff",
              cursor: "pointer",
              fontWeight: 500,
              fontSize: 13,
            }}
          >
            {expanded.has(client.id) ? "▼" : "▶"} {client.name}
            {client.dni && <span style={{ color: "#999", marginLeft: 6 }}>({client.dni})</span>}
          </button>
          {expanded.has(client.id) && casesMap[client.id] && (
            <div style={{ marginLeft: 12, marginTop: 4 }}>
              {casesMap[client.id].length === 0 && (
                <p style={{ fontSize: 12, color: "#aaa" }}>Sin expedientes</p>
              )}
              {casesMap[client.id].map((c) => (
                <button
                  key={c.id}
                  onClick={() => onSelectCase(c)}
                  style={{
                    display: "block",
                    width: "100%",
                    textAlign: "left",
                    padding: "6px 10px",
                    border: "none",
                    background: selectedCaseId === c.id ? "#dbeafe" : "transparent",
                    cursor: "pointer",
                    fontSize: 12,
                    borderRadius: 4,
                    marginBottom: 2,
                  }}
                >
                  {c.case_number || `Exp ${c.id}`}
                  <span style={{ color: "#999", marginLeft: 6, fontSize: 11 }}>{c.case_type}</span>
                </button>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
