import { FormEvent, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { api } from "../api/client";
import { RequestPayload } from "../types";

const emptyPayload: RequestPayload = {
  request_title: "",
  request_description: "",
  department_or_domain: "Perakende Bankacılık",
  expected_output: "",
  input_data_sources: [],
  deployment_preference: "Hibrit",
  sensitivity_requirement: "Kurum içi gizli",
  business_objective: "",
  known_similar_solution: "",
};

export function NewRequestPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState<RequestPayload>(emptyPayload);
  const [examples, setExamples] = useState<RequestPayload[]>([]);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api.getExamples().then(setExamples).catch(() => undefined);
  }, []);

  function updateField<K extends keyof RequestPayload>(key: K, value: RequestPayload[K]) {
    setForm((current) => ({ ...current, [key]: value }));
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setSubmitting(true);
    setError("");
    try {
      const created = await api.createRequest(form);
      await api.runRecommendation({ request_id: created.id, run_type: "primary", top_k: 5 });
      navigate(`/requests/${created.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Talep değerlendirilemedi");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="page-stack">
      <section className="page-panel">
        <div className="section-heading">
          <div>
            <p className="eyebrow">Talep formu</p>
            <h2>Yeni bir YZ veya analitik talebini tanımlayın</h2>
            <p className="helper-copy">
              Motor önce mevcut bir çözümü yeniden kullanmayı dener; uyum eksikse genişletme, iş birliği veya yeni geliştirme yollarını görünür kılar.
            </p>
          </div>

          <select
            className="search-input"
            value=""
            onChange={(event) => {
              const selected = examples[Number(event.target.value)];
              if (selected) {
                setForm(selected);
              }
            }}
          >
            <option value="">Bir demo örneği yükle</option>
            {examples.map((example, index) => (
              <option key={example.request_title} value={index}>
                {example.request_title}
              </option>
            ))}
          </select>
        </div>
      </section>

      <form className="request-form" onSubmit={handleSubmit}>
        <label>
          Talep başlığı
          <input
            value={form.request_title}
            onChange={(event) => updateField("request_title", event.target.value)}
            required
          />
        </label>

        <label className="full-width">
          Talep açıklaması
          <textarea
            rows={5}
            value={form.request_description}
            onChange={(event) => updateField("request_description", event.target.value)}
            required
          />
        </label>

        <label>
          Departman
          <input
            value={form.department_or_domain}
            onChange={(event) => updateField("department_or_domain", event.target.value)}
            required
          />
        </label>

        <label>
          Beklenen çıktı
          <input
            value={form.expected_output}
            onChange={(event) => updateField("expected_output", event.target.value)}
            required
          />
        </label>

        <label>
          Kurulum tercihi
          <select
            value={form.deployment_preference}
            onChange={(event) => updateField("deployment_preference", event.target.value)}
          >
            <option>Şirket içi</option>
            <option>Bulut</option>
            <option>Hibrit</option>
          </select>
        </label>

        <label>
          Hassasiyet seviyesi
          <select
            value={form.sensitivity_requirement}
            onChange={(event) => updateField("sensitivity_requirement", event.target.value)}
          >
            <option>Kurum içi gizli</option>
            <option>Müşteri hassas verisi</option>
            <option>Müşteri kişisel verisi</option>
            <option>Erişim kısıtlı kurum içi dokümanlar</option>
            <option>Erişim kısıtlı kurum içi kod</option>
            <option>Yüksek hassasiyetli finansal veri</option>
          </select>
        </label>

        <label>
          Veri kaynakları
          <input
            value={form.input_data_sources.join(", ")}
            onChange={(event) =>
              updateField(
                "input_data_sources",
                event.target.value
                  .split(",")
                  .map((item) => item.trim())
                  .filter(Boolean),
                )
            }
            placeholder="politika dokümanları, CRM kayıtları, görüşme dökümleri"
          />
        </label>

        <label>
          İş hedefi
          <input
            value={form.business_objective}
            onChange={(event) => updateField("business_objective", event.target.value)}
            placeholder="inceleme süresini azalt, tamamlama oranını artır"
          />
        </label>

        <label>
          Bilinen benzer çözüm
          <input
            value={form.known_similar_solution}
            onChange={(event) => updateField("known_similar_solution", event.target.value)}
            placeholder="İsteğe bağlı önceki aday veya bilinen platform"
          />
        </label>

        {error ? <div className="inline-error full-width">{error}</div> : null}

        <div className="form-actions full-width">
          <button className="primary-button" type="submit" disabled={submitting}>
            {submitting ? "Değerlendiriliyor..." : "Talebi değerlendir"}
          </button>
        </div>
      </form>
    </div>
  );
}
