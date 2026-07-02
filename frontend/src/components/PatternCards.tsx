import { useEffect, useState } from "react";
import { getPatterns, runAnalysis } from "../api/client";
import type { Pattern } from "../api/client";

interface Props {
  clientId: number;
}

const TYPE_COLORS: Record<string, { bg: string; border: string; label: string }> = {
  patron: { bg: "#eff6ff", border: "#3b82f6", label: "Patrón estratégico" },
  contradiccion: { bg: "#fff1f2", border: "#ef4444", label: "Contradicción" },
  oportunidad: { bg: "#f0fdf4", border: "#22c55e", label: "Oportunidad" },
  riesgo: { bg: "#fffbeb", border: "#f59e0b", label: "Riesgo" },
};

const PRIORITY_COLORS: Record<string, string> = {
  alta: "#ef4444",
  media: "#f59e0b",
  baja: "#6b7280",
};

export default function PatternCards({ clientId }: Props) {
  const [patterns, setPatterns] = useState<Pattern[]>([]);
  const [loading, setLoading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);

  useEffect(() => {
    loadPatterns();
  }, [clientId]);

  const loadPatterns = () => {
    setLoading(true);
    getPatterns(clientId)
      .then(setPatterns)
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  const handleAnalyze = async () => {
    setAnalyzing(true);
    try {
      await runAnalysis(clientId);
      await loadPatterns();
    } catch (e: any) {
      alert(`Error en análisis: ${e.message}`);
    } finally {
      setAnalyzing(false);
    }
  };

  // Ordenar por prioridad
  const sorted = [...patterns].sort((a, b) => {
    const order = { alta: 0, media: 1, baja: 2 };
    return (order[a.priority as keyof typeof order] ?? 2) - (order[b.priority as keyof typeof order] ?? 2);
  });

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <div>
          <h2 style={{ margin: "0 0 4px", fontSize: 18 }}>Análisis de Patrones</h2>
          <p style={{ margin: 0, fontSize: 12, color: "#666" }}>
            Patrones detectados por Gemini en los expedientes del cliente
          </p>
        </div>
        <button
          onClick={handleAnalyze}
          disabled={analyzing}
          style={{
            padding: "8px 16px",
            border: "none",
            borderRadius: 6,
            background: analyzing ? "#9ca3af" : "#7c3aed",
            color: "#fff",
            cursor: analyzing ? "default" : "pointer",
            fontWeight: 500,
            fontSize: 13,
          }}
        >
          {analyzing ? "Analizando..." : "Ejecutar análisis"}
        </button>
      </div>

      {loading && <p style={{ color: "#999", fontSize: 13 }}>Cargando patrones...</p>}

      {!loading && patterns.length === 0 && (
        <div style={{
          padding: 40,
          border: "2px dashed #e5e7eb",
          borderRadius: 8,
          textAlign: "center",
          color: "#9ca3af",
        }}>
          <p style={{ margin: "0 0 8px", fontSize: 14 }}>No hay patrones detectados</p>
          <p style={{ margin: 0, fontSize: 12 }}>
            Necesitás al menos 2 expedientes cargados para el cliente, luego ejecutá el análisis
          </p>
        </div>
      )}

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(340px, 1fr))", gap: 12 }}>
        {sorted.map((p) => {
          const style = TYPE_COLORS[p.pattern_type] || TYPE_COLORS.patron;
          return (
            <div
              key={p.id}
              style={{
                padding: 16,
                border: `1px solid ${style.border}`,
                borderLeft: `4px solid ${style.border}`,
                borderRadius: 8,
                background: style.bg,
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 8 }}>
                <div>
                  <span style={{
                    display: "inline-block",
                    padding: "2px 8px",
                    borderRadius: 4,
                    background: style.border,
                    color: "#fff",
                    fontSize: 10,
                    fontWeight: 600,
                    marginBottom: 4,
                  }}>
                    {style.label}
                  </span>
                  <h4 style={{ margin: 0, fontSize: 14, lineHeight: 1.3 }}>{p.title}</h4>
                </div>
                {p.priority && (
                  <span style={{
                    fontSize: 11,
                    fontWeight: 600,
                    color: PRIORITY_COLORS[p.priority] || "#6b7280",
                    textTransform: "uppercase",
                    flexShrink: 0,
                    marginLeft: 8,
                  }}>
                    {p.priority}
                  </span>
                )}
              </div>
              <p style={{ margin: "0 0 8px", fontSize: 12, color: "#555", lineHeight: 1.5 }}>
                {p.description}
              </p>
              <p style={{ margin: 0, fontSize: 11, color: "#888" }}>
                {new Date(p.created_at).toLocaleDateString("es-AR")}
              </p>
            </div>
          );
        })}
      </div>
    </div>
  );
}
