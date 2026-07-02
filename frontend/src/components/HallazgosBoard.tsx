import { useEffect, useState } from "react";
import { getHallazgos, createHallazgo, deleteHallazgo } from "../api/client";
import type { Hallazgo } from "../api/client";

const TYPE_COLORS: Record<string, string> = {
  jurisprudencia: "#dbeafe",
  doctrina: "#fce7f3",
  tactica: "#dcfce7",
  estrategia: "#fef3c7",
  prueba: "#e0e7ff",
};

export default function HallazgosBoard() {
  const [hallazgos, setHallazgos] = useState<Hallazgo[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ title: "", description: "", hallazgo_type: "estrategia", area_legal: "", tags: "" });

  useEffect(() => {
    loadHallazgos();
  }, []);

  const loadHallazgos = () => getHallazgos().then(setHallazgos).catch(console.error);

  const handleCreate = async () => {
    if (!form.title || !form.description) return;
    await createHallazgo({
      ...form,
      tags: form.tags ? form.tags.split(",").map((t) => t.trim()) : [],
    });
    setForm({ title: "", description: "", hallazgo_type: "estrategia", area_legal: "", tags: "" });
    setShowForm(false);
    loadHallazgos();
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Eliminar este hallazgo?")) return;
    await deleteHallazgo(id);
    loadHallazgos();
  };

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <h2 style={{ margin: 0, fontSize: 18 }}>Bitacora de Hallazgos</h2>
        <button
          onClick={() => setShowForm(!showForm)}
          style={{
            padding: "6px 14px",
            border: "1px solid #2563eb",
            borderRadius: 6,
            background: showForm ? "#e0e7ff" : "#2563eb",
            color: showForm ? "#2563eb" : "#fff",
            cursor: "pointer",
            fontSize: 12,
          }}
        >
          {showForm ? "Cancelar" : "+ Nuevo hallazgo"}
        </button>
      </div>

      {/* Formulario */}
      {showForm && (
        <div style={{ padding: 16, border: "1px solid #e5e7eb", borderRadius: 8, marginBottom: 16, background: "#f8fafc" }}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
            <input
              placeholder="Titulo del hallazgo"
              value={form.title}
              onChange={(e) => setForm({ ...form, title: e.target.value })}
              style={inputStyle}
            />
            <select
              value={form.hallazgo_type}
              onChange={(e) => setForm({ ...form, hallazgo_type: e.target.value })}
              style={inputStyle}
            >
              <option value="jurisprudencia">Jurisprudencia</option>
              <option value="doctrina">Doctrina</option>
              <option value="tactica">Tactica</option>
              <option value="estrategia">Estrategia</option>
              <option value="prueba">Prueba</option>
            </select>
            <textarea
              placeholder="Descripcion detallada"
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              rows={3}
              style={{ ...inputStyle, gridColumn: "1 / -1" }}
            />
            <input
              placeholder="Area legal (familia, penal, civil)"
              value={form.area_legal}
              onChange={(e) => setForm({ ...form, area_legal: e.target.value })}
              style={inputStyle}
            />
            <input
              placeholder="Tags (separados por coma)"
              value={form.tags}
              onChange={(e) => setForm({ ...form, tags: e.target.value })}
              style={inputStyle}
            />
          </div>
          <button
            onClick={handleCreate}
            style={{
              marginTop: 12,
              padding: "8px 20px",
              border: "none",
              borderRadius: 6,
              background: "#16a34a",
              color: "#fff",
              cursor: "pointer",
              fontWeight: 500,
            }}
          >
            Guardar hallazgo
          </button>
        </div>
      )}

      {/* Lista de hallazgos */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(320px, 1fr))", gap: 12 }}>
        {hallazgos.length === 0 && (
          <p style={{ color: "#999", gridColumn: "1 / -1" }}>No hay hallazgos registrados</p>
        )}
        {hallazgos.map((h) => (
          <div
            key={h.id}
            style={{
              padding: 14,
              border: "1px solid #e5e7eb",
              borderRadius: 8,
              background: TYPE_COLORS[h.hallazgo_type] || "#f9fafb",
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "start" }}>
              <h4 style={{ margin: "0 0 6px", fontSize: 14 }}>{h.title}</h4>
              <button
                onClick={() => handleDelete(h.id)}
                style={{ border: "none", background: "none", color: "#ef4444", cursor: "pointer", fontSize: 14 }}
                title="Eliminar"
              >
                x
              </button>
            </div>
            <p style={{ margin: "0 0 8px", fontSize: 12, color: "#555", lineHeight: 1.4 }}>
              {h.description.slice(0, 200)}
            </p>
            <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
              <span style={badgeStyle}>{h.hallazgo_type}</span>
              {h.area_legal && <span style={badgeStyle}>{h.area_legal}</span>}
              {h.jurisdiccion && <span style={badgeStyle}>{h.jurisdiccion}</span>}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

const inputStyle: React.CSSProperties = {
  padding: "8px 10px",
  border: "1px solid #d1d5db",
  borderRadius: 6,
  fontSize: 13,
  fontFamily: "inherit",
};

const badgeStyle: React.CSSProperties = {
  display: "inline-block",
  padding: "2px 8px",
  borderRadius: 10,
  background: "#fff",
  fontSize: 11,
  border: "1px solid #e5e7eb",
};
