import { useState } from "react";
import type { Case } from "../api/client";
import ChatWindow from "./ChatWindow";

interface Props {
  caseData: Case;
}

export default function CaseDetail({ caseData }: Props) {
  const [showChat, setShowChat] = useState(false);

  return (
    <div style={{ padding: 4, fontSize: 13 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
        <h3 style={{ margin: 0 }}>{caseData.case_number || `Expediente ${caseData.id}`}</h3>
        <button
          onClick={() => setShowChat(!showChat)}
          style={{
            padding: "6px 14px",
            border: "1px solid #2563eb",
            borderRadius: 6,
            background: showChat ? "#2563eb" : "#fff",
            color: showChat ? "#fff" : "#2563eb",
            cursor: "pointer",
            fontSize: 12,
          }}
        >
          {showChat ? "Cerrar chat" : "Abrir chat"}
        </button>
      </div>

      <div style={{ display: "flex", gap: 12, marginBottom: 12, flexWrap: "wrap" }}>
        {caseData.case_type && <Tag label={caseData.case_type} color="#dbeafe" />}
        {caseData.source && <Tag label={caseData.source} color="#dcfce7" />}
        {caseData.status && <Tag label={caseData.status} color="#fef3c7" />}
      </div>

      {caseData.last_date && (
        <p style={{ margin: "0 0 8px", color: "#666" }}>
          <strong>Último proveído:</strong> {caseData.last_date}
        </p>
      )}

      {caseData.summary && (
        <div style={{ marginBottom: 12 }}>
          <strong>Resumen:</strong>
          <p style={{ margin: "4px 0 0", whiteSpace: "pre-wrap", lineHeight: 1.5 }}>
            {caseData.summary.slice(0, 1500)}
          </p>
        </div>
      )}

      {showChat && (
        <div style={{ marginTop: 12 }}>
          <ChatWindow caseId={caseData.id} />
        </div>
      )}
    </div>
  );
}

function Tag({ label, color }: { label: string; color: string }) {
  return (
    <span
      style={{
        display: "inline-block",
        padding: "2px 10px",
        borderRadius: 12,
        background: color,
        fontSize: 11,
        fontWeight: 500,
      }}
    >
      {label}
    </span>
  );
}
